from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from app.schemas.speech import TextToSpeechRequest, TextToSpeechResponse, Language
from app.services.speech_service import SpeechService
import os

router = APIRouter()

@router.post("/", response_model=TextToSpeechResponse)
async def text_to_speech(request: TextToSpeechRequest):
    """Convert text to speech"""
    
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")
    
    if len(request.text) > 5000:
        raise HTTPException(status_code=400, detail="Text too long (max 5000 characters)")
    
    try:
        # Initialize speech service
        speech_service = SpeechService()
        await speech_service.initialize()
        
        # Convert text to speech
        audio_path, audio_info = await speech_service.text_to_speech(
            text=request.text,
            language=request.language.value,
            voice=request.voice
        )
        
        if not audio_path:
            raise HTTPException(status_code=500, detail="Failed to generate speech")
        
        # Return audio info (in real app, you'd serve the file)
        return TextToSpeechResponse(
            audio_url=f"/api/v1/tts/download/{os.path.basename(audio_path)}",
            duration=audio_info["duration"],
            language=audio_info["language"],
            voice=audio_info["voice"],
            file_size=audio_info["file_size"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating speech: {str(e)}")

@router.get("/download/{filename}")
async def download_audio(filename: str):
    """Download generated audio file"""
    file_path = os.path.join("temp", filename)
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Audio file not found")
    
    return FileResponse(
        path=file_path,
        media_type="audio/mpeg",
        filename=filename
    )

@router.get("/voices")
async def get_available_voices():
    """Get available TTS voices"""
    return {
        "voices": {
            "en": ["default", "male", "female"],
            "tr": ["default"],
            "de": ["default"],
            "fr": ["default"],
            "es": ["default"]
        },
        "default_voice": "default"
    }

@router.delete("/cleanup")
async def cleanup_temp_files():
    """Clean up temporary audio files"""
    temp_dir = "temp"
    if not os.path.exists(temp_dir):
        return {"message": "No temp files to clean"}
    
    cleaned_files = 0
    for filename in os.listdir(temp_dir):
        if filename.endswith(('.mp3', '.wav', '.ogg')):
            file_path = os.path.join(temp_dir, filename)
            try:
                os.remove(file_path)
                cleaned_files += 1
            except:
                pass
    
    return {"message": f"Cleaned {cleaned_files} temporary files"}
