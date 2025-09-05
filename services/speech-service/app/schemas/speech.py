from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from enum import Enum

class AudioFormat(str, Enum):
    WAV = "wav"
    MP3 = "mp3"
    OGG = "ogg"
    FLAC = "flac"

class Language(str, Enum):
    EN = "en"
    TR = "tr"
    DE = "de"
    FR = "fr"
    ES = "es"

class SpeechToTextRequest(BaseModel):
    language: Optional[Language] = Language.EN
    model: Optional[str] = "base"

class SpeechToTextResponse(BaseModel):
    text: str
    confidence: float
    language: str
    duration: float
    segments: Optional[List[Dict[str, Any]]] = None

class TextToSpeechRequest(BaseModel):
    text: str
    language: Optional[Language] = Language.EN
    voice: Optional[str] = None
    speed: Optional[float] = 1.0
    pitch: Optional[float] = 1.0

class TextToSpeechResponse(BaseModel):
    audio_url: str
    duration: float
    language: str
    voice: str
    file_size: int

class VoiceCommandRequest(BaseModel):
    command_text: str
    context: Optional[Dict[str, Any]] = None

class VoiceCommandResponse(BaseModel):
    command: str
    action: str
    parameters: Dict[str, Any]
    confidence: float
    response_text: str

class AudioInfo(BaseModel):
    duration: float
    sample_rate: int
    channels: int
    format: str
    file_size: int
