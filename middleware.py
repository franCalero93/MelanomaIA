from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import RedirectResponse
from jose import JWTError, jwt
from dotenv import load_dotenv
import os

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "SUPER_SECRET_KEY_FOR_MELANOMA_IA")
ALGORITHM = "HS256"

PUBLIC_PATHS = [
    "/",
    "/index.html",
    "/login",
    "/register",
    "/auth/refresh",
    "/docs",
    "/openapi.json",
]

PUBLIC_EXTENSIONS = [".css", ".js", ".png", ".jpg", ".jpeg", ".ico", ".woff", ".woff2"]

def is_public_path(path: str) -> bool:
    if path in PUBLIC_PATHS:
        return True
    if any(path.endswith(ext) for ext in PUBLIC_EXTENSIONS):
        return True
    if path.startswith("/static/") or path.startswith("/uploads/") or path.startswith("/reports/"):
        return True
    if path.startswith("/login") or path.startswith("/register"):
        return True
    return False

def validate_token(request: Request) -> bool:
    access_token = request.cookies.get("access_token")
    
    if not access_token:
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            access_token = auth_header.replace("Bearer ", "")
    
    if not access_token:
        return False
    
    try:
        payload = jwt.decode(access_token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload.get("type") == "access"
    except JWTError:
        return False

class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        path = request.url.path
        
        if is_public_path(path):
            return await call_next(request)
        
        if path.endswith(".html"):
            if not validate_token(request):
                response = RedirectResponse(url="/index.html", status_code=302)
                response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
                response.headers["Pragma"] = "no-cache"
                response.headers["Expires"] = "0"
                return response
            
            response = await call_next(request)
            response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
            response.headers["Pragma"] = "no-cache"
            response.headers["Expires"] = "0"
            return response
        
        return await call_next(request)