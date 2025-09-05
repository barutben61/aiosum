from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import memories, search, conversations
from app.core.config import settings

app = FastAPI(
    title="EyayOS Memory Service",
    description="Memory management and vector search service for EyayOS",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routes
app.include_router(memories.router, prefix="/api/v1/memories", tags=["memories"])
app.include_router(search.router, prefix="/api/v1/search", tags=["search"])
app.include_router(conversations.router, prefix="/api/v1/conversations", tags=["conversations"])

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "memory-service"}

@app.get("/")
async def root():
    return {"message": "EyayOS Memory Service", "version": "0.1.0"}

# Startup event'i kaldırdık - sorun çıkarabilir
