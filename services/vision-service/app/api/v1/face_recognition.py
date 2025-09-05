from fastapi import APIRouter, UploadFile, File, HTTPException
from app.schemas.vision import FaceRecognitionRequest, FaceRecognitionResponse
from app.services.vision_service import VisionService
import os
import uuid

router = APIRouter()

@router.post("/", response_model=FaceRecognitionResponse)
async def detect_faces(
    image_file: UploadFile = File(...),
    detect_landmarks: bool = True,
    analyze_attributes: bool = True,
    recognize_identity: bool = False
):
    """Detect and analyze faces in image"""
    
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
        
        # Analyze image for faces only
        request_params = {
            "detect_objects": False,
            "detect_faces": True,
            "extract_text": False,
            "analyze_scene": False
        }
        
        result = await vision_service.analyze_image(temp_file_path, request_params)
        
        return FaceRecognitionResponse(
            faces=result["faces"],
            total_faces=len(result["faces"]),
            processing_time=result["processing_time"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error detecting faces: {str(e)}")
    
    finally:
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)

@router.get("/info")
async def get_face_recognition_info():
    """Get face recognition capabilities"""
    return {
        "features": {
            "face_detection": "OpenCV Haar Cascades",
            "landmark_detection": "Available",
            "age_estimation": "Basic estimation",
            "gender_detection": "Basic detection",
            "emotion_recognition": "Basic emotion analysis",
            "identity_recognition": "Disabled by default"
        },
        "supported_formats": ["jpg", "jpeg", "png", "bmp"],
        "max_faces_per_image": 50
    }
