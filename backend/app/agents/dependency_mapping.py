import networkx as nx
from typing import List, Dict, Set, Tuple, Optional
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
import json
from dataclasses import dataclass
from ..services.citation_extractor import CitationExtractor
from ..models.paper import Paper, PaperDependency
import asyncio

@dataclass
class DependencyRelation:
    """Represents a relationship between two papers"""
    source_paper_id: str
    target_paper_id: str
    relationship_type: str  # "citation", "builds_upon", "extends", "prerequisite"
    importance_score: float  # 0-1
    is_prerequisite: bool
    context: Optional[str]
    concept_similarity: float

class DependencyMappingAgent:
    """AI agent that analyzes paper relationships and builds dependency trees"""
    
    def __init__(self, openai_api_key: str):
        self.llm = ChatOpenAI(
            model="gpt-4",
            temperature=0.1,
            openai_api_key=openai_api_key
        )
        self.citation_extractor = CitationExtractor()
        
    async def build_dependency_tree(self, paper: Paper, cited_papers: List[Paper]) -> nx.DiGraph:
        """Build a dependency graph for a paper and its citations"""
        
        # Create directed graph
        graph = nx.DiGraph()
        
        # Add the main paper as root
        graph.add_node(paper.id, 
                      title=paper.title,
                      type="root",
                      paper=paper)
        
        # Analyze relationships with cited papers
        relationships = await self._analyze_paper_relationships(paper, cited_papers)
        
        # Add nodes and edges to graph
        for relation in relationships:
            # Find the cited paper
            cited_paper = next((p for p in cited_papers if p.id == relation.target_paper_id), None)
            if not cited_paper:
                continue
                
            # Add cited paper node
            graph.add_node(relation.target_paper_id,
                          title=cited_paper.title,
                          type="dependency",
                          paper=cited_paper)
            
            # Add edge with relationship metadata
            graph.add_edge(relation.source_paper_id, 
                          relation.target_paper_id,
                          relationship_type=relation.relationship_type,
                          importance_score=relation.importance_score,
                          is_prerequisite=relation.is_prerequisite,
                          context=relation.context,
                          concept_similarity=relation.concept_similarity)
        
        # Identify prerequisite chains
        await self._identify_prerequisite_chains(graph, paper, cited_papers)
        
        return graph
    
    async def _analyze_paper_relationships(self, main_paper: Paper, cited_papers: List[Paper]) -> List[DependencyRelation]:
        """Analyze relationships between main paper and its citations using AI"""
        relationships = []
        
        # Process papers in batches to avoid token limits
        batch_size = 5
        for i in range(0, len(cited_papers), batch_size):
            batch = cited_papers[i:i + batch_size]
            batch_relationships = await self._analyze_paper_batch(main_paper, batch)
            relationships.extend(batch_relationships)
        
        return relationships
    
    async def _analyze_paper_batch(self, main_paper: Paper, cited_papers_batch: List[Paper]) -> List[DependencyRelation]:
        """Analyze a batch of paper relationships"""
        
        # Prepare context for the AI
        main_paper_context = f"""
        Title: {main_paper.title}
        Abstract: {main_paper.abstract[:1000]}...
        Key Insights: {main_paper.key_insights or 'Not available'}
        Methodology: {main_paper.methodology[:500] if main_paper.methodology else 'Not available'}...
        """
        
        cited_papers_context = []
        for i, paper in enumerate(cited_papers_batch):
            cited_papers_context.append(f"""
            Paper {i+1}:
            ID: {paper.id}
            Title: {paper.title}
            Abstract: {paper.abstract[:500] if paper.abstract else 'Not available'}...
            Year: {paper.publication_date.year if paper.publication_date else 'Unknown'}
            """)
        
        system_prompt = """You are an expert in academic research who analyzes relationships between papers.
        
        Your task is to analyze how cited papers relate to a main paper and determine:
        1. Relationship type: "citation", "builds_upon", "extends", "prerequisite"
        2. Importance score (0-1): How critical this citation is to understanding the main paper
        3. Is prerequisite (true/false): Must this be read first to understand the main paper?
        4. Context: Brief explanation of how/where it's used
        5. Concept similarity (0-1): How similar are the core concepts
        
        Relationship types:
        - "citation": General reference or comparison
        - "builds_upon": Main paper directly builds on this work
        - "extends": Main paper extends or improves this work  
        - "prerequisite": Essential background knowledge needed
        
        Return your analysis as JSON array with objects containing:
        {
            "target_paper_id": "paper_id",
            "relationship_type": "builds_upon",
            "importance_score": 0.8,
            "is_prerequisite": true,
            "context": "Uses the transformer architecture as foundation",
            "concept_similarity": 0.7
        }"""
        
        user_prompt = f"""
        Main Paper:
        {main_paper_context}
        
        Cited Papers to analyze:
        {chr(10).join(cited_papers_context)}
        
        Analyze the relationship between the main paper and each cited paper.
        """
        
        try:
            response = await self.llm.agenerate([
                [SystemMessage(content=system_prompt),
                 HumanMessage(content=user_prompt)]
            ])
            
            # Parse the response
            response_text = response.generations[0][0].text
            relationships_data = json.loads(response_text)
            
            # Convert to DependencyRelation objects
            relationships = []
            for rel_data in relationships_data:
                relationships.append(DependencyRelation(
                    source_paper_id=main_paper.id,
                    target_paper_id=rel_data["target_paper_id"],
                    relationship_type=rel_data["relationship_type"],
                    importance_score=rel_data["importance_score"],
                    is_prerequisite=rel_data["is_prerequisite"],
                    context=rel_data["context"],
                    concept_similarity=rel_data["concept_similarity"]
                ))
            
            return relationships
            
        except Exception as e:
            print(f"Error analyzing paper relationships: {e}")
            # Return basic relationships as fallback
            return [
                DependencyRelation(
                    source_paper_id=main_paper.id,
                    target_paper_id=paper.id,
                    relationship_type="citation",
                    importance_score=0.5,
                    is_prerequisite=False,
                    context="Referenced in the paper",
                    concept_similarity=0.0
                )
                for paper in cited_papers_batch
            ]
    
    async def _identify_prerequisite_chains(self, graph: nx.DiGraph, main_paper: Paper, cited_papers: List[Paper]):
        """Identify chains of prerequisites using graph analysis and AI reasoning"""
        
        # Find papers marked as prerequisites
        prerequisite_nodes = [
            node for node, data in graph.nodes(data=True)
            if any(graph[main_paper.id][node].get('is_prerequisite', False) 
                  for pred in graph.predecessors(node) if pred == main_paper.id)
        ]
        
        if not prerequisite_nodes:
            return
        
        # For each prerequisite, analyze its own dependencies
        for prereq_id in prerequisite_nodes:
            prereq_paper = next((p for p in cited_papers if p.id == prereq_id), None)
            if not prereq_paper:
                continue
            
            # Get citations for this prerequisite paper
            prereq_citations = await self._get_paper_citations(prereq_paper)
            
            if prereq_citations:
                # Analyze second-level dependencies
                second_level_relations = await self._analyze_paper_relationships(prereq_paper, prereq_citations)
                
                # Add second-level nodes and edges to graph
                for relation in second_level_relations:
                    if relation.is_prerequisite or relation.importance_score > 0.7:
                        cited_paper = next((p for p in prereq_citations if p.id == relation.target_paper_id), None)
                        if cited_paper:
                            graph.add_node(relation.target_paper_id,
                                         title=cited_paper.title,
                                         type="second_level_dependency",
                                         paper=cited_paper)
                            
                            graph.add_edge(relation.source_paper_id,
                                         relation.target_paper_id,
                                         relationship_type=relation.relationship_type,
                                         importance_score=relation.importance_score,
                                         is_prerequisite=relation.is_prerequisite,
                                         context=relation.context,
                                         concept_similarity=relation.concept_similarity)
    
    async def _get_paper_citations(self, paper: Paper) -> List[Paper]:
        """Get citations for a paper (stub - would integrate with database)"""
        # This would typically query the database for papers that this paper cites
        # For now, return empty list as this would be implemented with actual DB queries
        return []
    
    def get_reading_order(self, graph: nx.DiGraph, root_paper_id: str) -> List[str]:
        """Get recommended reading order based on dependency analysis"""
        
        try:
            # Perform topological sort to get dependency order
            topo_order = list(nx.topological_sort(graph))
            
            # Filter out the root paper and sort by importance
            reading_order = []
            
            # First, add high-importance prerequisites
            prerequisites = []
            for node in topo_order:
                if node == root_paper_id:
                    continue
                    
                # Check if this is a prerequisite with high importance
                if graph.has_edge(root_paper_id, node):
                    edge_data = graph[root_paper_id][node]
                    if edge_data.get('is_prerequisite', False):
                        prerequisites.append((node, edge_data.get('importance_score', 0)))
            
            # Sort prerequisites by importance score (descending)
            prerequisites.sort(key=lambda x: x[1], reverse=True)
            reading_order.extend([node for node, _ in prerequisites])
            
            # Add other important citations
            other_citations = []
            for node in topo_order:
                if node == root_paper_id or node in reading_order:
                    continue
                    
                if graph.has_edge(root_paper_id, node):
                    edge_data = graph[root_paper_id][node]
                    importance = edge_data.get('importance_score', 0)
                    if importance > 0.6:  # Threshold for important citations
                        other_citations.append((node, importance))
            
            # Sort and add other important citations
            other_citations.sort(key=lambda x: x[1], reverse=True)
            reading_order.extend([node for node, _ in other_citations])
            
            # Finally add the main paper
            reading_order.append(root_paper_id)
            
            return reading_order
            
        except nx.NetworkXError:
            # If graph has cycles or other issues, return simple order
            return list(graph.nodes())
    
    def get_dependency_insights(self, graph: nx.DiGraph, root_paper_id: str) -> Dict:
        """Generate insights about the dependency structure"""
        
        insights = {
            "total_dependencies": graph.number_of_nodes() - 1,  # Exclude root
            "prerequisite_count": 0,
            "key_foundational_papers": [],
            "concept_evolution": [],
            "reading_complexity": "low"
        }
        
        # Count prerequisites and identify key papers
        prerequisites = []
        for node in graph.nodes():
            if node == root_paper_id:
                continue
                
            if graph.has_edge(root_paper_id, node):
                edge_data = graph[root_paper_id][node]
                if edge_data.get('is_prerequisite', False):
                    insights["prerequisite_count"] += 1
                    prerequisites.append({
                        "id": node,
                        "title": graph.nodes[node].get('title', 'Unknown'),
                        "importance": edge_data.get('importance_score', 0),
                        "context": edge_data.get('context', '')
                    })
        
        # Sort and get top foundational papers
        prerequisites.sort(key=lambda x: x['importance'], reverse=True)
        insights["key_foundational_papers"] = prerequisites[:3]
        
        # Determine reading complexity
        if insights["prerequisite_count"] == 0:
            insights["reading_complexity"] = "low"
        elif insights["prerequisite_count"] <= 2:
            insights["reading_complexity"] = "medium"
        else:
            insights["reading_complexity"] = "high"
        
        return insights
