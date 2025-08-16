from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List, Optional, Dict
import os
from dotenv import load_dotenv

from .core.database import get_db, engine
from .models import Base, Paper, PaperDependency
from .api import papers, dependencies, chat, notebooks
from .agents.dependency_mapping import DependencyMappingAgent

# Load environment variables
load_dotenv()

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Paper IDE API",
    description="AI-powered research paper analysis with dependency trees",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8080"],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize agents
dependency_agent = DependencyMappingAgent(
    openai_api_key=os.getenv("OPENAI_API_KEY")
)

# Include routers
app.include_router(papers.router, prefix="/api/v1/papers", tags=["papers"])
app.include_router(dependencies.router, prefix="/api/v1/dependencies", tags=["dependencies"])
app.include_router(chat.router, prefix="/api/v1/chat", tags=["chat"])
app.include_router(notebooks.router, prefix="/api/v1/notebooks", tags=["notebooks"])

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Paper IDE API",
        "version": "1.0.0",
        "features": [
            "Paper analysis and summarization",
            "Dependency tree generation",
            "Interactive Q&A",
            "Code generation",
            "Jupyter notebook integration"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": "2024-01-01T00:00:00Z"}

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    print("🚀 Paper IDE API starting up...")
    print("📊 Database tables created")
    print("🤖 AI agents initialized")
    print("✅ Ready to serve requests")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    print("👋 Paper IDE API shutting down...")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
