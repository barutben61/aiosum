from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime

class MemoryBase(BaseModel):
    content: str
    memory_type: Optional[str] = "general"
    importance: Optional[float] = 0.5
    meta_data: Optional[Dict[str, Any]] = {}

class MemoryCreate(MemoryBase):
    user_id: int

class MemoryUpdate(BaseModel):
    content: Optional[str] = None
    memory_type: Optional[str] = None
    importance: Optional[float] = None
    meta_data: Optional[Dict[str, Any]] = None

class Memory(MemoryBase):
    id: int
    user_id: int
    vector_id: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    accessed_at: datetime
    access_count: int
    
    class Config:
        from_attributes = True

class SearchRequest(BaseModel):
    query: str
    user_id: int
    limit: Optional[int] = 10
    similarity_threshold: Optional[float] = 0.7
    memory_types: Optional[List[str]] = None

class SearchResult(BaseModel):
    memory: Memory
    similarity_score: float

class SearchResponse(BaseModel):
    query: str
    results: List[SearchResult]
    total_found: int

class ConversationCreate(BaseModel):
    user_id: int
    conversation_id: str
    title: Optional[str] = None

class ConversationMessage(BaseModel):
    role: str
    content: str
    meta_data: Optional[Dict[str, Any]] = {}

class ConversationResponse(BaseModel):
    id: int
    user_id: int
    conversation_id: str
    title: Optional[str] = None
    summary: Optional[str] = None
    message_count: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
