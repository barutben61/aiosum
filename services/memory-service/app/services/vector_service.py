from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer
import uuid
import numpy as np
from typing import List, Optional, Tuple
from app.core.config import settings

class VectorService:
    def __init__(self):
        self.client = None
        self.model = None
        self.collection_name = "eyayos_memories"

    async def initialize(self):
        """Initialize Qdrant client and embedding model"""
        try:
            # Initialize Qdrant client
            if settings.QDRANT_API_KEY:
                self.client = QdrantClient(
                    url=settings.QDRANT_URL,
                    api_key=settings.QDRANT_API_KEY
                )
            else:
                self.client = QdrantClient(url=settings.QDRANT_URL)
            
            # Initialize embedding model
            self.model = SentenceTransformer(settings.EMBEDDING_MODEL)
            
            # Create collection if not exists
            await self._create_collection_if_not_exists()
            
        except Exception as e:
            print(f"Warning: Could not initialize vector service: {e}")
            # Fallback to mock mode
            self.client = None
            self.model = None

    async def _create_collection_if_not_exists(self):
        """Create Qdrant collection if it doesn't exist"""
        if not self.client:
            return
            
        try:
            collections = self.client.get_collections()
            collection_names = [col.name for col in collections.collections]
            
            if self.collection_name not in collection_names:
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=settings.EMBEDDING_DIMENSION,
                        distance=Distance.COSINE
                    )
                )
        except Exception as e:
            print(f"Error creating collection: {e}")

    def create_embedding(self, text: str) -> List[float]:
        """Create embedding for text"""
        if not self.model:
            # Mock embedding for development
            return [0.1] * settings.EMBEDDING_DIMENSION
        
        embedding = self.model.encode(text)
        return embedding.tolist()

    async def store_memory(self, memory_id: int, content: str, meta_data: dict = None) -> str:
        """Store memory in vector database"""
        vector_id = str(uuid.uuid4())
        
        if not self.client:
            return vector_id  # Mock mode
        
        try:
            embedding = self.create_embedding(content)
            
            point = PointStruct(
                id=vector_id,
                vector=embedding,
                payload={
                    "memory_id": memory_id,
                    "content": content,
                    "meta_data": meta_data or {}
                }
            )
            
            self.client.upsert(
                collection_name=self.collection_name,
                points=[point]
            )
            
            return vector_id
            
        except Exception as e:
            print(f"Error storing memory: {e}")
            return vector_id

    async def search_similar(self, query: str, limit: int = 10, threshold: float = 0.7) -> List[Tuple[dict, float]]:
        """Search for similar memories"""
        if not self.client:
            # Mock results for development
            return []
        
        try:
            query_embedding = self.create_embedding(query)
            
            search_result = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=limit,
                score_threshold=threshold
            )
            
            results = []
            for hit in search_result:
                results.append((hit.payload, hit.score))
            
            return results
            
        except Exception as e:
            print(f"Error searching memories: {e}")
            return []

    async def delete_memory(self, vector_id: str):
        """Delete memory from vector database"""
        if not self.client:
            return
        
        try:
            self.client.delete(
                collection_name=self.collection_name,
                points_selector=[vector_id]
            )
        except Exception as e:
            print(f"Error deleting memory: {e}")
