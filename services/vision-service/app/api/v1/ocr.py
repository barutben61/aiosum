from fastapi import APIRouter, UploadFile, File, HTTPException
from app.schemas.vision import OCRRequest, OCRResponse, ProcessingMode
from app.services.vision_service import VisionService
import os
import uuid
from typing import List, Optional

router = APIRouter()

@router.post("/", response_model=OCRResponse)
async def extract_text(
    image_file: UploadFile = File(...),
    languages: Optional[str] = "en",
    mode: ProcessingMode = ProcessingMode.FAST
):
    """Extract text from image using OCR"""
    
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
        
        # Analyze image for text only
        request_params = {
            "detect_objects": False,
            "detect_faces": False,
            "extract_text": True,
            "analyze_scene": False
        }
        
        result = await vision_service.analyze_image(temp_file_path, request_params)
        
        # Combine all text
        full_text = " ".join([region["text"] for region in result["text_regions"]])
        
        # Parse languages
        language_list = [lang.strip() for lang in languages.split(',')] if languages else ["en"]
        
        return OCRResponse(
            text_regions=result["text_regions"],
            full_text=full_text,
            detected_languages=language_list,
            processing_time=result["processing_time"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error extracting text: {str(e)}")
    
    finally:
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)

@router.get("/languages")
async def get_supported_languages():
    """Get supported OCR languages"""
    return {
        "supported_languages": [
            {"code": "en", "name": "English"},
            {"code": "tr", "name": "Turkish"},
            {"code": "de", "name": "German"},
            {"code": "fr", "name": "French"},
            {"code": "es", "name": "Spanish"},
            {"code": "it", "name": "Italian"},
            {"code": "pt", "name": "Portuguese"},
            {"code": "ru", "name": "Russian"},
            {"code": "ja", "name": "Japanese"},
            {"code": "ko", "name": "Korean"},
            {"code": "zh", "name": "Chinese"}
        ],
        "default_language": "en",
        "multi_language_support": True
    }

@router.post("/document")
async def process_document(
    image_file: UploadFile = File(...),
    enhance_image: bool = True
):
    """Process document image with enhanced OCR"""
    
    if not image_file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    # This would include document-specific preprocessing
    # like deskewing, noise removal, contrast enhancement
    
    return {
        "message": "Document OCR processing - Enhanced version coming soon",
        "features": [
            "Automatic deskewing",
            "Noise removal",
            "Contrast enhancement",
            "Table detection",
            "Layout analysis"
        ]
    }
