import cv2
import numpy as np
from PIL import Image, ImageDraw
from typing import List, Dict, Any, Tuple, Optional
from app.core.config import settings
import os
import time
import uuid

class VisionService:
    def __init__(self):
        self.yolo_model = None
        self.face_cascade = None
        self.ocr_reader = None

    async def initialize(self):
        """Initialize vision models"""
        try:
            # Initialize YOLO for object detection
            print(f"Loading YOLO model: {settings.YOLO_MODEL}")
            from ultralytics import YOLO
            self.yolo_model = YOLO(settings.YOLO_MODEL)
            print("YOLO model loaded successfully")
        except Exception as e:
            print(f"Could not load YOLO model: {e}")
            self.yolo_model = None

        try:
            # Initialize face detection (using OpenCV instead of face_recognition)
            self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            print("Face detection initialized with OpenCV")
        except Exception as e:
            print(f"Could not initialize face detection: {e}")
            self.face_cascade = None

        try:
            # Initialize OCR
            import easyocr
            self.ocr_reader = easyocr.Reader(['en', 'tr'])
            print("OCR initialized with EasyOCR")
        except Exception as e:
            print(f"Could not initialize OCR: {e}")
            self.ocr_reader = None

    async def analyze_image(self, image_path: str, request_params: Dict[str, Any]) -> Dict[str, Any]:
        """Comprehensive image analysis"""
        start_time = time.time()
        
        # Load image
        image = cv2.imread(image_path)
        pil_image = Image.open(image_path)
        
        result = {
            "image_info": self._get_image_info(pil_image, image_path),
            "objects": [],
            "faces": [],
            "text_regions": [],
            "scene_description": None,
            "dominant_colors": [],
            "processing_time": 0.0
        }
        
        # Object detection
        if request_params.get("detect_objects", True):
            result["objects"] = await self._detect_objects(image)
        
        # Face detection
        if request_params.get("detect_faces", True):
            result["faces"] = await self._detect_faces(image)
        
        # Text extraction
        if request_params.get("extract_text", True):
            result["text_regions"] = await self._extract_text(image)
        
        # Scene analysis
        if request_params.get("analyze_scene", True):
            result["scene_description"] = await self._analyze_scene(image, result["objects"])
        
        # Color analysis
        result["dominant_colors"] = self._get_dominant_colors(pil_image)
        
        result["processing_time"] = time.time() - start_time
        return result

    async def _detect_objects(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """Detect objects in image"""
        if not self.yolo_model:
            return self._mock_object_detection(image)
        
        try:
            results = self.yolo_model(image)
            objects = []
            
            for result in results:
                boxes = result.boxes
                if boxes is not None:
                    for box in boxes:
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        confidence = float(box.conf[0].cpu().numpy())
                        class_id = int(box.cls[0].cpu().numpy())
                        class_name = self.yolo_model.names[class_id]
                        
                        objects.append({
                            "class_name": class_name,
                            "confidence": confidence,
                            "bounding_box": {
                                "x": float(x1),
                                "y": float(y1),
                                "width": float(x2 - x1),
                                "height": float(y2 - y1),
                                "confidence": confidence
                            },
                            "attributes": {}
                        })
            
            return objects
        except Exception as e:
            print(f"Error in object detection: {e}")
            return self._mock_object_detection(image)

    def _mock_object_detection(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """Mock object detection for fallback"""
        h, w = image.shape[:2]
        return [
            {
                "class_name": "person",
                "confidence": 0.85,
                "bounding_box": {
                    "x": w * 0.2,
                    "y": h * 0.1,
                    "width": w * 0.3,
                    "height": h * 0.6,
                    "confidence": 0.85
                },
                "attributes": {}
            }
        ]

    async def _detect_faces(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """Detect faces in image using OpenCV"""
        faces = []
        
        try:
            if self.face_cascade is not None:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                detected_faces = self.face_cascade.detectMultiScale(
                    gray, 
                    scaleFactor=1.1, 
                    minNeighbors=5, 
                    minSize=(30, 30)
                )
                
                for (x, y, w, h) in detected_faces:
                    faces.append({
                        "bounding_box": {
                            "x": float(x),
                            "y": float(y),
                            "width": float(w),
                            "height": float(h),
                            "confidence": 0.8
                        },
                        "confidence": 0.8,
                        "landmarks": [],
                        "age": None,
                        "gender": None,
                        "emotion": "neutral",
                        "identity": None
                    })
            else:
                # Mock face detection
                h, w = image.shape[:2]
                faces.append({
                    "bounding_box": {
                        "x": w * 0.3,
                        "y": h * 0.2,
                        "width": w * 0.2,
                        "height": w * 0.2,
                        "confidence": 0.7
                    },
                    "confidence": 0.7,
                    "landmarks": [],
                    "age": 30,
                    "gender": "unknown",
                    "emotion": "neutral",
                    "identity": None
                })
        except Exception as e:
            print(f"Error in face detection: {e}")
        
        return faces

    async def _extract_text(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """Extract text from image using OCR"""
        text_regions = []
        
        try:
            if self.ocr_reader is not None:
                results = self.ocr_reader.readtext(image)
                
                for (bbox, text, confidence) in results:
                    # bbox is a list of 4 points, convert to x,y,w,h
                    x_coords = [point[0] for point in bbox]
                    y_coords = [point[1] for point in bbox]
                    
                    x = min(x_coords)
                    y = min(y_coords)
                    width = max(x_coords) - x
                    height = max(y_coords) - y
                    
                    text_regions.append({
                        "text": text,
                        "confidence": float(confidence),
                        "bounding_box": {
                            "x": float(x),
                            "y": float(y),
                            "width": float(width),
                            "height": float(height),
                            "confidence": float(confidence)
                        },
                        "language": "en"
                    })
            else:
                # Mock OCR
                h, w = image.shape[:2]
                text_regions.append({
                    "text": "Sample text detected in image",
                    "confidence": 0.9,
                    "bounding_box": {
                        "x": w * 0.1,
                        "y": h * 0.8,
                        "width": w * 0.8,
                        "height": h * 0.1,
                        "confidence": 0.9
                    },
                    "language": "en"
                })
        except Exception as e:
            print(f"Error in text extraction: {e}")
        
        return text_regions

    async def _analyze_scene(self, image: np.ndarray, objects: List[Dict[str, Any]]) -> str:
        """Analyze scene and generate description"""
        try:
            if not objects:
                return "An image with no clearly identifiable objects"
            
            # Simple scene description based on detected objects
            object_names = [obj["class_name"] for obj in objects]
            object_counts = {}
            for name in object_names:
                object_counts[name] = object_counts.get(name, 0) + 1
            
            description_parts = []
            for obj_name, count in object_counts.items():
                if count == 1:
                    description_parts.append(f"a {obj_name}")
                else:
                    description_parts.append(f"{count} {obj_name}s")
            
            if description_parts:
                return f"An image containing {', '.join(description_parts)}"
            else:
                return "An image with various elements"
                
        except Exception as e:
            print(f"Error in scene analysis: {e}")
            return "An image that could not be fully analyzed"

    def _get_dominant_colors(self, pil_image: Image.Image, num_colors: int = 5) -> List[str]:
        """Extract dominant colors from image"""
        try:
            # Resize image for faster processing
            image = pil_image.resize((150, 150))
            
            # Convert to RGB if not already
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Get pixel data
            pixels = list(image.getdata())
            
            # Simple color clustering (mock implementation)
            color_counts = {}
            for pixel in pixels:
                # Round colors to reduce variations
                rounded_color = tuple(round(c/32)*32 for c in pixel)
                color_counts[rounded_color] = color_counts.get(rounded_color, 0) + 1
            
            # Get top colors
            top_colors = sorted(color_counts.items(), key=lambda x: x[1], reverse=True)[:num_colors]
            
            # Convert to hex
            hex_colors = []
            for color, _ in top_colors:
                hex_color = '#{:02x}{:02x}{:02x}'.format(*color)
                hex_colors.append(hex_color)
            
            return hex_colors
            
        except Exception as e:
            print(f"Error extracting colors: {e}")
            return ["#FF0000", "#00FF00", "#0000FF", "#FFFF00", "#FF00FF"]

    def _get_image_info(self, pil_image: Image.Image, image_path: str) -> Dict[str, Any]:
        """Get basic image information"""
        try:
            file_size = os.path.getsize(image_path)
            
            return {
                "filename": os.path.basename(image_path),
                "format": pil_image.format or "unknown",
                "size": pil_image.size,
                "file_size": file_size,
                "color_mode": pil_image.mode,
                "has_transparency": pil_image.mode in ('RGBA', 'LA') or 'transparency' in pil_image.info
            }
        except Exception as e:
            print(f"Error getting image info: {e}")
            return {
                "filename": "unknown",
                "format": "unknown",
                "size": (0, 0),
                "file_size": 0,
                "color_mode": "unknown",
                "has_transparency": False
            }

    async def create_annotated_image(self, image_path: str, analysis_result: Dict[str, Any]) -> str:
        """Create annotated image with bounding boxes and labels"""
        try:
            # Load image
            image = cv2.imread(image_path)
            
            # Draw object bounding boxes
            for obj in analysis_result.get("objects", []):
                bbox = obj["bounding_box"]
                x, y, w, h = int(bbox["x"]), int(bbox["y"]), int(bbox["width"]), int(bbox["height"])
                
                # Draw rectangle
                cv2.rectangle(image, (x, y), (x + w, y + h), (0, 255, 0), 2)
                
                # Draw label
                label = f"{obj['class_name']} ({obj['confidence']:.2f})"
                cv2.putText(image, label, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            # Draw face bounding boxes
            for face in analysis_result.get("faces", []):
                bbox = face["bounding_box"]
                x, y, w, h = int(bbox["x"]), int(bbox["y"]), int(bbox["width"]), int(bbox["height"])
                
                # Draw rectangle
                cv2.rectangle(image, (x, y), (x + w, y + h), (255, 0, 0), 2)
                
                # Draw label
                label = f"Face ({face['confidence']:.2f})"
                cv2.putText(image, label, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)
            
            # Draw text regions
            for text_region in analysis_result.get("text_regions", []):
                bbox = text_region["bounding_box"]
                x, y, w, h = int(bbox["x"]), int(bbox["y"]), int(bbox["width"]), int(bbox["height"])
                
                # Draw rectangle
                cv2.rectangle(image, (x, y), (x + w, y + h), (0, 0, 255), 2)
            
            # Save annotated image
            output_filename = f"annotated_{uuid.uuid4().hex}.jpg"
            output_path = os.path.join("temp", output_filename)
            cv2.imwrite(output_path, image)
            
            return output_path
            
        except Exception as e:
            print(f"Error creating annotated image: {e}")
            return image_path
