import asyncio
import time
import json
from typing import List, Dict, Any, Optional, Tuple
from app.core.config import settings
import logging

# AI Models
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM
    import torch
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False

try:
    from langdetect import detect
    from textblob import TextBlob
    ANALYSIS_AVAILABLE = True
except ImportError:
    ANALYSIS_AVAILABLE = False

logger = logging.getLogger(__name__)

class AdvancedNLPService:
    def __init__(self):
        self.openai_client = None
        self.local_model = None
        self.local_tokenizer = None
        self.embedding_model = None
        self.conversation_history = {}
        
    async def initialize(self):
        """Initialize NLP models"""
        logger.info("Initializing Advanced NLP Service...")
        
        # Initialize OpenAI if available
        if OPENAI_AVAILABLE and settings.OPENAI_API_KEY:
            try:
                openai.api_key = settings.OPENAI_API_KEY
                self.openai_client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
                logger.info("✅ OpenAI client initialized")
            except Exception as e:
                logger.warning(f"OpenAI initialization failed: {e}")
        
        # Initialize local model if available
        if TRANSFORMERS_AVAILABLE:
            try:
                model_name = "microsoft/DialoGPT-medium"
                logger.info(f"Loading local model: {model_name}")
                
                self.local_tokenizer = AutoTokenizer.from_pretrained(model_name)
                self.local_model = AutoModelForCausalLM.from_pretrained(model_name)
                
                # Add padding token if not exists
                if self.local_tokenizer.pad_token is None:
                    self.local_tokenizer.pad_token = self.local_tokenizer.eos_token
                
                logger.info("✅ Local model initialized")
            except Exception as e:
                logger.warning(f"Local model initialization failed: {e}")
        
        # Initialize embedding model
        if SENTENCE_TRANSFORMERS_AVAILABLE:
            try:
                self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
                logger.info("✅ Embedding model initialized")
            except Exception as e:
                logger.warning(f"Embedding model initialization failed: {e}")
        
        logger.info("Advanced NLP Service initialization completed")

    async def chat(self, message: str, conversation_id: str, user_id: Optional[int] = None) -> Dict[str, Any]:
        """Advanced chat with context awareness"""
        start_time = time.time()
        
        # Get conversation context
        context = self._get_conversation_context(conversation_id)
        
        # Detect language
        language = await self._detect_language(message)
        
        # Analyze sentiment
        sentiment_data = await self._analyze_sentiment(message)
        
        # Generate response
        response_text = await self._generate_response(message, context, language)
        
        # Update conversation history
        self._update_conversation_history(conversation_id, message, response_text)
        
        processing_time = time.time() - start_time
        
        return {
            "response": response_text,
            "language": language,
            "sentiment": sentiment_data,
            "conversation_id": conversation_id,
            "processing_time": processing_time,
            "model_used": self._get_active_model(),
            "context_length": len(context)
        }

    async def _generate_response(self, message: str, context: List[str], language: str) -> str:
        """Generate response using available models"""
        
        # Try OpenAI first if available
        if self.openai_client:
            try:
                return await self._generate_openai_response(message, context, language)
            except Exception as e:
                logger.warning(f"OpenAI generation failed: {e}")
        
        # Try local model
        if self.local_model and self.local_tokenizer:
            try:
                return await self._generate_local_response(message, context)
            except Exception as e:
                logger.warning(f"Local model generation failed: {e}")
        
        # Fallback to rule-based response
        return await self._generate_fallback_response(message, language)

    async def _generate_openai_response(self, message: str, context: List[str], language: str) -> str:
        """Generate response using OpenAI"""
        
        # Build conversation context
        messages = [
            {"role": "system", "content": f"You are EyayOS, a helpful AI assistant. Respond in {language} if the user speaks in {language}, otherwise use English. Be concise but helpful."}
        ]
        
        # Add context
        for i, ctx_msg in enumerate(context[-6:]):  # Last 6 messages
            role = "user" if i % 2 == 0 else "assistant"
            messages.append({"role": role, "content": ctx_msg})
        
        # Add current message
        messages.append({"role": "user", "content": message})
        
        response = await asyncio.to_thread(
            self.openai_client.chat.completions.create,
            model="gpt-3.5-turbo",
            messages=messages,
            max_tokens=150,
            temperature=0.7
        )
        
        return response.choices[0].message.content.strip()

    async def _generate_local_response(self, message: str, context: List[str]) -> str:
        """Generate response using local model"""
        
        # Prepare input with context
        context_text = " ".join(context[-3:]) if context else ""
        input_text = f"{context_text} {message}" if context_text else message
        
        # Tokenize
        inputs = self.local_tokenizer.encode(input_text + self.local_tokenizer.eos_token, return_tensors='pt')
        
        # Generate
        with torch.no_grad():
            outputs = self.local_model.generate(
                inputs,
                max_length=inputs.shape[1] + 50,
                num_return_sequences=1,
                temperature=0.7,
                do_sample=True,
                pad_token_id=self.local_tokenizer.eos_token_id
            )
        
        # Decode response
        response = self.local_tokenizer.decode(outputs[0][inputs.shape[1]:], skip_special_tokens=True)
        return response.strip() or "I understand. Could you tell me more?"

    async def _generate_fallback_response(self, message: str, language: str) -> str:
        """Fallback rule-based responses"""
        
        message_lower = message.lower()
        
        # Greeting responses
        if any(word in message_lower for word in ['hello', 'hi', 'hey', 'merhaba', 'selam']):
            responses = {
                'en': "Hello! I'm EyayOS, your AI assistant. How can I help you today?",
                'tr': "Merhaba! Ben EyayOS, AI asistanınız. Size nasıl yardımcı olabilirim?",
                'default': "Hello! How can I assist you today?"
            }
            return responses.get(language, responses['default'])
        
        # Question responses
        if '?' in message:
            responses = {
                'en': "That's an interesting question! I'm still learning, but I'd be happy to help you explore that topic.",
                'tr': "İlginç bir soru! Hala öğreniyorum ama bu konuyu keşfetmenize yardımcı olmaktan mutluluk duyarım.",
                'default': "I understand your question. Let me think about that..."
            }
            return responses.get(language, responses['default'])
        
        # Default responses
        responses = {
            'en': "I understand. Could you tell me more about what you're thinking?",
            'tr': "Anlıyorum. Ne düşündüğünüz hakkında daha fazla bilgi verebilir misiniz?",
            'default': "That's interesting. Please continue..."
        }
        return responses.get(language, responses['default'])

    async def _detect_language(self, text: str) -> str:
        """Detect text language"""
        if not ANALYSIS_AVAILABLE:
            return "en"
        
        try:
            detected = detect(text)
            return detected if detected in ['en', 'tr', 'de', 'fr', 'es'] else 'en'
        except:
            return "en"

    async def _analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Analyze text sentiment"""
        if not ANALYSIS_AVAILABLE:
            return {"sentiment": "neutral", "confidence": 0.5}
        
        try:
            blob = TextBlob(text)
            polarity = blob.sentiment.polarity
            
            if polarity > 0.1:
                sentiment = "positive"
            elif polarity < -0.1:
                sentiment = "negative"
            else:
                sentiment = "neutral"
            
            return {
                "sentiment": sentiment,
                "confidence": abs(polarity),
                "polarity": polarity
            }
        except:
            return {"sentiment": "neutral", "confidence": 0.5}

    def _get_conversation_context(self, conversation_id: str) -> List[str]:
        """Get conversation history"""
        return self.conversation_history.get(conversation_id, [])

    def _update_conversation_history(self, conversation_id: str, user_message: str, ai_response: str):
        """Update conversation history"""
        if conversation_id not in self.conversation_history:
            self.conversation_history[conversation_id] = []
        
        history = self.conversation_history[conversation_id]
        history.extend([user_message, ai_response])
        
        # Keep only last 20 messages
        if len(history) > 20:
            self.conversation_history[conversation_id] = history[-20:]

    def _get_active_model(self) -> str:
        """Get currently active model name"""
        if self.openai_client:
            return "OpenAI GPT-3.5"
        elif self.local_model:
            return "DialoGPT-medium (Local)"
        else:
            return "Rule-based Fallback"

    async def analyze_text_advanced(self, text: str, language: str = "auto") -> Dict[str, Any]:
        """Advanced text analysis"""
        start_time = time.time()
        
        # Detect language if auto
        if language == "auto":
            language = await self._detect_language(text)
        
        # Sentiment analysis
        sentiment_data = await self._analyze_sentiment(text)
        
        # Basic statistics
        words = text.split()
        sentences = text.split('.')
        
        # Extract entities (basic)
        entities = await self._extract_entities(text)
        
        # Generate embedding if available
        embedding = None
        if self.embedding_model:
            try:
                embedding = self.embedding_model.encode([text])[0].tolist()
            except:
                pass
        
        processing_time = time.time() - start_time
        
        return {
            "language": language,
            "sentiment": sentiment_data["sentiment"],
            "confidence": sentiment_data["confidence"],
            "word_count": len(words),
            "sentence_count": len([s for s in sentences if s.strip()]),
            "character_count": len(text),
            "entities": entities,
            "embedding": embedding,
            "processing_time": processing_time
        }

    async def _extract_entities(self, text: str) -> List[str]:
        """Basic entity extraction"""
        # Simple rule-based entity extraction
        entities = []
        words = text.split()
        
        for word in words:
            # Capitalized words (potential names/places)
            if word[0].isupper() and len(word) > 2:
                entities.append(word)
        
        return list(set(entities))[:10]  # Limit to 10 unique entities

    async def get_conversation_summary(self, conversation_id: str) -> Dict[str, Any]:
        """Get conversation summary"""
        history = self._get_conversation_context(conversation_id)
        
        if not history:
            return {"summary": "No conversation history", "message_count": 0}
        
        message_count = len(history)
        user_messages = [history[i] for i in range(0, len(history), 2)]
        ai_messages = [history[i] for i in range(1, len(history), 2)]
        
        # Simple summary
        summary = f"Conversation with {len(user_messages)} user messages and {len(ai_messages)} AI responses."
        
        return {
            "summary": summary,
            "message_count": message_count,
            "user_message_count": len(user_messages),
            "ai_message_count": len(ai_messages),
            "last_message": history[-1] if history else None
        }
