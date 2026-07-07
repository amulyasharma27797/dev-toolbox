from uuid import UUID

from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.core.responses import ErrorEnvelope, error_response, success_response
from app.models.user import User
from app.schemas.history import (
    HistoryDeleteSuccessEnvelope,
    HistoryEntryOut,
    HistoryEntrySuccessEnvelope,
    HistoryListSuccessEnvelope,
)
from app.services.history_service import HistoryError, HistoryService

router = APIRouter()

_HISTORY_ERROR_RESPONSES = {
    401: {"model": ErrorEnvelope, "description": "Authentication required"},
    404: {"model": ErrorEnvelope, "description": "History entry not found"},
}

VALID_TOOLS = {
    "json_formatter",
    "jwt_decoder",
    "base64",
    "regex_tester",
    "uuid_generator",
}


@router.get(
    "",
    summary="List tool execution history",
    response_model=HistoryListSuccessEnvelope,
    responses=_HISTORY_ERROR_RESPONSES,
)
def list_history(
    tool: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> JSONResponse:
    if tool is not None and tool not in VALID_TOOLS:
        return error_response(
            code="invalid_tool_filter",
            message="Invalid tool filter",
            status_code=422,
        )

    service = HistoryService(db)
    items, total = service.list_entries(user.id, tool=tool, page=page, page_size=page_size)
    data = [HistoryEntryOut.from_model(item).model_dump(mode="json") for item in items]
    return success_response(
        data,
        meta={"page": page, "page_size": page_size, "total": total},
    )


@router.get(
    "/{entry_id}",
    summary="Get a history entry",
    response_model=HistoryEntrySuccessEnvelope,
    responses=_HISTORY_ERROR_RESPONSES,
)
def get_history_entry(
    entry_id: UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> JSONResponse:
    service = HistoryService(db)
    try:
        entry = service.get_entry(user.id, entry_id)
    except HistoryError as exc:
        return error_response(code=exc.code, message=exc.message, status_code=exc.status_code)

    return success_response(HistoryEntryOut.from_model(entry).model_dump(mode="json"))


@router.delete(
    "/{entry_id}",
    summary="Delete a history entry",
    response_model=HistoryDeleteSuccessEnvelope,
    responses=_HISTORY_ERROR_RESPONSES,
)
def delete_history_entry(
    entry_id: UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> JSONResponse:
    service = HistoryService(db)
    try:
        service.delete_entry(user.id, entry_id)
    except HistoryError as exc:
        return error_response(code=exc.code, message=exc.message, status_code=exc.status_code)

    return success_response({"deleted": True, "id": str(entry_id)})


@router.delete(
    "",
    summary="Clear all history for the current user",
    response_model=HistoryDeleteSuccessEnvelope,
    responses=_HISTORY_ERROR_RESPONSES,
)
def clear_history(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> JSONResponse:
    service = HistoryService(db)
    deleted = service.clear_all(user.id)
    return success_response({"deleted": deleted})
