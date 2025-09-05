from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # Gateway
    SERVICE_NAME: str = "api-gateway"
    SERVICE_VERSION: str = "0.1.0"
    
    # Services
    AUTH_SERVICE_URL: str = "http://localhost:8001"
    NLP_SERVICE_URL: str = "http://localhost:8002"
    MEMORY_SERVICE_URL: str = "http://localhost:8003"
    SPEECH_SERVICE_URL: str = "http://localhost:8004"
    VISION_SERVICE_URL: str = "http://localhost:8005"
    REASONING_SERVICE_URL: str = "http://localhost:8006"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/2"
    
    # JWT
    SECRET_KEY: str = "your-super-secret-key-change-this-in-production"
    ALGORITHM: str = "HS256"
    
    # CORS
    ALLOWED_HOSTS: List[str] = ["*"]
    
    # Rate limiting
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW: int = 60
    
    model_config = {"env_file": ".env"}

settings = Settings()
