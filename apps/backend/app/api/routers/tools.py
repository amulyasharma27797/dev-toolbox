from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.core.responses import ErrorEnvelope, error_response, success_response
from app.models.user import User
from app.repositories.history_repository import HistoryRepository
from app.schemas.tools import (
    Base64ToolRequest,
    JsonToolRequest,
    JwtDecodeRequest,
    RegexToolRequest,
    ToolSuccessEnvelope,
    UuidToolRequest,
)
from app.services.tool_service import (
    TOOL_BASE64,
    TOOL_JSON_FORMATTER,
    TOOL_JWT_DECODER,
    TOOL_REGEX_TESTER,
    TOOL_UUID_GENERATOR,
    ToolError,
    ToolResult,
    ToolService,
    truncate_preview,
)

router = APIRouter()

_TOOL_ERROR_RESPONSES = {
    400: {"model": ErrorEnvelope, "description": "Invalid tool input"},
    401: {"model": ErrorEnvelope, "description": "Authentication required"},
    422: {"model": ErrorEnvelope, "description": "Request validation failed"},
}


def _record_history(
    db: Session,
    *,
    user_id: UUID,
    tool: str,
    result: ToolResult,
    input_preview: str,
) -> None:
    HistoryRepository(db).create(
        user_id=user_id,
        tool=tool,
        operation=result.operation,
        input_preview=truncate_preview(input_preview),
        output_preview=truncate_preview(result.output_text()),
        metadata=result.metadata,
    )
    db.commit()


def _handle_tool(
    db: Session,
    user: User,
    *,
    tool: str,
    input_preview: str,
    runner: Any,
) -> JSONResponse:
    try:
        result: ToolResult = runner()
    except ToolError as exc:
        return error_response(code=exc.code, message=exc.message, status_code=400)

    _record_history(
        db,
        user_id=user.id,
        tool=tool,
        result=result,
        input_preview=input_preview,
    )
    return success_response({"output": result.output, "operation": result.operation})


@router.post(
    "/json",
    summary="JSON format, minify, or validate",
    response_model=ToolSuccessEnvelope,
    responses=_TOOL_ERROR_RESPONSES,
)
def json_tool(
    body: JsonToolRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> JSONResponse:
    return _handle_tool(
        db,
        user,
        tool=TOOL_JSON_FORMATTER,
        input_preview=body.input,
        runner=lambda: ToolService.json_tool(body.input, body.operation),
    )


@router.post(
    "/jwt/decode",
    summary="Decode JWT header and payload",
    response_model=ToolSuccessEnvelope,
    responses=_TOOL_ERROR_RESPONSES,
)
def jwt_decode(
    body: JwtDecodeRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> JSONResponse:
    return _handle_tool(
        db,
        user,
        tool=TOOL_JWT_DECODER,
        input_preview=body.token,
        runner=lambda: ToolService.jwt_decode(body.token),
    )


@router.post(
    "/base64",
    summary="Base64 encode or decode",
    response_model=ToolSuccessEnvelope,
    responses=_TOOL_ERROR_RESPONSES,
)
def base64_tool(
    body: Base64ToolRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> JSONResponse:
    return _handle_tool(
        db,
        user,
        tool=TOOL_BASE64,
        input_preview=body.input,
        runner=lambda: ToolService.base64_tool(body.input, body.operation),
    )


@router.post(
    "/regex",
    summary="Test a regular expression",
    response_model=ToolSuccessEnvelope,
    responses=_TOOL_ERROR_RESPONSES,
)
def regex_tool(
    body: RegexToolRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> JSONResponse:
    preview = f"{body.pattern}\n---\n{body.test_string}"
    return _handle_tool(
        db,
        user,
        tool=TOOL_REGEX_TESTER,
        input_preview=preview,
        runner=lambda: ToolService.regex_test(body.pattern, body.test_string, body.flags),
    )


@router.post(
    "/uuid",
    summary="Generate UUID v4 values",
    response_model=ToolSuccessEnvelope,
    responses=_TOOL_ERROR_RESPONSES,
)
def uuid_tool(
    body: UuidToolRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> JSONResponse:
    return _handle_tool(
        db,
        user,
        tool=TOOL_UUID_GENERATOR,
        input_preview=str(body.count),
        runner=lambda: ToolService.uuid_generate(body.count),
    )
