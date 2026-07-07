from fastapi import APIRouter

from app.api.routers.auth import router as auth_router
from app.api.routers.health import router as health_router
from app.api.routers.tools import router as tools_router

api_router = APIRouter()
api_router.include_router(health_router, tags=["Health"])
api_router.include_router(auth_router, prefix="/auth", tags=["Auth"])
api_router.include_router(tools_router, prefix="/tools", tags=["Tools"])

history_router = APIRouter(prefix="/history", tags=["History"])
api_router.include_router(history_router)
