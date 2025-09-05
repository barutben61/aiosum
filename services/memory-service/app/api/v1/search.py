from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.memory import SearchRequest, SearchResponse
from app.services.memory_service import MemoryService

router = APIRouter()

@router.post("/", response_model=SearchResponse)
async def search_memories(
    search_request: SearchRequest,
    db: Session = Depends(get_db)
):
    """Search memories using vector similarity"""
    memory_service = MemoryService(db)
    return await memory_service.search_memories(search_request)

@router.get("/similar/{memory_id}")
async def find_similar_memories(
    memory_id: int,
    limit: int = 5,
    db: Session = Depends(get_db)
):
    """Find memories similar to a specific memory"""
    memory_service = MemoryService(db)
    return await memory_service.find_similar_memories(memory_id, limit)

@router.post("/semantic")
async def semantic_search(
    query: str,
    user_id: int,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """Semantic search across all memories"""
    memory_service = MemoryService(db)
    search_request = SearchRequest(
        query=query,
        user_id=user_id,
        limit=limit
    )
    return await memory_service.search_memories(search_request)
