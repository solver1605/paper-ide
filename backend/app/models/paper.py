from datetime import datetime
from typing import List, Optional
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Float, Boolean, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, Mapped
from sqlalchemy.dialects.postgresql import UUID
import uuid

Base = declarative_base()

class Paper(Base):
    __tablename__ = "papers"
    
    id: Mapped[str] = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    arxiv_id: Mapped[Optional[str]] = Column(String, unique=True, index=True)
    title: Mapped[str] = Column(String, nullable=False)
    authors: Mapped[List[str]] = Column(JSON)  # List of author names
    abstract: Mapped[str] = Column(Text)
    full_text: Mapped[Optional[str]] = Column(Text)
    pdf_path: Mapped[Optional[str]] = Column(String)
    publication_date: Mapped[Optional[datetime]] = Column(DateTime)
    venue: Mapped[Optional[str]] = Column(String)  # Journal/Conference name
    
    # AI-generated content
    summary: Mapped[Optional[str]] = Column(Text)
    key_insights: Mapped[Optional[List[str]]] = Column(JSON)
    methodology: Mapped[Optional[str]] = Column(Text)
    contribution: Mapped[Optional[str]] = Column(Text)
    
    # Processing status
    processed: Mapped[bool] = Column(Boolean, default=False)
    dependencies_extracted: Mapped[bool] = Column(Boolean, default=False)
    
    # Metadata
    created_at: Mapped[datetime] = Column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    embeddings: Mapped[List["PaperEmbedding"]] = relationship("PaperEmbedding", back_populates="paper")
    
    # Self-referential relationships for paper dependencies
    dependencies: Mapped[List["PaperDependency"]] = relationship(
        "PaperDependency", 
        foreign_keys="PaperDependency.paper_id",
        back_populates="paper"
    )
    dependents: Mapped[List["PaperDependency"]] = relationship(
        "PaperDependency", 
        foreign_keys="PaperDependency.dependency_id",
        back_populates="dependency"
    )

class PaperDependency(Base):
    """Represents citation/dependency relationships between papers"""
    __tablename__ = "paper_dependencies"
    
    id: Mapped[str] = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    paper_id: Mapped[str] = Column(UUID(as_uuid=True), ForeignKey("papers.id"), nullable=False)
    dependency_id: Mapped[str] = Column(UUID(as_uuid=True), ForeignKey("papers.id"), nullable=False)
    
    # Relationship metadata
    relationship_type: Mapped[str] = Column(String, default="citation")  # citation, builds_upon, extends, etc.
    importance_score: Mapped[float] = Column(Float, default=0.5)  # 0-1, how critical this dependency is
    context: Mapped[Optional[str]] = Column(Text)  # Where/how it's cited in the paper
    
    # AI-determined metadata
    is_prerequisite: Mapped[bool] = Column(Boolean, default=False)  # Must read this first to understand
    concept_similarity: Mapped[float] = Column(Float, default=0.0)  # Semantic similarity score
    
    created_at: Mapped[datetime] = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    paper: Mapped["Paper"] = relationship("Paper", foreign_keys=[paper_id], back_populates="dependencies")
    dependency: Mapped["Paper"] = relationship("Paper", foreign_keys=[dependency_id], back_populates="dependents")

class PaperEmbedding(Base):
    """Store vector embeddings for papers"""
    __tablename__ = "paper_embeddings"
    
    id: Mapped[str] = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    paper_id: Mapped[str] = Column(UUID(as_uuid=True), ForeignKey("papers.id"), nullable=False)
    
    # Different embedding types
    embedding_type: Mapped[str] = Column(String, nullable=False)  # "title", "abstract", "full_text", "summary"
    model_name: Mapped[str] = Column(String, nullable=False)  # e.g., "sentence-transformers/all-MiniLM-L6-v2"
    
    # Vector data (stored as JSON for now, consider pgvector in production)
    embedding: Mapped[List[float]] = Column(JSON, nullable=False)
    
    created_at: Mapped[datetime] = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    paper: Mapped["Paper"] = relationship("Paper", back_populates="embeddings")
