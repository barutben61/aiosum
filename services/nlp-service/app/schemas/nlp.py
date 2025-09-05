from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class ChatRequest(BaseModel):
    message: str
    conversation_id: str
    user_id: Optional[int] = None
    preferred_model: Optional[str] = "auto"

class ChatResponse(BaseModel):
    response: str
    language: str
    sentiment: Dict[str, Any]
    conversation_id: str
    processing_time: float
    model_used: str
    context_length: int
    available_models: Optional[List[str]] = None

class TextAnalysisRequest(BaseModel):
    text: str
    language: str = "auto"

class TextAnalysisResponse(BaseModel):
    language: str
    sentiment: str
    confidence: float
    sentiment_method: str
    word_count: int
    sentence_count: int
    character_count: int
    entities: List[Dict[str, Any]]
    keywords: List[Dict[str, Any]]
    embedding: Optional[List[float]] = None
    embedding_available: bool
    processing_time: float

class ConversationSummaryResponse(BaseModel):
    summary: str
    message_count: int
    user_message_count: int
    ai_message_count: int
    last_message: Optional[str] = None
    conversation_topics: List[str] = []
    sentiment_trend: str = "neutral"
    models_used: Optional[List[str]] = None

class ModelSwitchRequest(BaseModel):
    conversation_id: str
    model: str

class ModelSwitchResponse(BaseModel):
    success: bool
    message: str
    current_model: str
    available_models: Optional[List[str]] = None

class LanguageDetectionResponse(BaseModel):
    text: str
    detected_language: str
    language_name: str
    confidence: float
