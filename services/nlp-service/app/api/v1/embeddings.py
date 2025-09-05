from fastapi import APIRouter
from app.schemas.text import EmbeddingRequest, EmbeddingResponse
import random

router = APIRouter()

@router.post("/", response_model=EmbeddingResponse)
async def create_embeddings(request: EmbeddingRequest):
    # Mock embeddings (gerçek model sonra eklenecek)
    dimensions = 384  # MiniLM model dimension
    
    embeddings = []
    for text in request.texts:
        # Mock embedding - gerçekte sentence transformer kullanacağız
        embedding = [random.uniform(-1, 1) for _ in range(dimensions)]
        embeddings.append(embedding)
    
    return EmbeddingResponse(
        embeddings=embeddings,
        model=request.model or "all-MiniLM-L6-v2",
        dimensions=dimensions
    )

@router.get("/models")
async def get_available_models():
    return {
        "models": [
            "all-MiniLM-L6-v2",
            "all-mpnet-base-v2",
            "paraphrase-multilingual-MiniLM-L12-v2"
        ],
        "default": "all-MiniLM-L6-v2"
    }
