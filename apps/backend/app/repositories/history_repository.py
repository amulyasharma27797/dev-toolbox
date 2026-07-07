import uuid

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.models.tool_history import ToolHistory


class HistoryRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self,
        *,
        user_id: uuid.UUID,
        tool: str,
        operation: str,
        input_preview: str | None = None,
        output_preview: str | None = None,
        metadata: dict | None = None,
    ) -> ToolHistory:
        entry = ToolHistory(
            user_id=user_id,
            tool=tool,
            operation=operation,
            input_preview=input_preview,
            output_preview=output_preview,
            metadata_=metadata,
        )
        self.db.add(entry)
        self.db.flush()
        self.db.refresh(entry)
        return entry

    def get_by_id(self, entry_id: uuid.UUID, user_id: uuid.UUID) -> ToolHistory | None:
        stmt = select(ToolHistory).where(
            ToolHistory.id == entry_id,
            ToolHistory.user_id == user_id,
        )
        return self.db.scalar(stmt)

    def list_for_user(
        self,
        user_id: uuid.UUID,
        *,
        tool: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[ToolHistory], int]:
        filters = [ToolHistory.user_id == user_id]
        if tool:
            filters.append(ToolHistory.tool == tool)

        count_stmt = select(func.count(ToolHistory.id)).where(*filters)
        total = self.db.scalar(count_stmt) or 0

        offset = (page - 1) * page_size
        stmt = (
            select(ToolHistory)
            .where(*filters)
            .order_by(ToolHistory.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        items = list(self.db.scalars(stmt).all())
        return items, total

    def delete(self, entry: ToolHistory) -> None:
        self.db.delete(entry)
        self.db.flush()

    def delete_all_for_user(self, user_id: uuid.UUID) -> int:
        stmt = delete(ToolHistory).where(ToolHistory.user_id == user_id)
        result = self.db.execute(stmt)
        self.db.flush()
        return result.rowcount or 0
