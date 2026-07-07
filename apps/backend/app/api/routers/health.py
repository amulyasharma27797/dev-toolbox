from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.core.responses import ErrorEnvelope, success_response
from app.schemas.health import HealthSuccessEnvelope

router = APIRouter()


@router.get(
    "/health",
    summary="API health check",
    response_model=HealthSuccessEnvelope,
    responses={500: {"model": ErrorEnvelope, "description": "Unexpected server error"}},
)
def api_health() -> JSONResponse:
    return success_response({"status": "ok"})
