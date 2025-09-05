from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import chat, text_analysis
from app.core.config import settings
from app.services.hybrid_nlp_service import HybridNLPService

app = FastAPI(
    title="EyayOS Hybrid NLP Service",
    description="Advanced AI-powered Natural Language Processing service with OpenAI + Local Models",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global NLP service instance
nlp_service = HybridNLPService()

# Include routers
app.include_router(chat.router, prefix="/api/v1/chat", tags=["chat"])
app.include_router(text_analysis.router, prefix="/api/v1/text", tags=["text-analysis"])

@app.on_event("startup")
async def startup_event():
    """Initialize NLP service on startup"""
    await nlp_service.initialize()

@app.get("/health")
async def health_check():
    return {
        "status": "healthy", 
        "service": "hybrid-nlp-service", 
        "version": "2.0.0",
        "models_available": nlp_service.get_available_models()
    }

@app.get("/")
async def root():
    return nlp_service.get_service_info()

@app.get("/status")
async def get_detailed_status():
    """Get detailed service status"""
    return {
        "service": "EyayOS Hybrid NLP Service v2.0",
        "models_status": nlp_service.get_models_status(),
        "available_models": nlp_service.get_available_models(),
        "active_conversations": len(nlp_service.conversation_history),
        "features": {
            "openai_chat": nlp_service.models_status["openai"],
            "local_chat": nlp_service.models_status["local_chat"],
            "embeddings": nlp_service.models_status["embeddings"],
            "advanced_sentiment": nlp_service.models_status["sentiment"],
            "conversation_memory": True,
            "model_switching": True,
            "multi_language": True
        }
    }
