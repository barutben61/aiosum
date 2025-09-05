from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import proxy
from app.core.config import settings
import httpx

app = FastAPI(
    title="EyayOS API Gateway",
    description="Central API Gateway for EyayOS AI Operating System",
    version="0.1.0"
)

# CORS middleware - Web UI için
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(proxy.router, prefix="/api/v1")

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "api-gateway"}

@app.get("/")
async def root():
    return {"message": "EyayOS API Gateway", "version": "0.1.0"}

@app.get("/services/status")
async def services_status():
    services = {
        "auth": settings.AUTH_SERVICE_URL,
        "nlp": settings.NLP_SERVICE_URL,
        "memory": settings.MEMORY_SERVICE_URL,
        "speech": settings.SPEECH_SERVICE_URL,
        "vision": settings.VISION_SERVICE_URL,
        "reasoning": settings.REASONING_SERVICE_URL
    }
    
    status = {}
    for name, url in services.items():
        try:
            async with httpx.AsyncClient(timeout=3.0) as client:
                response = await client.get(f"{url}/health")
                status[name] = {
                    "url": url,
                    "status": "healthy" if response.status_code == 200 else "unhealthy"
                }
        except:
            status[name] = {
                "url": url,
                "status": "down"
            }
    
    return {"services": status}
