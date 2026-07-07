from typing import Any, Generic, Literal, TypeVar

from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from starlette.exceptions import HTTPException as StarletteHTTPException

T = TypeVar("T")


class ErrorBody(BaseModel):
    code: str
    message: str
    details: list[Any] = Field(default_factory=list)


class ApiResponse(BaseModel):
    success: bool
    data: Any | None = None
    error: ErrorBody | None = None
    meta: dict[str, Any] | None = None


class SuccessEnvelope(BaseModel, Generic[T]):
    success: Literal[True] = True
    data: T
    error: None = None
    meta: dict[str, Any] | None = None


class ErrorEnvelope(BaseModel):
    success: Literal[False] = False
    data: None = None
    error: ErrorBody
    meta: None = None


def success_response(
    data: Any = None,
    *,
    meta: dict[str, Any] | None = None,
    status_code: int = status.HTTP_200_OK,
) -> JSONResponse:
    body = ApiResponse(success=True, data=data, error=None, meta=meta)
    return JSONResponse(status_code=status_code, content=body.model_dump())


def error_response(
    *,
    code: str,
    message: str,
    status_code: int,
    details: list[Any] | None = None,
) -> JSONResponse:
    body = ApiResponse(
        success=False,
        data=None,
        error=ErrorBody(code=code, message=message, details=details or []),
        meta=None,
    )
    return JSONResponse(status_code=status_code, content=body.model_dump())


async def http_exception_handler(_request: Request, exc: StarletteHTTPException) -> JSONResponse:
    return error_response(
        code="http_error",
        message=str(exc.detail),
        status_code=exc.status_code,
    )


async def validation_exception_handler(
    _request: Request, exc: RequestValidationError
) -> JSONResponse:
    return error_response(
        code="validation_error",
        message="Request validation failed",
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        details=exc.errors(),
    )


async def unhandled_exception_handler(_request: Request, _exc: Exception) -> JSONResponse:
    return error_response(
        code="internal_error",
        message="An unexpected error occurred",
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
