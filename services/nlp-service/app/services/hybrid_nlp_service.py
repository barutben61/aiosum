import asyncio
import time
import json
import logging
from typing import List, Dict, Any, Optional, Tuple
from app.core.config import settings

# AI Models imports
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    from transformers import (
        AutoTokenizer, AutoModelForCausalLM, 
        pipeline, set_seed
    )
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
    from langdetect import detect, DetectorFactory
    from textblob import TextBlob
    DetectorFactory.seed = 0  # Consistent results
    TEXT_ANALYSIS_AVAILABLE = True
except ImportError:
    TEXT_ANALYSIS_AVAILABLE = False

logger = logging.getLogger(__name__)

class HybridNLPService:
    def __init__(self):
        # Model instances
        self.openai_client = None
        self.local_model = None
        self.local_tokenizer = None
        self.embedding_model = None
        self.sentiment_pipeline = None
        
        # Conversation management
        self.conversation_history = {}
        self.model_preferences = {}  # User model preferences
        
        # Model status
        self.models_status = {
            "openai": False,
            "local_chat": False,
            "embeddings": False,
            "sentiment": False
        }

    async def initialize(self):
        """Initialize all available AI models"""
        logger.info("🚀 Initializing Hybrid NLP Service v2...")
        
        # Initialize OpenAI
        await self._init_openai()
        
        # Initialize local models
        await self._init_local_models()
        
        # Initialize embeddings
        await self._init_embeddings()
        
        # Initialize sentiment analysis
        await self._init_sentiment()
        
        logger.info(f"✅ Hybrid NLP Service v2 initialized. Available models: {self.get_available_models()}")

    async def _init_openai(self):
        """Initialize OpenAI client"""
        if OPENAI_AVAILABLE and settings.OPENAI_API_KEY:
            try:
                self.openai_client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
                
                # Test connection
                await asyncio.to_thread(
                    self.openai_client.chat.completions.create,
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": "test"}],
                    max_tokens=1
                )
                
                self.models_status["openai"] = True
                logger.info("✅ OpenAI GPT-3.5 initialized")
                
            except Exception as e:
                logger.warning(f"❌ OpenAI initialization failed: {e}")
        else:
            logger.info("⚠️ OpenAI not available (missing API key or library)")

    async def _init_local_models(self):
        """Initialize local Hugging Face models"""
        if not TRANSFORMERS_AVAILABLE:
            logger.info("⚠️ Transformers not available")
            return
            
        try:
            logger.info("📥 Loading local chat model (this may take a few minutes)...")
            
            model_name = "microsoft/DialoGPT-small"  # Smaller model for faster loading
            
            self.local_tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.local_model = AutoModelForCausalLM.from_pretrained(model_name)
            
            # Add padding token
            if self.local_tokenizer.pad_token is None:
                self.local_tokenizer.pad_token = self.local_tokenizer.eos_token
            
            self.models_status["local_chat"] = True
            logger.info("✅ Local chat model (DialoGPT-small) initialized")
            
        except Exception as e:
            logger.warning(f"❌ Local model initialization failed: {e}")

    async def _init_embeddings(self):
        """Initialize embedding model"""
        if not SENTENCE_TRANSFORMERS_AVAILABLE:
            logger.info("⚠️ Sentence transformers not available")
            return
            
        try:
            logger.info("📥 Loading embedding model...")
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            self.models_status["embeddings"] = True
            logger.info("✅ Embedding model initialized")
            
        except Exception as e:
            logger.warning(f"❌ Embedding model initialization failed: {e}")

    async def _init_sentiment(self):
        """Initialize sentiment analysis"""
        if not TRANSFORMERS_AVAILABLE:
            return
            
        try:
            self.sentiment_pipeline = pipeline(
                "sentiment-analysis",
                model="cardiffnlp/twitter-roberta-base-sentiment-latest",
                return_all_scores=True
            )
            self.models_status["sentiment"] = True
            logger.info("✅ Advanced sentiment analysis initialized")
            
        except Exception as e:
            logger.warning(f"❌ Advanced sentiment analysis failed, using basic: {e}")

    async def chat(self, message: str, conversation_id: str, 
                  user_id: Optional[int] = None, 
                  preferred_model: str = "auto") -> Dict[str, Any]:
        """Hybrid chat with multiple AI models"""
        start_time = time.time()
        
        # Get conversation context
        context = self._get_conversation_context(conversation_id)
        
        # Detect language
        language = await self._detect_language(message)
        
        # Analyze sentiment
        sentiment_data = await self._analyze_sentiment_advanced(message)
        
        # Choose best available model
        model_used = self._choose_best_model(preferred_model, language)
        
        # Generate response
        response_text = await self._generate_hybrid_response(
            message, context, language, model_used
        )
        
        # Update conversation history
        self._update_conversation_history(conversation_id, message, response_text)
        
        processing_time = time.time() - start_time
        
        return {
            "response": response_text,
            "language": language,
            "sentiment": sentiment_data,
            "conversation_id": conversation_id,
            "processing_time": processing_time,
            "model_used": model_used,
            "context_length": len(context),
            "available_models": self.get_available_models()
        }

    def _choose_best_model(self, preferred: str, language: str) -> str:
        """Choose the best available model"""
        
        if preferred == "openai" and self.models_status["openai"]:
            return "openai-gpt-3.5"
        elif preferred == "local" and self.models_status["local_chat"]:
            return "local-dialogpt"
        elif preferred == "auto":
            # Auto-select best available
            if self.models_status["openai"]:
                return "openai-gpt-3.5"
            elif self.models_status["local_chat"]:
                return "local-dialogpt"
            else:
                return "rule-based"
        else:
            return "rule-based"

    async def _generate_hybrid_response(self, message: str, context: List[str], 
                                       language: str, model: str) -> str:
        """Generate response using specified model"""
        
        try:
            if model == "openai-gpt-3.5":
                return await self._generate_openai_response(message, context, language)
            elif model == "local-dialogpt":
                return await self._generate_local_response(message, context)
            else:
                return await self._generate_rule_based_response(message, language)
                
        except Exception as e:
            logger.warning(f"Model {model} failed: {e}, falling back to rule-based")
            return await self._generate_rule_based_response(message, language)

    async def _generate_openai_response(self, message: str, context: List[str], language: str) -> str:
        """Generate response using OpenAI GPT"""
        
        # Build system prompt based on language
        system_prompts = {
            "tr": "Sen EyayOS adında yardımcı bir AI asistanısın. Türkçe konuş, kısa ve yararlı cevaplar ver.",
            "en": "You are EyayOS, a helpful AI assistant. Be concise, friendly, and helpful.",
            "default": "You are EyayOS, a helpful AI assistant. Respond in the user's language."
        }
        
        system_prompt = system_prompts.get(language, system_prompts["default"])
        
        # Build conversation
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add context (last 6 messages)
        for i, ctx_msg in enumerate(context[-6:]):
            role = "user" if i % 2 == 0 else "assistant"
            messages.append({"role": role, "content": ctx_msg})
        
        # Add current message
        messages.append({"role": "user", "content": message})
        
        # Generate response
        response = await asyncio.to_thread(
            self.openai_client.chat.completions.create,
            model="gpt-3.5-turbo",
            messages=messages,
            max_tokens=settings.MAX_RESPONSE_LENGTH,
            temperature=settings.DEFAULT_TEMPERATURE
        )
        
        return response.choices[0].message.content.strip()

    async def _generate_local_response(self, message: str, context: List[str]) -> str:
        """Generate response using local DialoGPT"""
        
        # Prepare input
        context_text = " ".join(context[-2:]) if context else ""
        input_text = f"{context_text} {message}".strip()
        
        # Tokenize
        inputs = self.local_tokenizer.encode(
            input_text + self.local_tokenizer.eos_token, 
            return_tensors='pt',
            max_length=512,
            truncation=True
        )
        
        # Generate
        with torch.no_grad():
            outputs = await asyncio.to_thread(
                self.local_model.generate,
                inputs,
                max_length=inputs.shape[1] + 50,
                num_return_sequences=1,
                temperature=0.7,
                do_sample=True,
                pad_token_id=self.local_tokenizer.eos_token_id,
                no_repeat_ngram_size=2
            )
        
        # Decode response
        response = self.local_tokenizer.decode(
            outputs[0][inputs.shape[1]:], 
            skip_special_tokens=True
        )
        
        return response.strip() or "I understand. Could you tell me more?"

    async def _generate_rule_based_response(self, message: str, language: str) -> str:
        """Fallback rule-based responses"""
        
        message_lower = message.lower()
        
        # Turkish responses
        if language == "tr":
            if any(word in message_lower for word in ['merhaba', 'selam', 'hey']):
                return "Merhaba! Ben EyayOS, AI asistanınız. Size nasıl yardımcı olabilirim?"
            elif any(word in message_lower for word in ['nasılsın', 'nasıl gidiyor']):
                return "Ben bir AI'yım, her zaman iyiyim! Siz nasılsınız?"
            elif any(word in message_lower for word in ['teşekkür', 'sağol', 'mersi']):
                return "Rica ederim! Başka bir konuda yardımcı olabilir miyim?"
            elif '?' in message:
                return "İlginç bir soru! Bu konuda size yardımcı olmaya çalışayım."
            else:
                return "Anlıyorum. Bu konuda daha fazla bilgi verebilir misiniz?"
        
        # English responses
        else:
            if any(word in message_lower for word in ['hello', 'hi', 'hey']):
                return "Hello! I'm EyayOS, your AI assistant. How can I help you today?"
            elif any(word in message_lower for word in ['how are you', 'how do you do']):
                return "I'm an AI, so I'm always doing well! How are you?"
            elif any(word in message_lower for word in ['thank', 'thanks']):
                return "You're welcome! Is there anything else I can help with?"
            elif '?' in message:
                return "That's an interesting question! Let me help you explore that."
            else:
                return "I understand. Could you tell me more about that?"

    async def _detect_language(self, text: str) -> str:
        """Advanced language detection"""
        if not TEXT_ANALYSIS_AVAILABLE:
            # Simple fallback
            return "tr" if any(word in text.lower() for word in ['ve', 'bir', 'bu', 'şu', 'merhaba']) else "en"
        
        try:
            detected = detect(text)
            supported_languages = ['en', 'tr', 'de', 'fr', 'es']
            return detected if detected in supported_languages else 'en'
        except:
            return "en"

    async def _analyze_sentiment_advanced(self, text: str) -> Dict[str, Any]:
        """Advanced sentiment analysis"""
        
        # Try advanced model first
        if self.sentiment_pipeline:
            try:
                results = await asyncio.to_thread(self.sentiment_pipeline, text)
                
                # Convert to our format
                sentiment_map = {
                    'LABEL_0': 'negative',  # Negative
                    'LABEL_1': 'neutral',   # Neutral  
                    'LABEL_2': 'positive'   # Positive
                }
                
                best_result = max(results[0], key=lambda x: x['score'])
                sentiment = sentiment_map.get(best_result['label'], 'neutral')
                confidence = best_result['score']
                
                return {
                    "sentiment": sentiment,
                    "confidence": confidence,
                    "polarity": confidence if sentiment == "positive" else -confidence if sentiment == "negative" else 0,
                    "method": "advanced"
                }
                
            except Exception as e:
                logger.warning(f"Advanced sentiment failed: {e}")
        
                # Fallback to basic sentiment
        return await self._analyze_sentiment_basic(text)

    async def _analyze_sentiment_basic(self, text: str) -> Dict[str, Any]:
        """Basic sentiment analysis fallback"""
        
        if TEXT_ANALYSIS_AVAILABLE:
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
                    "confidence": abs(polarity) if polarity != 0 else 0.5,
                    "polarity": polarity,
                    "method": "textblob"
                }
            except:
                pass
        
        # Simple rule-based fallback
        positive_words = ['good', 'great', 'awesome', 'happy', 'love', 'excellent', 'wonderful', 
                         'güzel', 'harika', 'mükemmel', 'mutlu', 'seviyorum', 'muhteşem']
        negative_words = ['bad', 'terrible', 'hate', 'sad', 'awful', 'horrible', 'worst',
                         'kötü', 'berbat', 'nefret', 'üzgün', 'korkunç']
        
        text_lower = text.lower()
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        if positive_count > negative_count:
            sentiment = "positive"
            confidence = min(0.9, 0.6 + positive_count * 0.1)
        elif negative_count > positive_count:
            sentiment = "negative"
            confidence = min(0.9, 0.6 + negative_count * 0.1)
        else:
            sentiment = "neutral"
            confidence = 0.5
        
        return {
            "sentiment": sentiment,
            "confidence": confidence,
            "polarity": confidence if sentiment == "positive" else -confidence if sentiment == "negative" else 0,
            "method": "rule-based"
        }

    def _get_conversation_context(self, conversation_id: str) -> List[str]:
        """Get conversation history"""
        return self.conversation_history.get(conversation_id, [])

    def _update_conversation_history(self, conversation_id: str, user_message: str, ai_response: str):
        """Update conversation history"""
        if conversation_id not in self.conversation_history:
            self.conversation_history[conversation_id] = []
        
        history = self.conversation_history[conversation_id]
        history.extend([user_message, ai_response])
        
        # Keep only last N messages
        max_history = settings.MAX_CONVERSATION_HISTORY
        if len(history) > max_history:
            self.conversation_history[conversation_id] = history[-max_history:]

    def get_available_models(self) -> List[str]:
        """Get list of available models"""
        available = []
        if self.models_status["openai"]:
            available.append("openai-gpt-3.5")
        if self.models_status["local_chat"]:
            available.append("local-dialogpt")
        available.append("rule-based")  # Always available
        return available

    def get_models_status(self) -> Dict[str, bool]:
        """Get detailed models status"""
        return self.models_status.copy()

    async def analyze_text_advanced(self, text: str, language: str = "auto") -> Dict[str, Any]:
        """Advanced text analysis with multiple models"""
        start_time = time.time()
        
        # Language detection
        if language == "auto":
            language = await self._detect_language(text)
        
        # Sentiment analysis
        sentiment_data = await self._analyze_sentiment_advanced(text)
        
        # Basic statistics
        words = text.split()
        sentences = [s.strip() for s in text.split('.') if s.strip()]
        
        # Entity extraction
        entities = await self._extract_entities_advanced(text)
        
        # Generate embedding if available
        embedding = None
        if self.embedding_model:
            try:
                embedding = await asyncio.to_thread(
                    self.embedding_model.encode, [text]
                )
                embedding = embedding[0].tolist()
            except Exception as e:
                logger.warning(f"Embedding generation failed: {e}")
        
        # Keyword extraction
        keywords = await self._extract_keywords_advanced(text)
        
        processing_time = time.time() - start_time
        
        return {
            "language": language,
            "sentiment": sentiment_data["sentiment"],
            "confidence": sentiment_data["confidence"],
            "sentiment_method": sentiment_data["method"],
            "word_count": len(words),
            "sentence_count": len(sentences),
            "character_count": len(text),
            "entities": entities,
            "keywords": keywords,
            "embedding": embedding,
            "embedding_available": embedding is not None,
            "processing_time": processing_time
        }

    async def _extract_entities_advanced(self, text: str) -> List[Dict[str, Any]]:
        """Advanced entity extraction"""
        entities = []
        
        # Simple rule-based entity extraction
        words = text.split()
        
        for word in words:
            clean_word = word.strip('.,!?;:"()[]{}')
            
            # Potential person names (capitalized, not at sentence start)
            if (clean_word[0].isupper() and len(clean_word) > 2 and 
                word != words[0] and not clean_word.isupper()):
                entities.append({
                    "text": clean_word,
                    "type": "PERSON",
                    "confidence": 0.7
                })
            
            # Potential organizations (all caps, length > 2)
            elif clean_word.isupper() and len(clean_word) > 2:
                entities.append({
                    "text": clean_word,
                    "type": "ORG",
                    "confidence": 0.6
                })
        
        # Remove duplicates and limit
        seen = set()
        unique_entities = []
        for entity in entities:
            if entity["text"] not in seen:
                seen.add(entity["text"])
                unique_entities.append(entity)
        
        return unique_entities[:10]

    async def _extract_keywords_advanced(self, text: str) -> List[Dict[str, Any]]:
        """Advanced keyword extraction"""
        
        words = text.lower().split()
        
        # Stop words (expanded)
        stop_words = {
            've', 'ile', 'bir', 'bu', 'şu', 'o', 'da', 'de', 'ki', 'mi', 'mu', 'mı', 'mü',
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 
            'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had'
        }
        
        # Word frequency
        word_freq = {}
        for word in words:
            clean_word = word.strip('.,!?;:"()[]{}')
            if len(clean_word) > 2 and clean_word not in stop_words:
                word_freq[clean_word] = word_freq.get(clean_word, 0) + 1
        
        # Convert to keyword objects
        keywords = []
        for word, freq in sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:10]:
            keywords.append({
                "word": word,
                "frequency": freq,
                "importance": min(1.0, freq / len(words) * 10)  # Normalized importance
            })
        
        return keywords

    async def get_conversation_summary(self, conversation_id: str) -> Dict[str, Any]:
        """Get detailed conversation summary"""
        history = self._get_conversation_context(conversation_id)
        
        if not history:
            return {
                "summary": "No conversation history",
                "message_count": 0,
                "user_message_count": 0,
                "ai_message_count": 0,
                "last_message": None,
                "conversation_topics": [],
                "sentiment_trend": "neutral"
            }
        
        message_count = len(history)
        user_messages = [history[i] for i in range(0, len(history), 2)]
        ai_messages = [history[i] for i in range(1, len(history), 2)]
        
        # Analyze conversation topics (simple keyword extraction from user messages)
        all_user_text = " ".join(user_messages)
        topics = await self._extract_keywords_advanced(all_user_text)
        conversation_topics = [topic["word"] for topic in topics[:5]]
        
        # Analyze sentiment trend
        if user_messages:
            recent_messages = user_messages[-3:]  # Last 3 user messages
            sentiments = []
            for msg in recent_messages:
                sentiment_data = await self._analyze_sentiment_advanced(msg)
                sentiments.append(sentiment_data["sentiment"])
            
            # Determine overall trend
            positive_count = sentiments.count("positive")
            negative_count = sentiments.count("negative")
            
            if positive_count > negative_count:
                sentiment_trend = "positive"
            elif negative_count > positive_count:
                sentiment_trend = "negative"
            else:
                sentiment_trend = "neutral"
        else:
            sentiment_trend = "neutral"
        
        summary = f"Conversation with {len(user_messages)} user messages and {len(ai_messages)} AI responses. Topics: {', '.join(conversation_topics[:3])}."
        
        return {
            "summary": summary,
            "message_count": message_count,
            "user_message_count": len(user_messages),
            "ai_message_count": len(ai_messages),
            "last_message": history[-1] if history else None,
            "conversation_topics": conversation_topics,
            "sentiment_trend": sentiment_trend,
            "models_used": self.get_available_models()
        }

    async def switch_model(self, conversation_id: str, model: str) -> Dict[str, Any]:
        """Switch AI model for a conversation"""
        available_models = self.get_available_models()
        
        if model not in available_models:
            return {
                "success": False,
                "message": f"Model '{model}' not available. Available models: {available_models}",
                "current_model": self.model_preferences.get(conversation_id, "auto")
            }
        
        self.model_preferences[conversation_id] = model
        
        return {
            "success": True,
            "message": f"Switched to model: {model}",
            "current_model": model,
            "available_models": available_models
        }

    def get_service_info(self) -> Dict[str, Any]:
        """Get comprehensive service information"""
        return {
            "service": "EyayOS Hybrid NLP Service",
            "version": "2.0.0",
            "models_status": self.get_models_status(),
            "available_models": self.get_available_models(),
            "features": {
                "chat": True,
                "sentiment_analysis": True,
                "language_detection": True,
                "entity_extraction": True,
                "keyword_extraction": True,
                "text_embeddings": self.models_status["embeddings"],
                "conversation_memory": True,
                "model_switching": True
            },
            "supported_languages": ["en", "tr", "de", "fr", "es"],
            "conversation_count": len(self.conversation_history)
        }
