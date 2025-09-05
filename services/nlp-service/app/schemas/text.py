from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class TextAnalysisRequest(BaseModel):
    text: str
    language: Optional[str] = "auto"

class SentimentResult(BaseModel):
    label: str  # positive, negative, neutral
    score: float

class EntityResult(BaseModel):
    text: str
    label: str
    start: int
    end: int
    confidence: float

class TextAnalysisResponse(BaseModel):
    text: str
    language: str
    sentiment: SentimentResult
    entities: List[EntityResult]
    keywords: List[str]
    summary: Optional[str] = None

class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None

class ChatResponse(BaseModel):
    response: str
    conversation_id: str
    tokens_used: int
    model: str

class EmbeddingRequest(BaseModel):
    texts: List[str]
    model: Optional[str] = None

class EmbeddingResponse(BaseModel):
    embeddings: List[List[float]]
    model: str
    dimensions: int
