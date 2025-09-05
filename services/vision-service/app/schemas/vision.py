from pydantic import BaseModel
from typing import List, Optional, Dict, Any, Tuple
from enum import Enum

class ImageFormat(str, Enum):
    JPG = "jpg"
    JPEG = "jpeg"
    PNG = "png"
    BMP = "bmp"
    TIFF = "tiff"
    WEBP = "webp"

class ProcessingMode(str, Enum):
    FAST = "fast"
    ACCURATE = "accurate"
    DETAILED = "detailed"

class BoundingBox(BaseModel):
    x: float
    y: float
    width: float
    height: float
    confidence: float

class DetectedObject(BaseModel):
    class_name: str
    confidence: float
    bounding_box: BoundingBox
    attributes: Optional[Dict[str, Any]] = {}

class Face(BaseModel):
    bounding_box: BoundingBox
    confidence: float
    landmarks: Optional[List[Tuple[float, float]]] = []
    age: Optional[int] = None
    gender: Optional[str] = None
    emotion: Optional[str] = None
    identity: Optional[str] = None

class TextRegion(BaseModel):
    text: str
    confidence: float
    bounding_box: BoundingBox
    language: Optional[str] = None

class ImageAnalysisRequest(BaseModel):
    mode: Optional[ProcessingMode] = ProcessingMode.FAST
    detect_objects: bool = True
    detect_faces: bool = True
    extract_text: bool = True
    analyze_scene: bool = True

class ImageAnalysisResponse(BaseModel):
    image_info: Dict[str, Any]
    objects: List[DetectedObject]
    faces: List[Face]
    text_regions: List[TextRegion]
    scene_description: Optional[str] = None
    dominant_colors: List[str]
    processing_time: float

class ObjectDetectionRequest(BaseModel):
    confidence_threshold: Optional[float] = 0.5
    classes_filter: Optional[List[str]] = None
    mode: Optional[ProcessingMode] = ProcessingMode.FAST

class ObjectDetectionResponse(BaseModel):
    objects: List[DetectedObject]
    total_objects: int
    processing_time: float
    model_used: str

class FaceRecognitionRequest(BaseModel):
    detect_landmarks: bool = True
    analyze_attributes: bool = True
    recognize_identity: bool = False

class FaceRecognitionResponse(BaseModel):
    faces: List[Face]
    total_faces: int
    processing_time: float

class OCRRequest(BaseModel):
    languages: Optional[List[str]] = ["en"]
    mode: Optional[ProcessingMode] = ProcessingMode.FAST

class OCRResponse(BaseModel):
    text_regions: List[TextRegion]
    full_text: str
    detected_languages: List[str]
    processing_time: float

class ImageInfo(BaseModel):
    filename: str
    format: str
    size: Tuple[int, int]
    file_size: int
    color_mode: str
    has_transparency: bool
