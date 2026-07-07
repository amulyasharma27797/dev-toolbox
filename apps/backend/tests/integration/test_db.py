import uuid
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy.orm import Session

from app.repositories.history_repository import HistoryRepository
from app.repositories.session_repository import SessionRepository
from app.repositories.user_repository import UserRepository


@pytest.mark.integration
def test_user_repository_crud(db_session: Session) -> None:
    repo = UserRepository(db_session)
    user = repo.create(
        email="phase2@example.com",
        password_hash="hashed",
        display_name="Phase Two",
    )
    db_session.commit()

    found = repo.get_by_email("phase2@example.com")
    assert found is not None
    assert found.id == user.id
    assert found.display_name == "Phase Two"


@pytest.mark.integration
def test_session_repository_create(db_session: Session) -> None:
    user_repo = UserRepository(db_session)
    user = user_repo.create(email="session@example.com", password_hash="hashed")
    session_repo = SessionRepository(db_session)
    session = session_repo.create(
        user_id=user.id,
        refresh_token_hash="abc123hash",
        expires_at=datetime.now(UTC) + timedelta(days=7),
    )
    db_session.commit()

    found = session_repo.get_by_refresh_token_hash("abc123hash")
    assert found is not None
    assert found.user_id == user.id
    assert session.id is not None


@pytest.mark.integration
def test_history_repository_pagination(db_session: Session) -> None:
    user_repo = UserRepository(db_session)
    user = user_repo.create(email="history@example.com", password_hash="hashed")
    history_repo = HistoryRepository(db_session)

    for i in range(3):
        history_repo.create(
            user_id=user.id,
            tool="json_formatter",
            operation="format",
            input_preview=f"input-{i}",
            output_preview=f"output-{i}",
        )
    db_session.commit()

    items, total = history_repo.list_for_user(user.id, page=1, page_size=2)
    assert total == 3
    assert len(items) == 2

    missing = history_repo.get_by_id(uuid.uuid4(), user.id)
    assert missing is None
