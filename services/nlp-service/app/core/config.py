from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # Basic settings
    PROJECT_NAME: str = "EyayOS NLP Service"
    VERSION: str = "1.1.0"
    API_V1_STR: str = "/api/v1"
    
    # Server settings
    HOST: str = "0.0.0.0"
    PORT: int = 8002
    
    # Security
    SECRET_KEY: str = "your-secret-key-here"
    ALLOWED_HOSTS: List[str] = ["*"]
    
    # Database
    DATABASE_URL: str = "postgresql://eyayos:password@localhost:5432/eyayos_nlp"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/2"
    
    # External services
    AUTH_SERVICE_URL: str = "http://localhost:8001"
    MEMORY_SERVICE_URL: str = "http://localhost:8003"
    
    # AI Models
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""
    LOCAL_MODEL_PATH: str = "microsoft/DialoGPT-medium"
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    
    # NLP Settings
    MAX_CONVERSATION_HISTORY: int = 20
    MAX_RESPONSE_LENGTH: int = 150
    DEFAULT_TEMPERATURE: float = 0.7

    class Config:
        env_file = ".env"

settings = Settings()
