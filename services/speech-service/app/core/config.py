from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # Service
    SERVICE_NAME: str = "speech-service"
    SERVICE_VERSION: str = "0.1.0"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/4"
    
    # Speech Models
    WHISPER_MODEL: str = "base"  # tiny, base, small, medium, large
    TTS_ENGINE: str = "gtts"  # gtts, espeak, festival
    
    # Audio Settings
    SAMPLE_RATE: int = 16000
    AUDIO_FORMAT: str = "wav"
    MAX_AUDIO_SIZE: int = 10 * 1024 * 1024  # 10MB
    
    # Languages
    DEFAULT_LANGUAGE: str = "tr"
    SUPPORTED_LANGUAGES: List[str] = ["en", "tr", "de", "fr", "es"]
    
    # Other Services
    NLP_SERVICE_URL: str = "http://localhost:8002"
    MEMORY_SERVICE_URL: str = "http://localhost:8003"
    
    # CORS
    ALLOWED_HOSTS: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    model_config = {"env_file": ".env"}

settings = Settings()
