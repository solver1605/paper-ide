from fastapi import APIRouter

router = APIRouter()

@router.get("/")
async def list_chat_sessions():
    """List chat sessions - placeholder"""
    return {"message": "Chat API placeholder"}

@router.post("/")
async def create_chat_session():
    """Create new chat session - placeholder"""
    return {"message": "Create chat session placeholder"}
