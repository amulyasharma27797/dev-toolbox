from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    generate_refresh_token,
    hash_password,
    hash_refresh_token,
    normalize_ip_address,
    refresh_token_expires_at,
    verify_password,
)
from app.models.user import User
from app.repositories.session_repository import SessionRepository
from app.repositories.user_repository import UserRepository


class AuthError(Exception):
    def __init__(self, code: str, message: str, status_code: int) -> None:
        self.code = code
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class AuthService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.users = UserRepository(db)
        self.sessions = SessionRepository(db)

    def register(
        self,
        *,
        email: str,
        password: str,
        display_name: str | None,
        user_agent: str | None,
        ip_address: str | None,
    ) -> tuple[str, str, User]:
        if self.users.get_by_email(email):
            raise AuthError("email_taken", "Email is already registered", 409)

        user = self.users.create(
            email=email,
            password_hash=hash_password(password),
            display_name=display_name,
        )
        access_token, refresh_token = self._create_session(
            user_id=user.id,
            user_agent=user_agent,
            ip_address=ip_address,
        )
        self.db.commit()
        return access_token, refresh_token, user

    def login(
        self,
        *,
        email: str,
        password: str,
        user_agent: str | None,
        ip_address: str | None,
    ) -> tuple[str, str, User]:
        user = self.users.get_by_email(email)
        if user is None or not verify_password(password, user.password_hash):
            raise AuthError("invalid_credentials", "Invalid email or password", 401)
        if not user.is_active:
            raise AuthError("inactive_user", "User account is inactive", 403)

        access_token, refresh_token = self._create_session(
            user_id=user.id,
            user_agent=user_agent,
            ip_address=ip_address,
        )
        self.db.commit()
        return access_token, refresh_token, user

    def logout(self, refresh_token: str | None) -> None:
        if not refresh_token:
            return

        token_hash = hash_refresh_token(refresh_token)
        session = self.sessions.get_by_refresh_token_hash(token_hash)
        if session is not None:
            self.sessions.delete(session)
            self.db.commit()

    def refresh(self, refresh_token: str) -> tuple[str, str]:
        token_hash = hash_refresh_token(refresh_token)
        session = self.sessions.get_by_refresh_token_hash(token_hash)
        if session is None:
            raise AuthError("invalid_refresh_token", "Invalid refresh token", 401)

        expires_at = session.expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=UTC)
        if expires_at <= datetime.now(UTC):
            self.sessions.delete(session)
            self.db.commit()
            raise AuthError("refresh_token_expired", "Refresh token has expired", 401)

        user = self.users.get_by_id(session.user_id)
        if user is None or not user.is_active:
            self.sessions.delete(session)
            self.db.commit()
            raise AuthError("invalid_refresh_token", "Invalid refresh token", 401)

        self.sessions.delete(session)
        access_token, new_refresh_token = self._create_session(
            user_id=user.id,
            user_agent=session.user_agent,
            ip_address=str(session.ip_address) if session.ip_address else None,
        )
        self.db.commit()
        return access_token, new_refresh_token

    def get_user_profile(self, user_id: UUID) -> User:
        user = self.users.get_by_id(user_id)
        if user is None or not user.is_active:
            raise AuthError("user_not_found", "User not found", 404)
        return user

    def _create_session(
        self,
        *,
        user_id: UUID,
        user_agent: str | None,
        ip_address: str | None,
    ) -> tuple[str, str]:
        refresh_token = generate_refresh_token()
        self.sessions.create(
            user_id=user_id,
            refresh_token_hash=hash_refresh_token(refresh_token),
            expires_at=refresh_token_expires_at(),
            user_agent=user_agent,
            ip_address=normalize_ip_address(ip_address),
        )
        access_token = create_access_token(user_id)
        return access_token, refresh_token
