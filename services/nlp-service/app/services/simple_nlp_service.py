import asyncio
import time
import random
from typing import List, Dict, Any, Optional

class SimpleNLPService:
    def __init__(self):
        self.conversation_history = {}
        
    async def initialize(self):
        """Initialize simple NLP service"""
        print("✅ Simple NLP Service initialized")

    async def chat(self, message: str, conversation_id: str, user_id: Optional[int] = None) -> Dict[str, Any]:
        """Simple chat with basic responses"""
        start_time = time.time()
        
        # Get conversation context
        context = self._get_conversation_context(conversation_id)
        
        # Simple language detection
        language = "tr" if any(word in message.lower() for word in ['merhaba', 'nasılsın', 'teşekkür', 'günaydın']) else "en"
        
        # Simple sentiment
        sentiment_data = self._simple_sentiment(message)
        
        # Generate response
        response_text = self._generate_simple_response(message, language)
        
        # Update conversation history
        self._update_conversation_history(conversation_id, message, response_text)
        
        processing_time = time.time() - start_time
        
        return {
            "response": response_text,
            "language": language,
            "sentiment": sentiment_data,
            "conversation_id": conversation_id,
            "processing_time": processing_time,
            "model_used": "Simple Rule-based",
            "context_length": len(context)
        }

    def _generate_simple_response(self, message: str, language: str) -> str:
        """Generate simple rule-based responses"""
        
        message_lower = message.lower()
        
        # Turkish responses
        if language == "tr":
            if any(word in message_lower for word in ['merhaba', 'selam', 'hey']):
                responses = [
                    "Merhaba! Ben EyayOS, AI asistanınız. Size nasıl yardımcı olabilirim?",
                    "Selam! Bugün nasılsınız?",
                    "Merhaba! Hoş geldiniz!"
                ]
            elif any(word in message_lower for word in ['nasılsın', 'nasıl gidiyor']):
                responses = [
                    "Ben bir AI'yım, her zaman iyiyim! Siz nasılsınız?",
                    "Harika gidiyorum, teşekkür ederim! Siz nasılsınız?",
                    "İyiyim, size yardımcı olmaya hazırım!"
                ]
            elif any(word in message_lower for word in ['teşekkür', 'sağol', 'mersi']):
                responses = [
                    "Rica ederim! Başka bir konuda yardımcı olabilir miyim?",
                    "Ne demek! Her zaman buradayım.",
                    "Memnun oldum yardımcı olabildiğim için!"
                ]
            elif '?' in message:
                responses = [
                    "İlginç bir soru! Bu konuda düşünmeme izin verin.",
                    "Bu konuda size yardımcı olmaya çalışayım.",
                    "Güzel bir soru. Ne düşündüğünüzü merak ediyorum."
                ]
            else:
                responses = [
                    "Anlıyorum. Bu konuda daha fazla bilgi verebilir misiniz?",
                    "İlginç! Devam edin lütfen.",
                    "Bu konuda ne düşünüyorsunuz?"
                ]
        
        # English responses
        else:
            if any(word in message_lower for word in ['hello', 'hi', 'hey']):
                responses = [
                    "Hello! I'm EyayOS, your AI assistant. How can I help you today?",
                    "Hi there! How are you doing?",
                    "Hello! Welcome!"
                ]
            elif any(word in message_lower for word in ['how are you', 'how do you do']):
                responses = [
                    "I'm an AI, so I'm always doing well! How are you?",
                    "I'm great, thank you! How are you doing?",
                    "I'm doing well and ready to help!"
                ]
            elif any(word in message_lower for word in ['thank', 'thanks']):
                responses = [
                    "You're welcome! Is there anything else I can help with?",
                    "No problem! I'm always here to help.",
                    "Glad I could help!"
                ]
            elif '?' in message:
                responses = [
                    "That's an interesting question! Let me think about that.",
                    "I'd be happy to help you explore that topic.",
                    "Good question. What are your thoughts on this?"
                ]
            else:
                responses = [
                    "I understand. Could you tell me more about that?",
                    "That's interesting! Please continue.",
                    "What do you think about this topic?"
                ]
        
        return random.choice(responses)

    def _simple_sentiment(self, text: str) -> Dict[str, Any]:
        """Simple sentiment analysis"""
        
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
            "polarity": confidence if sentiment == "positive" else -confidence if sentiment == "negative" else 0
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
        
        # Keep only last 10 messages
        if len(history) > 10:
            self.conversation_history[conversation_id] = history[-10:]

    async def analyze_text_advanced(self, text: str, language: str = "auto") -> Dict[str, Any]:
        """Simple text analysis"""
        start_time = time.time()
        
        # Simple language detection
        if language == "auto":
            language = "tr" if any(word in text.lower() for word in ['ve', 'bir', 'bu', 'şu']) else "en"
        
        # Sentiment analysis
        sentiment_data = self._simple_sentiment(text)
        
        # Basic statistics
        words = text.split()
        sentences = [s.strip() for s in text.split('.') if s.strip()]
        
        # Simple entity extraction (capitalized words)
        entities = [word.strip('.,!?;:"()[]{}') for word in words if word[0].isupper() and len(word) > 2]
        entities = list(set(entities))[:5]  # Unique, max 5
        
        processing_time = time.time() - start_time
        
        return {
            "language": language,
            "sentiment": sentiment_data["sentiment"],
            "confidence": sentiment_data["confidence"],
            "word_count": len(words),
            "sentence_count": len(sentences),
            "character_count": len(text),
            "entities": entities,
            "embedding": None,
            "processing_time": processing_time
        }

    async def get_conversation_summary(self, conversation_id: str) -> Dict[str, Any]:
        """Get conversation summary"""
        history = self._get_conversation_context(conversation_id)
        
        if not history:
            return {
                "summary": "No conversation history",
                "message_count": 0,
                "user_message_count": 0,
                "ai_message_count": 0,
                "last_message": None
            }
        
        message_count = len(history)
        user_message_count = len([history[i] for i in range(0, len(history), 2)])
        ai_message_count = len([history[i] for i in range(1, len(history), 2)])
        
        summary = f"Conversation with {user_message_count} user messages and {ai_message_count} AI responses."
        
        return {
            "summary": summary,
            "message_count": message_count,
            "user_message_count": user_message_count,
            "ai_message_count": ai_message_count,
            "last_message": history[-1] if history else None
        }
