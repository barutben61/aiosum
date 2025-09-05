from fastapi import APIRouter, UploadFile, File, HTTPException
from app.schemas.vision import ObjectDetectionRequest, ObjectDetectionResponse, ProcessingMode
from app.services.vision_service import VisionService
import os
import uuid
from typing import Optional, List

router = APIRouter()

@router.post("/", response_model=ObjectDetectionResponse)
async def detect_objects(
    image_file: UploadFile = File(...),
    confidence_threshold: float = 0.5,
    classes_filter: Optional[str] = None,
    mode: ProcessingMode = ProcessingMode.FAST
):
    """Detect objects in image"""
    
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
        
        # Analyze image for objects only
        request_params = {
            "mode": mode,
            "detect_objects": True,
            "detect_faces": False,
            "extract_text": False,
            "analyze_scene": False
        }
        
        result = await vision_service.analyze_image(temp_file_path, request_params)
        
        # Filter objects by confidence threshold
        filtered_objects = [
            obj for obj in result["objects"] 
            if obj["confidence"] >= confidence_threshold
        ]
        
        # Filter by classes if specified
        if classes_filter:
            filter_classes = [c.strip().lower() for c in classes_filter.split(',')]
            filtered_objects = [
                obj for obj in filtered_objects
                if obj["class_name"].lower() in filter_classes
            ]
        
        return ObjectDetectionResponse(
            objects=filtered_objects,
            total_objects=len(filtered_objects),
            processing_time=result["processing_time"],
            model_used="YOLOv8" if vision_service.yolo_model else "Mock Detection"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error detecting objects: {str(e)}")
    
    finally:
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)

@router.get("/classes")
async def get_supported_classes():
    """Get list of supported object classes"""
    # YOLO COCO classes
    classes = [
        "person", "bicycle", "car", "motorcycle", "airplane", "bus", "train", "truck",
        "boat", "traffic light", "fire hydrant", "stop sign", "parking meter", "bench",
        "bird", "cat", "dog", "horse", "sheep", "cow", "elephant", "bear", "zebra",
        "giraffe", "backpack", "umbrella", "handbag", "tie", "suitcase", "frisbee",
        "skis", "snowboard", "sports ball", "kite", "baseball bat", "baseball glove",
        "skateboard", "surfboard", "tennis racket", "bottle", "wine glass", "cup",
        "fork", "knife", "spoon", "bowl", "banana", "apple", "sandwich", "orange",
        "broccoli", "carrot", "hot dog", "pizza", "donut", "cake", "chair", "couch",
        "potted plant", "bed", "dining table", "toilet", "tv", "laptop", "mouse",
        "remote", "keyboard", "cell phone", "microwave", "oven", "toaster", "sink",
        "refrigerator", "book", "clock", "vase", "scissors", "teddy bear", "hair drier",
        "toothbrush"
    ]
    
    return {
        "total_classes": len(classes),
        "classes": classes,
        "model": "YOLOv8 COCO"
    }
