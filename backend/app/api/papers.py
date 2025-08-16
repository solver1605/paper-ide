from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
import uuid

from ..core.database import get_db
from ..models.paper import Paper

router = APIRouter()

# Pydantic models
class PaperBase(BaseModel):
    title: str
    authors: List[str]
    abstract: str
    arxiv_id: Optional[str] = None
    venue: Optional[str] = None

class PaperCreate(PaperBase):
    full_text: Optional[str] = None

class PaperResponse(PaperBase):
    id: str
    created_at: datetime
    processed: bool = False
    dependencies_extracted: bool = False
    
    class Config:
        from_attributes = True

class PaperListResponse(BaseModel):
    papers: List[PaperResponse]
    total: int
    page: int
    size: int

@router.get("/", response_model=PaperListResponse)
async def list_papers(
    page: int = 1,
    size: int = 20,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List papers with pagination and optional search"""
    
    query = db.query(Paper)
    
    if search:
        query = query.filter(
            Paper.title.ilike(f"%{search}%") |
            Paper.abstract.ilike(f"%{search}%")
        )
    
    total = query.count()
    papers = query.offset((page - 1) * size).limit(size).all()
    
    return PaperListResponse(
        papers=papers,
        total=total,
        page=page,
        size=size
    )

@router.get("/{paper_id}", response_model=PaperResponse)
async def get_paper(paper_id: str, db: Session = Depends(get_db)):
    """Get a specific paper by ID"""
    
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    
    return paper

@router.post("/", response_model=PaperResponse)
async def create_paper(paper_data: PaperCreate, db: Session = Depends(get_db)):
    """Create a new paper"""
    
    # Check if paper with same arXiv ID already exists
    if paper_data.arxiv_id:
        existing = db.query(Paper).filter(Paper.arxiv_id == paper_data.arxiv_id).first()
        if existing:
            raise HTTPException(status_code=400, detail="Paper with this arXiv ID already exists")
    
    paper = Paper(**paper_data.dict())
    db.add(paper)
    db.commit()
    db.refresh(paper)
    
    return paper

@router.post("/upload")
async def upload_paper_pdf(
    file: UploadFile = File(...),
    title: str = None,
    authors: str = None,
    db: Session = Depends(get_db)
):
    """Upload a paper PDF and extract text"""
    
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    # Save file
    file_path = f"data/papers/{uuid.uuid4()}.pdf"
    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)
    
    # Extract text from PDF (placeholder - would use actual PDF extraction)
    full_text = "Extracted text would go here..."
    
    # Create paper record
    paper = Paper(
        title=title or f"Uploaded Paper - {file.filename}",
        authors=authors.split(",") if authors else [],
        abstract="Abstract extracted from PDF...",
        full_text=full_text,
        pdf_path=file_path
    )
    
    db.add(paper)
    db.commit()
    db.refresh(paper)
    
    return {"message": "Paper uploaded successfully", "paper_id": paper.id}

@router.delete("/{paper_id}")
async def delete_paper(paper_id: str, db: Session = Depends(get_db)):
    """Delete a paper"""
    
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    
    db.delete(paper)
    db.commit()
    
    return {"message": "Paper deleted successfully"}

@router.get("/arxiv/{arxiv_id}", response_model=PaperResponse)
async def get_paper_by_arxiv(arxiv_id: str, db: Session = Depends(get_db)):
    """Get a paper by arXiv ID"""
    
    paper = db.query(Paper).filter(Paper.arxiv_id == arxiv_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    
    return paper

@router.post("/{paper_id}/process")
async def process_paper(paper_id: str, db: Session = Depends(get_db)):
    """Trigger AI processing for a paper (summarization, key insights, etc.)"""
    
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    
    # This would trigger background processing
    # For now, just mark as processed
    paper.processed = True
    paper.summary = "AI-generated summary would go here..."
    paper.key_insights = ["Key insight 1", "Key insight 2", "Key insight 3"]
    paper.methodology = "AI-extracted methodology description..."
    
    db.commit()
    
    return {"message": "Paper processing completed", "paper_id": paper_id}
