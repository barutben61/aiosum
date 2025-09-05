import asyncio
import time
import logging
from typing import List, Dict, Any, Optional
from langdetect import detect
from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM
import torch

logger = logging.getLogger(__name__)

class HybridNLPService:
    def __init__(self):
        self.local_model = None
        self.local_tokenizer = None
        self.sentiment_pipeline = None
        self.conversation_history = {}
        self.models_status = {
            "openai": False,
            "local_chat": False,
            "embeddings": False,
            "sentiment": False
        }

    async def initialize(self):
        logger.info("Initializing Hybrid NLP Service...")
        await self._init_local_models()
        await self._init_sentiment()
        logger.info(f"Available models: {self.get_available_models()}")

