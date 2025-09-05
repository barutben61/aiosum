from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.api.v1 import image_analysis, object_detection, face_recognition, ocr
from app.core.config import settings
import os

app = FastAPI(
    title="EyayOS Vision Service",
    description="Computer vision and image processing service for EyayOS",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files for serving processed images
os.makedirs("temp", exist_ok=True)
os.makedirs("uploads", exist_ok=True)
app.mount("/static", StaticFiles(directory="temp"), name="static")

# API routes
app.include_router(image_analysis.router, prefix="/api/v1/image", tags=["image-analysis"])
app.include_router(object_detection.router, prefix="/api/v1/detect", tags=["object-detection"])
app.include_router(face_recognition.router, prefix="/api/v1/face", tags=["face-recognition"])
app.include_router(ocr.router, prefix="/api/v1/ocr", tags=["ocr"])

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "vision-service"}

@app.get("/")
async def root():
    return {"message": "EyayOS Vision Service", "version": "0.1.0"}

@app.on_event("startup")
async def startup_event():
    # Initialize vision models
    from app.services.vision_service import VisionService
    vision_service = VisionService()
    await vision_service.initialize()
