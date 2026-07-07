from fastapi import APIRouter

from app.api.routers.health import router as health_router

api_router = APIRouter()
api_router.include_router(health_router, tags=["Health"])

auth_router = APIRouter(prefix="/auth", tags=["Auth"])
tools_router = APIRouter(prefix="/tools", tags=["Tools"])
history_router = APIRouter(prefix="/history", tags=["History"])

api_router.include_router(auth_router)
api_router.include_router(tools_router)
api_router.include_router(history_router)
