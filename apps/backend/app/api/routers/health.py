from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.core.responses import success_response

router = APIRouter()


@router.get("/health")
def api_health() -> JSONResponse:
    return success_response({"status": "ok"})
