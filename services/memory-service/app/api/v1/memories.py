from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.schemas.memory import Memory, MemoryCreate, MemoryUpdate
from app.services.memory_service import MemoryService

router = APIRouter()

@router.post("/", response_model=Memory)
async def create_memory(
    memory_data: MemoryCreate,
    db: Session = Depends(get_db)
):
    """Create a new memory"""
    memory_service = MemoryService(db)
    return await memory_service.create_memory(memory_data)

@router.get("/user/{user_id}", response_model=List[Memory])
async def get_user_memories(
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all memories for a user"""
    memory_service = MemoryService(db)
    return memory_service.get_user_memories(user_id, skip, limit)

@router.get("/{memory_id}", response_model=Memory)
async def get_memory(
    memory_id: int,
    db: Session = Depends(get_db)
):
    """Get a specific memory"""
    memory_service = MemoryService(db)
    memory = memory_service.get_memory(memory_id)
    if not memory:
        raise HTTPException(status_code=404, detail="Memory not found")
    return memory

@router.put("/{memory_id}", response_model=Memory)
async def update_memory(
    memory_id: int,
    memory_update: MemoryUpdate,
    db: Session = Depends(get_db)
):
    """Update a memory"""
    memory_service = MemoryService(db)
    memory = await memory_service.update_memory(memory_id, memory_update)
    if not memory:
        raise HTTPException(status_code=404, detail="Memory not found")
    return memory

@router.delete("/{memory_id}")
async def delete_memory(
    memory_id: int,
    db: Session = Depends(get_db)
):
    """Delete a memory"""
    memory_service = MemoryService(db)
    success = await memory_service.delete_memory(memory_id)
    if not success:
        raise HTTPException(status_code=404, detail="Memory not found")
    return {"message": "Memory deleted successfully"}

@router.get("/stats/user/{user_id}")
async def get_memory_stats(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Get memory statistics for a user"""
    memory_service = MemoryService(db)
    return memory_service.get_memory_stats(user_id)
