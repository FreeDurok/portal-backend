from fastapi import APIRouter
from app.api.v1.endpoints import auth, applications, users, public, logs

api_router = APIRouter()

# Public endpoints (no authentication required)
api_router.include_router(public.router, prefix="/public", tags=["public"])

# Authentication endpoints
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])

# Protected admin endpoints (require authentication + admin role)
api_router.include_router(applications.router, prefix="/applications", tags=["applications"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(logs.router, prefix="/logs", tags=["logs"])
