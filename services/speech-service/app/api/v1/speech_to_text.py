from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from fastapi.responses import JSONResponse
from app.schemas.speech import SpeechToTextResponse, Language, AudioInfo
from app.services.speech_service import SpeechService
import tempfile
import os
import librosa

router = APIRouter()

@router.post("/", response_model=SpeechToTextResponse)
async def speech_to_text(
    audio_file: UploadFile = File(...),
    language: Language = Language.EN,
    model: str = "base"
):
    """Convert speech to text"""
    
    # Validate file type
    if not audio_file.content_type.startswith('audio/'):
        raise HTTPException(status_code=400, detail="File must be an audio file")
    
    # Save uploaded file temporarily
    temp_dir = "temp"
    os.makedirs(temp_dir, exist_ok=True)
    
    temp_file_path = os.path.join(temp_dir, f"temp_{audio_file.filename}")
    
    try:
        # Save uploaded file
        with open(temp_file_path, "wb") as buffer:
            content = await audio_file.read()
            buffer.write(content)
        
        # Initialize speech service
        speech_service = SpeechService()
        await speech_service.initialize()
        
        # Convert speech to text
        result = await speech_service.speech_to_text(temp_file_path, language.value)
        
        return SpeechToTextResponse(
            text=result["text"],
            confidence=result["confidence"],
            language=result["language"],
            duration=result["duration"],
            segments=result.get("segments", [])
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing audio: {str(e)}")
    
    finally:
        # Clean up temp file
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)

@router.get("/info")
async def get_speech_info():
    """Get speech recognition info"""
    return {
        "supported_languages": ["en", "tr", "de", "fr", "es"],
        "supported_models": ["tiny", "base", "small", "medium", "large"],
        "max_file_size": "10MB",
        "supported_formats": ["wav", "mp3", "ogg", "flac", "m4a"]
    }

@router.post("/analyze")
async def analyze_audio(audio_file: UploadFile = File(...)):
    """Analyze audio file properties"""
    
    temp_dir = "temp"
    os.makedirs(temp_dir, exist_ok=True)
    temp_file_path = os.path.join(temp_dir, f"analyze_{audio_file.filename}")
    
    try:
        # Save uploaded file
        with open(temp_file_path, "wb") as buffer:
            content = await audio_file.read()
            buffer.write(content)
        
        # Analyze audio
        audio_data, sample_rate = librosa.load(temp_file_path)
        duration = len(audio_data) / sample_rate
        
        return AudioInfo(
            duration=duration,
            sample_rate=sample_rate,
            channels=1,  # librosa loads as mono by default
            format=audio_file.filename.split('.')[-1] if '.' in audio_file.filename else "unknown",
            file_size=len(content)
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing audio: {str(e)}")
    
    finally:
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
