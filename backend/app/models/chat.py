from datetime import datetime
from typing import List, Optional
from sqlalchemy import Column, String, DateTime, Text, ForeignKey, JSON, Boolean, Integer, Float
from sqlalchemy.orm import relationship, Mapped
from sqlalchemy.dialects.postgresql import UUID
from .paper import Base
import uuid

class ChatSession(Base):
    """Chat sessions for paper-specific conversations"""
    __tablename__ = "chat_sessions"
    
    id: Mapped[str] = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[str] = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    paper_id: Mapped[str] = Column(UUID(as_uuid=True), ForeignKey("papers.id"), nullable=False)
    
    # Session metadata
    title: Mapped[Optional[str]] = Column(String)  # Auto-generated or user-set
    session_type: Mapped[str] = Column(String, default="paper_discussion")  # "paper_discussion", "code_generation", "dependency_exploration"
    
    # Session state
    is_active: Mapped[bool] = Column(Boolean, default=True)
    context: Mapped[Optional[dict]] = Column(JSON)  # Store session context like current focus, dependency tree state
    
    created_at: Mapped[datetime] = Column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    messages: Mapped[List["ChatMessage"]] = relationship("ChatMessage", back_populates="session", order_by="ChatMessage.created_at")
    user: Mapped["User"] = relationship("User")
    paper: Mapped["Paper"] = relationship("Paper")

class ChatMessage(Base):
    """Individual messages in chat sessions"""
    __tablename__ = "chat_messages"
    
    id: Mapped[str] = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id: Mapped[str] = Column(UUID(as_uuid=True), ForeignKey("chat_sessions.id"), nullable=False)
    
    # Message content
    role: Mapped[str] = Column(String, nullable=False)  # "user", "assistant", "system"
    content: Mapped[str] = Column(Text, nullable=False)
    
    # Context and metadata
    message_type: Mapped[str] = Column(String, default="text")  # "text", "code", "citation", "dependency_tree"
    message_metadata: Mapped[Optional[dict]] = Column(JSON)  # Store additional context like citations referenced, code generated
    
    # AI-specific fields
    model_used: Mapped[Optional[str]] = Column(String)  # Which AI model generated this response
    tokens_used: Mapped[Optional[int]] = Column(Integer)
    processing_time: Mapped[Optional[float]] = Column(Float)  # Response time in seconds
    
    created_at: Mapped[datetime] = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    session: Mapped["ChatSession"] = relationship("ChatSession", back_populates="messages")
