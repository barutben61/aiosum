from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import speech_to_text, text_to_speech, voice_commands
from app.core.config import settings

app = FastAPI(
    title="EyayOS Speech Service",
    description="Speech recognition and synthesis service for EyayOS",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routes
app.include_router(speech_to_text.router, prefix="/api/v1/stt", tags=["speech-to-text"])
app.include_router(text_to_speech.router, prefix="/api/v1/tts", tags=["text-to-speech"])
app.include_router(voice_commands.router, prefix="/api/v1/voice", tags=["voice-commands"])

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "speech-service"}

@app.get("/")
async def root():
    return {"message": "EyayOS Speech Service", "version": "0.1.0"}

@app.on_event("startup")
async def startup_event():
    # Initialize speech models
    from app.services.speech_service import SpeechService
    speech_service = SpeechService()
    await speech_service.initialize()
