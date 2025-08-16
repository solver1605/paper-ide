from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Dict, Optional
from pydantic import BaseModel
import networkx as nx
import json

from ..core.database import get_db
from ..models.paper import Paper, PaperDependency
from ..agents.dependency_mapping import DependencyMappingAgent
from ..services.citation_extractor import CitationExtractor
import os

router = APIRouter()

# Pydantic models for request/response
class DependencyNode(BaseModel):
    id: str
    title: str
    authors: List[str]
    year: Optional[int]
    type: str  # "root", "dependency", "second_level_dependency"
    importance_score: Optional[float] = 0.0
    is_prerequisite: bool = False

class DependencyEdge(BaseModel):
    source: str
    target: str
    relationship_type: str
    importance_score: float
    is_prerequisite: bool
    context: Optional[str]
    concept_similarity: float

class DependencyTree(BaseModel):
    paper_id: str
    nodes: List[DependencyNode]
    edges: List[DependencyEdge]
    reading_order: List[str]
    insights: Dict

class ReadingOrderRequest(BaseModel):
    paper_id: str
    max_depth: Optional[int] = 2

class PrerequisiteAnalysisResponse(BaseModel):
    paper_id: str
    prerequisites: List[DependencyNode]
    reading_complexity: str
    estimated_reading_time: int  # in minutes

# Initialize services
dependency_agent = DependencyMappingAgent(
    openai_api_key=os.getenv("OPENAI_API_KEY")
)
citation_extractor = CitationExtractor()

@router.get("/tree/{paper_id}", response_model=DependencyTree)
async def get_dependency_tree(
    paper_id: str, 
    max_depth: int = 2,
    include_second_level: bool = False,
    db: Session = Depends(get_db)
):
    """Get the dependency tree for a paper"""
    
    # Get the main paper
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    
    # Get cited papers (direct dependencies)
    cited_papers = db.query(Paper).join(
        PaperDependency, PaperDependency.dependency_id == Paper.id
    ).filter(PaperDependency.paper_id == paper_id).all()
    
    # Build dependency tree using AI agent
    try:
        graph = await dependency_agent.build_dependency_tree(paper, cited_papers)
        
        # Convert graph to response format
        nodes = []
        edges = []
        
        for node_id, node_data in graph.nodes(data=True):
            node_paper = node_data.get('paper')
            if node_paper:
                nodes.append(DependencyNode(
                    id=node_id,
                    title=node_paper.title,
                    authors=node_paper.authors or [],
                    year=node_paper.publication_date.year if node_paper.publication_date else None,
                    type=node_data.get('type', 'dependency')
                ))
        
        for source, target, edge_data in graph.edges(data=True):
            edges.append(DependencyEdge(
                source=source,
                target=target,
                relationship_type=edge_data.get('relationship_type', 'citation'),
                importance_score=edge_data.get('importance_score', 0.0),
                is_prerequisite=edge_data.get('is_prerequisite', False),
                context=edge_data.get('context'),
                concept_similarity=edge_data.get('concept_similarity', 0.0)
            ))
        
        # Get reading order and insights
        reading_order = dependency_agent.get_reading_order(graph, paper_id)
        insights = dependency_agent.get_dependency_insights(graph, paper_id)
        
        return DependencyTree(
            paper_id=paper_id,
            nodes=nodes,
            edges=edges,
            reading_order=reading_order,
            insights=insights
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error building dependency tree: {str(e)}")

@router.post("/extract-citations/{paper_id}")
async def extract_and_store_citations(
    paper_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Extract citations from a paper and store dependency relationships"""
    
    # Get the paper
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    
    if not paper.full_text:
        raise HTTPException(status_code=400, detail="Paper full text not available")
    
    # Add background task to process citations
    background_tasks.add_task(process_paper_citations, paper_id, db)
    
    return {"message": "Citation extraction started", "paper_id": paper_id}

async def process_paper_citations(paper_id: str, db: Session):
    """Background task to process paper citations"""
    try:
        # Get the paper
        paper = db.query(Paper).filter(Paper.id == paper_id).first()
        if not paper:
            return
        
        # Extract citations
        citations = citation_extractor.extract_citations_from_text(paper.full_text)
        
        # Resolve citations to actual papers
        resolved_papers = await citation_extractor.resolve_citations_to_papers(citations)
        
        # Store resolved citations as dependencies
        for resolved_paper in resolved_papers:
            # Check if paper already exists in database
            existing_paper = db.query(Paper).filter(
                Paper.title == resolved_paper["title"]
            ).first()
            
            if not existing_paper:
                # Create new paper record
                new_paper = Paper(
                    title=resolved_paper["title"],
                    authors=resolved_paper["authors"],
                    abstract=resolved_paper.get("abstract"),
                    publication_date=None,  # Would set from resolved_paper["year"]
                    venue=resolved_paper.get("venue")
                )
                db.add(new_paper)
                db.commit()
                db.refresh(new_paper)
                dependency_paper_id = new_paper.id
            else:
                dependency_paper_id = existing_paper.id
            
            # Create dependency relationship
            dependency = PaperDependency(
                paper_id=paper_id,
                dependency_id=dependency_paper_id,
                relationship_type="citation",
                importance_score=0.5,  # Will be updated by AI analysis
                context=resolved_paper["original_citation"].context
            )
            db.add(dependency)
        
        # Mark paper as having dependencies extracted
        paper.dependencies_extracted = True
        db.commit()
        
        print(f"✅ Extracted {len(resolved_papers)} citations for paper {paper_id}")
        
    except Exception as e:
        print(f"❌ Error processing citations for paper {paper_id}: {e}")

@router.get("/reading-order/{paper_id}")
async def get_reading_order(
    paper_id: str,
    max_papers: int = 10,
    db: Session = Depends(get_db)
):
    """Get recommended reading order for understanding a paper"""
    
    # Get the dependency tree first
    tree_response = await get_dependency_tree(paper_id, db=db)
    
    # Filter reading order by importance and prerequisites
    filtered_order = []
    paper_info = {}
    
    for node in tree_response.nodes:
        paper_info[node.id] = node
    
    for paper_id_in_order in tree_response.reading_order[:max_papers]:
        if paper_id_in_order in paper_info:
            filtered_order.append({
                "paper_id": paper_id_in_order,
                "title": paper_info[paper_id_in_order].title,
                "is_prerequisite": any(
                    edge.is_prerequisite 
                    for edge in tree_response.edges 
                    if edge.target == paper_id_in_order
                ),
                "importance_score": max(
                    (edge.importance_score for edge in tree_response.edges 
                     if edge.target == paper_id_in_order), 
                    default=0.0
                )
            })
    
    return {
        "paper_id": paper_id,
        "reading_order": filtered_order,
        "total_papers": len(filtered_order),
        "complexity": tree_response.insights.get("reading_complexity", "medium")
    }

@router.get("/prerequisites/{paper_id}", response_model=PrerequisiteAnalysisResponse)
async def get_prerequisites_analysis(
    paper_id: str,
    db: Session = Depends(get_db)
):
    """Get detailed prerequisite analysis for a paper"""
    
    tree_response = await get_dependency_tree(paper_id, db=db)
    
    # Filter prerequisites
    prerequisites = []
    for node in tree_response.nodes:
        if node.id != paper_id:  # Not the main paper
            is_prereq = any(
                edge.is_prerequisite 
                for edge in tree_response.edges 
                if edge.target == node.id
            )
            if is_prereq:
                prerequisites.append(node)
    
    # Estimate reading time (rough calculation)
    base_time = 30  # 30 minutes per paper
    complexity_multiplier = {
        "low": 1.0,
        "medium": 1.5,
        "high": 2.0
    }
    
    complexity = tree_response.insights.get("reading_complexity", "medium")
    estimated_time = int(len(prerequisites) * base_time * complexity_multiplier.get(complexity, 1.5))
    
    return PrerequisiteAnalysisResponse(
        paper_id=paper_id,
        prerequisites=prerequisites,
        reading_complexity=complexity,
        estimated_reading_time=estimated_time
    )

@router.get("/stats/{paper_id}")
async def get_dependency_stats(
    paper_id: str,
    db: Session = Depends(get_db)
):
    """Get statistics about paper dependencies"""
    
    # Count direct dependencies
    direct_deps = db.query(PaperDependency).filter(
        PaperDependency.paper_id == paper_id
    ).count()
    
    # Count papers that depend on this paper
    dependents = db.query(PaperDependency).filter(
        PaperDependency.dependency_id == paper_id
    ).count()
    
    # Count prerequisites
    prerequisites = db.query(PaperDependency).filter(
        PaperDependency.paper_id == paper_id,
        PaperDependency.is_prerequisite == True
    ).count()
    
    return {
        "paper_id": paper_id,
        "direct_dependencies": direct_deps,
        "papers_depending_on_this": dependents,
        "prerequisites": prerequisites,
        "processed": db.query(Paper).filter(
            Paper.id == paper_id,
            Paper.dependencies_extracted == True
        ).first() is not None
    }
