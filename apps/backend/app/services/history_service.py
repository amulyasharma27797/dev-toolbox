from uuid import UUID

from sqlalchemy.orm import Session

from app.models.tool_history import ToolHistory
from app.repositories.history_repository import HistoryRepository


class HistoryError(Exception):
    def __init__(self, code: str, message: str, status_code: int) -> None:
        self.code = code
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class HistoryService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = HistoryRepository(db)

    def list_entries(
        self,
        user_id: UUID,
        *,
        tool: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[ToolHistory], int]:
        return self.repo.list_for_user(
            user_id,
            tool=tool,
            page=page,
            page_size=page_size,
        )

    def get_entry(self, user_id: UUID, entry_id: UUID) -> ToolHistory:
        entry = self.repo.get_by_id(entry_id, user_id)
        if entry is None:
            raise HistoryError("history_not_found", "History entry not found", 404)
        return entry

    def delete_entry(self, user_id: UUID, entry_id: UUID) -> None:
        entry = self.get_entry(user_id, entry_id)
        self.repo.delete(entry)
        self.db.commit()

    def clear_all(self, user_id: UUID) -> int:
        deleted = self.repo.delete_all_for_user(user_id)
        self.db.commit()
        return deleted
