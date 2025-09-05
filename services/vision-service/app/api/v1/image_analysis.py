from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from fastapi.responses import FileResponse
from app.schemas.vision import ImageAnalysisRequest, ImageAnalysisResponse, ProcessingMode
from app.services.vision_service import VisionService
import tempfile
import os
import uuid
from typing import Optional

router = APIRouter()

@router.post("/analyze", response_model=ImageAnalysisResponse)
async def analyze_image(
    image_file: UploadFile = File(...),
    mode: ProcessingMode = ProcessingMode.FAST,
    detect_objects: bool = True,
    detect_faces: bool = True,
    extract_text: bool = True,
    analyze_scene: bool = True
):
    """Comprehensive image analysis"""
    
    # Validate file type
    if not image_file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    # Save uploaded file temporarily
    temp_dir = "uploads"
    os.makedirs(temp_dir, exist_ok=True)
    
    file_extension = image_file.filename.split('.')[-1] if '.' in image_file.filename else 'jpg'
    temp_filename = f"{uuid.uuid4().hex}.{file_extension}"
    temp_file_path = os.path.join(temp_dir, temp_filename)
    
    try:
        # Save uploaded file
        with open(temp_file_path, "wb") as buffer:
            content = await image_file.read()
            buffer.write(content)
        
        # Initialize vision service
        vision_service = VisionService()
        await vision_service.initialize()
        
        # Analyze image
        request_params = {
            "mode": mode,
            "detect_objects": detect_objects,
            "detect_faces": detect_faces,
            "extract_text": extract_text,
            "analyze_scene": analyze_scene
        }
        
        result = await vision_service.analyze_image(temp_file_path, request_params)
        
        return ImageAnalysisResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing image: {str(e)}")
    
    finally:
        # Clean up temp file
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)

@router.post("/annotate")
async def create_annotated_image(
    image_file: UploadFile = File(...),
    mode: ProcessingMode = ProcessingMode.FAST
):
    """Create annotated image with detected objects and faces"""
    
    if not image_file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    temp_dir = "uploads"
    os.makedirs(temp_dir, exist_ok=True)
    
    file_extension = image_file.filename.split('.')[-1] if '.' in image_file.filename else 'jpg'
    temp_filename = f"{uuid.uuid4().hex}.{file_extension}"
    temp_file_path = os.path.join(temp_dir, temp_filename)
    
    try:
        # Save uploaded file
        with open(temp_file_path, "wb") as buffer:
            content = await image_file.read()
            buffer.write(content)
        
        # Initialize vision service
        vision_service = VisionService()
        await vision_service.initialize()
        
        # Analyze image
        request_params = {
            "mode": mode,
            "detect_objects": True,
            "detect_faces": True,
            "extract_text": True,
            "analyze_scene": False
        }
        
        analysis_result = await vision_service.analyze_image(temp_file_path, request_params)
        
        # Create annotated image
        annotated_path = await vision_service.create_annotated_image(temp_file_path, analysis_result)
        
        return FileResponse(
            path=annotated_path,
            media_type="image/jpeg",
            filename=f"annotated_{image_file.filename}"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating annotated image: {str(e)}")
    
    finally:
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)

@router.get("/info")
async def get_vision_info():
    """Get vision service information"""
    return {
        "supported_formats": ["jpg", "jpeg", "png", "bmp", "tiff", "webp"],
        "max_file_size": "10MB",
        "features": {
            "object_detection": "YOLO-based object detection",
            "face_detection": "OpenCV Haar cascades",
            "text_extraction": "EasyOCR",
            "scene_analysis": "Rule-based scene description",
            "color_analysis": "Dominant color extraction"
        },
        "processing_modes": ["fast", "accurate", "detailed"]
    }
