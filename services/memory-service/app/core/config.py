from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # Service
    SERVICE_NAME: str = "memory-service"
    SERVICE_VERSION: str = "0.1.0"
    
    # Database
    DATABASE_URL: str = "postgresql://eyayos:password@localhost:5432/eyayos_memory"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/3"
    
    # Qdrant Vector Database
    QDRANT_URL: str = "http://localhost:6333"
    QDRANT_API_KEY: str = ""
    
    # Embedding Model
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION: int = 384
    
    # Other Services
    NLP_SERVICE_URL: str = "http://localhost:8002"
    
    # Memory Settings
    MAX_MEMORY_SIZE: int = 10000  # Maximum memories to store
    SIMILARITY_THRESHOLD: float = 0.7
    
    # CORS
    ALLOWED_HOSTS: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    model_config = {"env_file": ".env"}

settings = Settings()
