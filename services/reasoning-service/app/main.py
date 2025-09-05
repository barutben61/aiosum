from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import reasoning, planning, decision_making, knowledge_graph
from app.core.config import settings

app = FastAPI(
    title="EyayOS Reasoning Service",
    description="AI reasoning, planning and decision making service for EyayOS",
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
app.include_router(reasoning.router, prefix="/api/v1/reasoning", tags=["reasoning"])
app.include_router(planning.router, prefix="/api/v1/planning", tags=["planning"])
app.include_router(decision_making.router, prefix="/api/v1/decisions", tags=["decision-making"])
app.include_router(knowledge_graph.router, prefix="/api/v1/knowledge", tags=["knowledge-graph"])

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "reasoning-service"}

@app.get("/")
async def root():
    return {"message": "EyayOS Reasoning Service", "version": "0.1.0"}

@app.on_event("startup")
async def startup_event():
    # Initialize reasoning engines
    from app.services.reasoning_service import ReasoningService
    reasoning_service = ReasoningService()
    await reasoning_service.initialize()
