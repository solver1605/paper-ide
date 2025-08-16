from datetime import datetime
from typing import List, Optional
from sqlalchemy import Column, String, DateTime, Text, ForeignKey, Integer, JSON, Boolean
from sqlalchemy.orm import relationship, Mapped
from sqlalchemy.dialects.postgresql import UUID
from .paper import Base
import uuid

class User(Base):
    __tablename__ = "users"
    
    id: Mapped[str] = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = Column(String, unique=True, index=True, nullable=False)
    name: Mapped[str] = Column(String, nullable=False)
    hashed_password: Mapped[str] = Column(String, nullable=False)
    
    # Profile information
    research_areas: Mapped[Optional[List[str]]] = Column(JSON)  # e.g., ["deep learning", "nlp", "computer vision"]
    institution: Mapped[Optional[str]] = Column(String)
    
    # Account status
    is_active: Mapped[bool] = Column(Boolean, default=True)
    is_verified: Mapped[bool] = Column(Boolean, default=False)
    
    # Timestamps
    created_at: Mapped[datetime] = Column(DateTime, default=datetime.utcnow)
    last_login: Mapped[Optional[datetime]] = Column(DateTime)
    
    # Relationships
    interactions: Mapped[List["UserPaperInteraction"]] = relationship("UserPaperInteraction", back_populates="user")
    preferences: Mapped[List["UserPreference"]] = relationship("UserPreference", back_populates="user")

class UserPaperInteraction(Base):
    """Track user interactions with papers for recommendation system"""
    __tablename__ = "user_paper_interactions"
    
    id: Mapped[str] = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[str] = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    paper_id: Mapped[str] = Column(UUID(as_uuid=True), ForeignKey("papers.id"), nullable=False)
    
    # Interaction details
    interaction_type: Mapped[str] = Column(String, nullable=False)  # "viewed", "bookmarked", "generated_code", "asked_question"
    duration_seconds: Mapped[Optional[int]] = Column(Integer)  # How long they spent
    rating: Mapped[Optional[int]] = Column(Integer)  # 1-5 user rating
    
    # Context
    context_data: Mapped[Optional[dict]] = Column(JSON)  # Additional context like questions asked, code generated
    
    created_at: Mapped[datetime] = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="interactions")
    paper: Mapped["Paper"] = relationship("Paper")

class UserPreference(Base):
    """Store user preferences and settings"""
    __tablename__ = "user_preferences"
    
    id: Mapped[str] = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[str] = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Preference details
    preference_type: Mapped[str] = Column(String, nullable=False)  # "research_area", "notification", "ui_setting"
    preference_key: Mapped[str] = Column(String, nullable=False)  # Specific setting name
    preference_value: Mapped[str] = Column(Text, nullable=False)  # JSON string or simple value
    
    created_at: Mapped[datetime] = Column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="preferences")
