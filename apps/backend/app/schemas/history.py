from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class HistoryEntryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    tool: str
    operation: str
    input_preview: str | None
    output_preview: str | None
    metadata: dict[str, Any] | None = Field(default=None)
    created_at: datetime

    @classmethod
    def from_model(cls, entry: Any) -> "HistoryEntryOut":
        return cls(
            id=entry.id,
            tool=entry.tool,
            operation=entry.operation,
            input_preview=entry.input_preview,
            output_preview=entry.output_preview,
            metadata=entry.metadata_,
            created_at=entry.created_at,
        )


class HistoryListSuccessEnvelope(BaseModel):
    success: Literal[True] = True
    data: list[HistoryEntryOut]
    error: None = None
    meta: dict[str, Any]


class HistoryEntrySuccessEnvelope(BaseModel):
    success: Literal[True] = True
    data: HistoryEntryOut
    error: None = None
    meta: None = None


class HistoryDeleteSuccessEnvelope(BaseModel):
    success: Literal[True] = True
    data: dict[str, Any]
    error: None = None
    meta: None = None
