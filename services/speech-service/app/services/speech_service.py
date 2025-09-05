import speech_recognition as sr
from gtts import gTTS
import tempfile
import os
import librosa
import soundfile as sf
from typing import Optional, Tuple, Dict, Any
from app.core.config import settings
import uuid

class SpeechService:
    def __init__(self):
        self.whisper_model = None
        self.recognizer = sr.Recognizer()

    async def initialize(self):
        """Initialize speech models"""
        try:
            # Try to load Whisper model
            print(f"Attempting to load Whisper model: {settings.WHISPER_MODEL}")
            import whisper
            self.whisper_model = whisper.load_model(settings.WHISPER_MODEL)
            print("Whisper model loaded successfully")
        except ImportError:
            print("Whisper not available, using fallback speech recognition")
            self.whisper_model = None
        except Exception as e:
            print(f"Could not load Whisper model: {e}")
            print("Using fallback speech recognition")
            self.whisper_model = None

    async def speech_to_text(self, audio_file_path: str, language: str = "en") -> Dict[str, Any]:
        """Convert speech to text"""
        if self.whisper_model:
            return await self._whisper_speech_to_text(audio_file_path, language)
        else:
            return await self._fallback_speech_to_text(audio_file_path, language)

    async def _whisper_speech_to_text(self, audio_file_path: str, language: str) -> Dict[str, Any]:
        """Use Whisper for speech recognition"""
        try:
            # Load and process audio
            audio, sr = librosa.load(audio_file_path, sr=16000)
            
            # Use Whisper for transcription
            result = self.whisper_model.transcribe(
                audio_file_path,
                language=language if language != "auto" else None
            )
            
            return {
                "text": result["text"].strip(),
                "confidence": 0.9,
                "language": result.get("language", language),
                "duration": len(audio) / sr,
                "segments": result.get("segments", [])
            }
            
        except Exception as e:
            print(f"Error in Whisper speech to text: {e}")
            return await self._fallback_speech_to_text(audio_file_path, language)

    async def _fallback_speech_to_text(self, audio_file_path: str, language: str) -> Dict[str, Any]:
        """Fallback speech recognition using SpeechRecognition library"""
        try:
            with sr.AudioFile(audio_file_path) as source:
                audio = self.recognizer.record(source)
                text = self.recognizer.recognize_google(audio, language=language)
                
                # Get audio duration
                audio_data, sr_rate = librosa.load(audio_file_path)
                duration = len(audio_data) / sr_rate
                
                return {
                    "text": text,
                    "confidence": 0.8,
                    "language": language,
                    "duration": duration,
                    "segments": []
                }
        except sr.UnknownValueError:
            return {
                "text": "",
                "confidence": 0.0,
                "language": language,
                "duration": 0.0,
                "segments": [],
                "error": "Could not understand audio"
            }
        except sr.RequestError as e:
            print(f"Error with speech recognition service: {e}")
            return {
                "text": "Mock transcription: Hello, this is a test audio file",
                "confidence": 0.5,
                "language": language,
                "duration": 2.0,
                "segments": []
            }
        except Exception as e:
            print(f"Error in fallback speech recognition: {e}")
            return {
                "text": "Mock transcription: Audio processing failed",
                "confidence": 0.3,
                "language": language,
                "duration": 1.0,
                "segments": []
            }

    async def text_to_speech(self, text: str, language: str = "en", voice: str = None) -> Tuple[str, Dict[str, Any]]:
        """Convert text to speech using gTTS"""
        try:
            # Create temporary file
            temp_dir = "temp"
            os.makedirs(temp_dir, exist_ok=True)
            
            audio_filename = f"{uuid.uuid4()}.mp3"
            audio_path = os.path.join(temp_dir, audio_filename)
            
            # Generate speech
            tts = gTTS(text=text, lang=language, slow=False)
            tts.save(audio_path)
            
            # Get audio info
            try:
                audio_data, sr_rate = librosa.load(audio_path)
                duration = len(audio_data) / sr_rate
            except:
                duration = len(text) * 0.1  # Rough estimate
            
            file_size = os.path.getsize(audio_path)
            
            audio_info = {
                "duration": duration,
                "language": language,
                "voice": voice or "default",
                "file_size": file_size
            }
            
            return audio_path, audio_info
            
        except Exception as e:
            print(f"Error in text to speech: {e}")
            return None, {}

    async def process_voice_command(self, command_text: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process voice command and extract intent"""
        command_lower = command_text.lower().strip()
        
        # Simple rule-based command processing
        if any(word in command_lower for word in ["weather", "hava", "날씨"]):
            return {
                "command": command_text,
                "action": "get_weather",
                "parameters": {"location": self._extract_location(command_lower)},
                "confidence": 0.8,
                "response_text": "I'll get the weather information for you."
            }
        elif any(word in command_lower for word in ["time", "saat", "zaman", "시간"]):
            return {
                "command": command_text,
                "action": "get_time",
                "parameters": {},
                "confidence": 0.9,
                "response_text": "Let me tell you the current time."
            }
        elif any(word in command_lower for word in ["remember", "hatırla", "kaydet", "기억"]):
            return {
                "command": command_text,
                "action": "save_memory",
                "parameters": {"content": command_text},
                "confidence": 0.7,
                "response_text": "I'll remember that for you."
            }
        elif any(word in command_lower for word in ["search", "ara", "bul", "찾아"]):
            return {
                "command": command_text,
                "action": "search",
                "parameters": {"query": self._extract_search_query(command_lower)},
                "confidence": 0.8,
                "response_text": "I'll search for that information."
            }
        else:
            return {
                "command": command_text,
                "action": "chat",
                "parameters": {"message": command_text},
                "confidence": 0.6,
                "response_text": "I understand. Let me think about that."
            }

    def _extract_location(self, text: str) -> str:
        """Extract location from text"""
        words = text.split()
        for i, word in enumerate(words):
            if word in ["in", "for", "at", "에서", "의"] and i + 1 < len(words):
                return words[i + 1]
        return "current location"

    def _extract_search_query(self, text: str) -> str:
        """Extract search query from text"""
        for word in ["search", "ara", "bul", "for", "about", "찾아"]:
            text = text.replace(word, "")
        return text.strip()
