from fastapi import APIRouter, HTTPException
from app.schemas.nlp import TextAnalysisRequest, TextAnalysisResponse
from app.services.hybrid_nlp_service import HybridNLPService

router = APIRouter()

# Global service instance
nlp_service = HybridNLPService()

@router.post("/analyze", response_model=TextAnalysisResponse)
async def analyze_text_advanced(request: TextAnalysisRequest):
    """🔍 Gelişmiş Metin Analizi v2"""
    try:
        analysis = await nlp_service.analyze_text_advanced(
            text=request.text,
            language=request.language
        )
        
        return TextAnalysisResponse(**analysis)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis error: {str(e)}")

@router.post("/sentiment")
async def analyze_sentiment_only(text: str):
    """😊 Hızlı Duygu Analizi"""
    try:
        sentiment = await nlp_service._analyze_sentiment_advanced(text)
        
        return {
            "text": text,
            "sentiment": sentiment["sentiment"],
            "confidence": sentiment["confidence"],
            "polarity": sentiment.get("polarity", 0),
            "method": sentiment.get("method", "basic")
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Sentiment error: {str(e)}")

@router.post("/keywords")
async def extract_keywords_advanced(text: str, max_keywords: int = 10):
    """🔑 Anahtar Kelime Çıkarımı"""
    try:
        keywords = await nlp_service._extract_keywords_advanced(text)
        
        return {
            "text": text,
            "keywords": keywords[:max_keywords],
            "total_keywords": len(keywords)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Keyword extraction error: {str(e)}")

@router.post("/entities")
async def extract_entities(text: str):
    """🏷️ Varlık Çıkarımı"""
    try:
        entities = await nlp_service._extract_entities_advanced(text)
        
        return {
            "text": text,
            "entities": entities,
            "entity_count": len(entities)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Entity extraction error: {str(e)}")

@router.post("/similarity")
async def calculate_similarity(text1: str, text2: str):
    """🔄 Metin Benzerliği"""
    try:
        # Basit benzerlik hesaplama
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        similarity = len(intersection) / len(union) if union else 0
        
        return {
            "text1": text1,
            "text2": text2,
            "similarity_score": float(similarity),
            "method": "jaccard",
            "interpretation": {
                "very_similar": similarity > 0.8,
                "similar": similarity > 0.6,
                "somewhat_similar": similarity > 0.4,
                "different": similarity <= 0.4
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Similarity error: {str(e)}")
