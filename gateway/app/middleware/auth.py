from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
import httpx
from app.core.config import settings

class AuthMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        self.public_paths = [
            "/",
            "/health",
            "/docs",
            "/openapi.json",
            "/services/status",
            "/api/v1/auth/login",
            "/api/v1/auth/register"
        ]

    async def dispatch(self, request: Request, call_next):
        # Public endpoint'ler için auth kontrolü yapma
        if request.url.path in self.public_paths:
            return await call_next(request)
        
        # Auth header kontrolü
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": "Missing or invalid authorization header"}
            )
        
        # Token'ı auth service'e doğrulat
        token = auth_header.split(" ")[1]
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{settings.AUTH_SERVICE_URL}/api/v1/auth/me",
                    headers={"Authorization": f"Bearer {token}"},
                    timeout=5.0
                )
                
                if response.status_code != 200:
                    return JSONResponse(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        content={"detail": "Invalid token"}
                    )
                
                # Kullanıcı bilgilerini request'e ekle
                user_data = response.json()
                request.state.user = user_data
                
        except Exception as e:
            return JSONResponse(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                content={"detail": "Auth service unavailable"}
            )
        
        return await call_next(request)
