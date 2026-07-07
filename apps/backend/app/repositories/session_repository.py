import uuid
from datetime import datetime

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models.session import UserSession


class SessionRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self,
        *,
        user_id: uuid.UUID,
        refresh_token_hash: str,
        expires_at: datetime,
        user_agent: str | None = None,
        ip_address: str | None = None,
    ) -> UserSession:
        session = UserSession(
            user_id=user_id,
            refresh_token_hash=refresh_token_hash,
            expires_at=expires_at,
            user_agent=user_agent,
            ip_address=ip_address,
        )
        self.db.add(session)
        self.db.flush()
        self.db.refresh(session)
        return session

    def get_by_refresh_token_hash(self, token_hash: str) -> UserSession | None:
        stmt = select(UserSession).where(UserSession.refresh_token_hash == token_hash)
        return self.db.scalar(stmt)

    def delete(self, session: UserSession) -> None:
        self.db.delete(session)
        self.db.flush()

    def delete_all_for_user(self, user_id: uuid.UUID) -> int:
        stmt = delete(UserSession).where(UserSession.user_id == user_id)
        result = self.db.execute(stmt)
        self.db.flush()
        return result.rowcount or 0
