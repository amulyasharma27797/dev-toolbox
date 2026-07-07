from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.router import api_router
from app.core.config import settings
from app.core.responses import (
    http_exception_handler,
    success_response,
    unhandled_exception_handler,
    validation_exception_handler,
)
from app.schemas.health import HealthSuccessEnvelope

OPENAPI_TAGS = [
    {
        "name": "Health",
        "description": "Liveness checks for the API and versioned routes.",
    },
    {
        "name": "Auth",
        "description": (
            "User registration, login, logout, and profile. "
            "Access tokens are sent as `Authorization: Bearer <token>`. "
            "Refresh tokens are stored in an httpOnly cookie named `refresh_token`."
        ),
    },
    {
        "name": "Tools",
        "description": "Developer utility endpoints (Phase 5). Requires Bearer authentication.",
    },
    {
        "name": "History",
        "description": "Tool execution history (Phase 6). Requires Bearer authentication.",
    },
]


def create_app() -> FastAPI:
    application = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description=(
            "Dev Toolbox API — developer utilities with JWT authentication and "
            "DB-backed refresh sessions. All JSON endpoints return a consistent envelope: "
            "`{ success, data, error, meta }`."
        ),
        openapi_tags=OPENAPI_TAGS,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    application.add_exception_handler(StarletteHTTPException, http_exception_handler)
    application.add_exception_handler(RequestValidationError, validation_exception_handler)
    application.add_exception_handler(Exception, unhandled_exception_handler)

    @application.get(
        "/health",
        tags=["Health"],
        summary="Root health check",
        response_model=HealthSuccessEnvelope,
    )
    def health() -> JSONResponse:
        return success_response({"status": "ok"})

    application.include_router(api_router, prefix="/api/v1")

    def custom_openapi() -> dict:
        if application.openapi_schema:
            return application.openapi_schema

        schema = get_openapi(
            title=application.title,
            version=application.version,
            description=application.description,
            routes=application.routes,
            tags=OPENAPI_TAGS,
        )
        schema.setdefault("components", {}).setdefault("securitySchemes", {})["BearerAuth"] = {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "JWT access token obtained from `/auth/register` or `/auth/login`.",
        }
        application.openapi_schema = schema
        return application.openapi_schema

    application.openapi = custom_openapi
    return application


app = create_app()
