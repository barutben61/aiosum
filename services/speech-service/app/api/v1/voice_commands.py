from fastapi import APIRouter, HTTPException
from app.schemas.speech import VoiceCommandRequest, VoiceCommandResponse
from app.services.speech_service import SpeechService

router = APIRouter()

@router.post("/command", response_model=VoiceCommandResponse)
async def process_voice_command(request: VoiceCommandRequest):
    """Process voice command and extract intent"""
    
    if not request.command_text.strip():
        raise HTTPException(status_code=400, detail="Command text cannot be empty")
    
    try:
        # Initialize speech service
        speech_service = SpeechService()
        await speech_service.initialize()
        
        # Process voice command
        result = await speech_service.process_voice_command(
            command_text=request.command_text,
            context=request.context or {}
        )
        
        return VoiceCommandResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing command: {str(e)}")

@router.get("/commands")
async def get_supported_commands():
    """Get list of supported voice commands"""
    return {
        "commands": {
            "weather": {
                "examples": ["What's the weather?", "How's the weather in London?"],
                "description": "Get weather information"
            },
            "time": {
                "examples": ["What time is it?", "Tell me the time"],
                "description": "Get current time"
            },
            "remember": {
                "examples": ["Remember that I like pizza", "Save this information"],
                "description": "Save information to memory"
            },
            "search": {
                "examples": ["Search for Python tutorials", "Find information about AI"],
                "description": "Search for information"
            },
            "chat": {
                "examples": ["Hello", "How are you?", "Tell me a joke"],
                "description": "General conversation"
            }
        },
        "languages": ["en", "tr", "de", "fr", "es"]
    }

@router.post("/intent")
async def extract_intent(text: str):
    """Extract intent from text without full command processing"""
    
    speech_service = SpeechService()
    result = await speech_service.process_voice_command(text)
    
    return {
        "text": text,
        "intent": result["action"],
        "confidence": result["confidence"],
        "parameters": result["parameters"]
    }
