from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Optional
from app.models.memory import Memory
from app.schemas.memory import MemoryCreate, MemoryUpdate, SearchRequest, SearchResponse, SearchResult
from datetime import datetime

class MemoryService:
    def __init__(self, db: Session):
        self.db = db

    async def create_memory(self, memory_data: MemoryCreate) -> Memory:
        """Create a new memory"""
        # Create database record
        db_memory = Memory(
            user_id=memory_data.user_id,
            content=memory_data.content,
            memory_type=memory_data.memory_type,
            importance=memory_data.importance,
            meta_data=memory_data.meta_data or {}
        )
        
        self.db.add(db_memory)
        self.db.commit()
        self.db.refresh(db_memory)
        
        return db_memory

    def get_memory(self, memory_id: int) -> Optional[Memory]:
        """Get a specific memory"""
        memory = self.db.query(Memory).filter(Memory.id == memory_id).first()
        if memory:
            # Update access info
            memory.accessed_at = datetime.utcnow()
            memory.access_count += 1
            self.db.commit()
        return memory

    def get_user_memories(self, user_id: int, skip: int = 0, limit: int = 100) -> List[Memory]:
        """Get all memories for a user"""
        return self.db.query(Memory)\
            .filter(Memory.user_id == user_id, Memory.is_active == True)\
            .order_by(desc(Memory.created_at))\
            .offset(skip)\
            .limit(limit)\
            .all()

    async def update_memory(self, memory_id: int, memory_update: MemoryUpdate) -> Optional[Memory]:
        """Update a memory"""
        memory = self.db.query(Memory).filter(Memory.id == memory_id).first()
        if not memory:
            return None
        
        update_data = memory_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(memory, field, value)
        
        memory.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(memory)
        
        return memory

    async def delete_memory(self, memory_id: int) -> bool:
        """Delete a memory"""
        memory = self.db.query(Memory).filter(Memory.id == memory_id).first()
        if not memory:
            return False
        
        # Soft delete
        memory.is_active = False
        self.db.commit()
        
        return True

    async def search_memories(self, search_request: SearchRequest) -> SearchResponse:
        """Search memories using basic text search (vector search disabled for now)"""
        # Basic text search instead of vector search
        query = self.db.query(Memory).filter(
            Memory.user_id == search_request.user_id,
            Memory.is_active == True,
            Memory.content.ilike(f"%{search_request.query}%")
        )
        
        if search_request.memory_types:
            query = query.filter(Memory.memory_type.in_(search_request.memory_types))
        
        memories = query.limit(search_request.limit).all()
        
        results = []
        for memory in memories:
            results.append(SearchResult(
                memory=memory,
                similarity_score=0.8  # Mock similarity score
            ))
        
        return SearchResponse(
            query=search_request.query,
            results=results,
            total_found=len(results)
        )

    def get_memory_stats(self, user_id: int) -> dict:
        """Get memory statistics for a user"""
        total_memories = self.db.query(Memory).filter(
            Memory.user_id == user_id,
            Memory.is_active == True
        ).count()
        
        memory_types = self.db.query(
            Memory.memory_type,
            func.count(Memory.id).label('count')
        ).filter(
            Memory.user_id == user_id,
            Memory.is_active == True
        ).group_by(Memory.memory_type).all()
        
        avg_importance = self.db.query(
            func.avg(Memory.importance)
        ).filter(
            Memory.user_id == user_id,
            Memory.is_active == True
        ).scalar() or 0.0
        
        return {
            "total_memories": total_memories,
            "memory_types": {mt.memory_type: mt.count for mt in memory_types},
            "average_importance": round(avg_importance, 2)
        }

    async def find_similar_memories(self, memory_id: int, limit: int = 5) -> List[SearchResult]:
        """Find memories similar to a specific memory"""
        memory = self.get_memory(memory_id)
        if not memory:
            return []
        
        search_request = SearchRequest(
            query=memory.content,
            user_id=memory.user_id,
            limit=limit + 1
        )
        
        search_response = await self.search_memories(search_request)
        
        # Filter out the original memory
        results = [r for r in search_response.results if r.memory.id != memory_id]
        return results[:limit]
