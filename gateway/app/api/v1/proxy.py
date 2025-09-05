from fastapi import APIRouter, Request, HTTPException, Depends
from fastapi.responses import Response
import httpx
from app.core.config import settings

router = APIRouter()

async def get_current_user(request: Request):
    """Middleware'den gelen user bilgisini al"""
    return getattr(request.state, 'user', None)

@router.api_route("/auth/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_auth(path: str, request: Request):
    """Auth service'e proxy"""
    return await proxy_request(settings.AUTH_SERVICE_URL, f"api/v1/auth/{path}", request)

@router.api_route("/nlp/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_nlp(path: str, request: Request, user=Depends(get_current_user)):
    """NLP service'e proxy (auth gerekli)"""
    return await proxy_request(settings.NLP_SERVICE_URL, f"api/v1/{path}", request)

@router.api_route("/memory/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_memory(path: str, request: Request, user=Depends(get_current_user)):
    """Memory service'e proxy (auth gerekli)"""
    return await proxy_request(settings.MEMORY_SERVICE_URL, f"api/v1/{path}", request)

# Kısa yollar - daha kolay kullanım için
@router.api_route("/text/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_text(path: str, request: Request, user=Depends(get_current_user)):
    """Text analysis için kısa yol"""
    return await proxy_request(settings.NLP_SERVICE_URL, f"api/v1/text/{path}", request)

@router.api_route("/chat/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_chat(path: str, request: Request, user=Depends(get_current_user)):
    """Chat için kısa yol"""
    return await proxy_request(settings.NLP_SERVICE_URL, f"api/v1/chat/{path}", request)

@router.api_route("/memories/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_memories(path: str, request: Request, user=Depends(get_current_user)):
    """Memories için kısa yol"""
    return await proxy_request(settings.MEMORY_SERVICE_URL, f"api/v1/memories/{path}", request)

@router.api_route("/search/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_search(path: str, request: Request, user=Depends(get_current_user)):
    """Search için kısa yol"""
    return await proxy_request(settings.MEMORY_SERVICE_URL, f"api/v1/search/{path}", request)

@router.api_route("/conversations/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_conversations(path: str, request: Request, user=Depends(get_current_user)):
    """Conversations için kısa yol"""
    return await proxy_request(settings.MEMORY_SERVICE_URL, f"api/v1/conversations/{path}", request)

async def proxy_request(service_url: str, path: str, request: Request):
    """Generic proxy function"""
    # Request body'yi al
    body = await request.body()
    
    # Headers'ı kopyala (bazılarını filtrele)
    headers = dict(request.headers)
    headers.pop('host', None)
    headers.pop('content-length', None)
    
    # Target URL
    target_url = f"{service_url}/{path}"
    if request.query_params:
        target_url += f"?{request.query_params}"
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.request(
                method=request.method,
                url=target_url,
                headers=headers,
                content=body,
                timeout=30.0
            )
            
            # Response headers'ı kopyala
            response_headers = dict(response.headers)
            response_headers.pop('content-length', None)
            response_headers.pop('transfer-encoding', None)
            
            return Response(
                content=response.content,
                status_code=response.status_code,
                headers=response_headers,
                media_type=response.headers.get('content-type')
            )
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Service timeout")
    except httpx.ConnectError:
        raise HTTPException(status_code=503, detail="Service unavailable")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Proxy error: {str(e)}")

@router.api_route("/speech/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_speech(path: str, request: Request, user=Depends(get_current_user)):
    """Speech service'e proxy (auth gerekli)"""
    return await proxy_request(settings.SPEECH_SERVICE_URL, f"api/v1/{path}", request)

# Kısa yollar
@router.api_route("/stt/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_stt(path: str, request: Request, user=Depends(get_current_user)):
    """Speech-to-text için kısa yol"""
    return await proxy_request(settings.SPEECH_SERVICE_URL, f"api/v1/stt/{path}", request)

@router.api_route("/tts/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_tts(path: str, request: Request, user=Depends(get_current_user)):
    """Text-to-speech için kısa yol"""
    return await proxy_request(settings.SPEECH_SERVICE_URL, f"api/v1/tts/{path}", request)

@router.api_route("/voice/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_voice(path: str, request: Request, user=Depends(get_current_user)):
    """Voice commands için kısa yol"""
    return await proxy_request(settings.SPEECH_SERVICE_URL, f"api/v1/voice/{path}", request)

@router.api_route("/vision/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_vision(path: str, request: Request, user=Depends(get_current_user)):
    """Vision service'e proxy (auth gerekli)"""
    return await proxy_request(settings.VISION_SERVICE_URL, f"api/v1/{path}", request)

# Kısa yollar
@router.api_route("/image/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_image(path: str, request: Request, user=Depends(get_current_user)):
    """Image analysis için kısa yol"""
    return await proxy_request(settings.VISION_SERVICE_URL, f"api/v1/image/{path}", request)

@router.api_route("/detect/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_detect(path: str, request: Request, user=Depends(get_current_user)):
    """Object detection için kısa yol"""
    return await proxy_request(settings.VISION_SERVICE_URL, f"api/v1/detect/{path}", request)

@router.api_route("/face/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_face(path: str, request: Request, user=Depends(get_current_user)):
    """Face recognition için kısa yol"""
    return await proxy_request(settings.VISION_SERVICE_URL, f"api/v1/face/{path}", request)

@router.api_route("/ocr/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_ocr(path: str, request: Request, user=Depends(get_current_user)):
    """OCR için kısa yol"""
    return await proxy_request(settings.VISION_SERVICE_URL, f"api/v1/ocr/{path}", request)

@router.api_route("/reasoning/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_reasoning(path: str, request: Request, user=Depends(get_current_user)):
    """Reasoning service'e proxy (auth gerekli)"""
    return await proxy_request(settings.REASONING_SERVICE_URL, f"api/v1/{path}", request)

# Kısa yollar
@router.api_route("/reason/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_reason(path: str, request: Request, user=Depends(get_current_user)):
    """Reasoning için kısa yol"""
    return await proxy_request(settings.REASONING_SERVICE_URL, f"api/v1/reasoning/{path}", request)

@router.api_route("/plan/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_plan(path: str, request: Request, user=Depends(get_current_user)):
    """Planning için kısa yol"""
    return await proxy_request(settings.REASONING_SERVICE_URL, f"api/v1/planning/{path}", request)

@router.api_route("/decide/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_decide(path: str, request: Request, user=Depends(get_current_user)):
    """Decision making için kısa yol"""
    return await proxy_request(settings.REASONING_SERVICE_URL, f"api/v1/decisions/{path}", request)

@router.api_route("/knowledge/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_knowledge(path: str, request: Request, user=Depends(get_current_user)):
    """Knowledge graph için kısa yol"""
    return await proxy_request(settings.REASONING_SERVICE_URL, f"api/v1/knowledge/{path}", request)
