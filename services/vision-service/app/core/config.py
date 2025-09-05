from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # Service
    SERVICE_NAME: str = "vision-service"
    SERVICE_VERSION: str = "0.1.0"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/5"
    
    # Vision Models
    YOLO_MODEL: str = "yolov8n.pt"  # nano, small, medium, large, xlarge
    FACE_RECOGNITION_MODEL: str = "hog"  # hog, cnn
    OCR_ENGINE: str = "easyocr"  # easyocr, tesseract
    
    # Image Settings
    MAX_IMAGE_SIZE: int = 10 * 1024 * 1024  # 10MB
    SUPPORTED_FORMATS: List[str] = ["jpg", "jpeg", "png", "bmp", "tiff", "webp"]
    THUMBNAIL_SIZE: tuple = (300, 300)
    
    # Processing Settings
    CONFIDENCE_THRESHOLD: float = 0.5
    NMS_THRESHOLD: float = 0.4
    
    # Other Services
    NLP_SERVICE_URL: str = "http://localhost:8002"
    MEMORY_SERVICE_URL: str = "http://localhost:8003"
    
    # CORS
    ALLOWED_HOSTS: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    model_config = {"env_file": ".env"}

settings = Settings()
