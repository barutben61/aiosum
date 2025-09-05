from fastapi import APIRouter, HTTPException, Query
from app.schemas.nlp import (
    ChatRequest, ChatResponse, ConversationSummaryResponse,
    ModelSwitchRequest, ModelSwitchResponse
)
from app.services.hybrid_nlp_service import HybridNLPService
from typing import Optional

router = APIRouter()

# Global service instance
nlp_service = HybridNLPService()

@router.post("/", response_model=ChatResponse)
async def chat_with_ai(request: ChatRequest):
    """
    🤖 Hibrit AI Chat - OpenAI + Local Models
    """
    try:
        response = await nlp_service.chat(
            message=request.message,
            conversation_id=request.conversation_id,
            user_id=request.user_id,
            preferred_model=request.preferred_model or "auto"
        )
        
        return ChatResponse(**response)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")

@router.post("/model/switch", response_model=ModelSwitchResponse)
async def switch_model(request: ModelSwitchRequest):
    """
    🔄 AI Model Değiştir
    """
    try:
        result = await nlp_service.switch_model(
            conversation_id=request.conversation_id,
            model=request.model
        )
        
        return ModelSwitchResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Model switch error: {str(e)}")

@router.get("/models")
async def get_available_models():
    """
    📋 Kullanılabilir AI Modellerini Listele
    """
    return {
        "available_models": nlp_service.get_available_models(),
        "models_status": nlp_service.get_models_status(),
        "recommendations": {
            "best_quality": "openai-gpt-3.5",
            "offline": "local-dialogpt",
            "fastest": "rule-based",
            "default": "auto"
        }
    }

@router.get("/conversation/{conversation_id}/summary", response_model=ConversationSummaryResponse)
async def get_conversation_summary(conversation_id: str):
    """
    📊 Gelişmiş Konuşma Özeti
    """
    try:
        summary = await nlp_service.get_conversation_summary(conversation_id)
        return ConversationSummaryResponse(**summary)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Summary error: {str(e)}")

@router.delete("/conversation/{conversation_id}")
async def clear_conversation(conversation_id: str):
    """🗑️ Konuşma Geçmişini Temizle"""
    try:
        if conversation_id in nlp_service.conversation_history:
            del nlp_service.conversation_history[conversation_id]
        
        if conversation_id in nlp_service.model_preferences:
            del nlp_service.model_preferences[conversation_id]
        
        return {
            "message": f"Conversation {conversation_id} cleared successfully",
            "conversation_id": conversation_id
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Clear error: {str(e)}")

@router.get("/conversation/{conversation_id}/model")
async def get_conversation_model(conversation_id: str):
    """🔍 Konuşmada Kullanılan Modeli Öğren"""
    current_model = nlp_service.model_preferences.get(conversation_id, "auto")
    
    return {
        "conversation_id": conversation_id,
        "current_model": current_model,
        "available_models": nlp_service.get_available_models()
    }

@router.post("/test")
async def test_all_models(message: str = "Hello, how are you?"):
    """
    🧪 Tüm Modelleri Test Et
    """
    try:
        results = {}
        available_models = nlp_service.get_available_models()
        
        for model in available_models:
            if model != "auto":
                try:
                    response = await nlp_service.chat(
                        message=message,
                        conversation_id=f"test_{model}",
                        preferred_model=model
                    )
                    results[model] = {
                        "response": response["response"],
                        "processing_time": response["processing_time"],
                        "success": True
                    }
                except Exception as e:
                    results[model] = {
                        "error": str(e),
                        "success": False
                    }
        
        return {
            "test_message": message,
            "results": results,
            "models_status": nlp_service.get_models_status()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Test error: {str(e)}")
