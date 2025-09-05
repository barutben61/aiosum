from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # Service
    SERVICE_NAME: str = "reasoning-service"
    SERVICE_VERSION: str = "0.1.0"
    
    # Database
    DATABASE_URL: str = "postgresql://eyayos:password@localhost:5432/eyayos_reasoning"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/6"
    
    # AI Models
    REASONING_MODEL: str = "gpt-3.5-turbo"
    LOCAL_MODEL: str = "microsoft/DialoGPT-medium"
    
    # API Keys (optional)
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""
    
    # Reasoning Settings
    MAX_REASONING_STEPS: int = 10
    CONFIDENCE_THRESHOLD: float = 0.7
    MAX_CONTEXT_LENGTH: int = 4000
    
    # Knowledge Graph
    KNOWLEDGE_DB_URL: str = "neo4j://localhost:7687"
    KNOWLEDGE_DB_USER: str = "neo4j"
    KNOWLEDGE_DB_PASSWORD: str = "password"
    
    # Other Services
    NLP_SERVICE_URL: str = "http://localhost:8002"
    MEMORY_SERVICE_URL: str = "http://localhost:8003"
    SPEECH_SERVICE_URL: str = "http://localhost:8004"
    VISION_SERVICE_URL: str = "http://localhost:8005"
    
    # CORS
    ALLOWED_HOSTS: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    model_config = {"env_file": ".env"}

settings = Settings()
