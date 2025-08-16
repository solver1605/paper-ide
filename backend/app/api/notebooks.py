from fastapi import APIRouter

router = APIRouter()

@router.get("/")
async def list_notebooks():
    """List notebooks - placeholder"""
    return {"message": "Notebooks API placeholder"}

@router.post("/")
async def create_notebook():
    """Create new notebook - placeholder"""
    return {"message": "Create notebook placeholder"}
