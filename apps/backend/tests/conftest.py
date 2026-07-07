"""Pytest configuration and shared fixtures."""

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings
from app.core.security import REFRESH_COOKIE_NAME
from app.main import app
from app.models import Base

TEST_DATABASE_URL = settings.test_database_url

test_engine = create_engine(TEST_DATABASE_URL, pool_pre_ping=True)
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def _ensure_test_database() -> None:
    """Create devtoolbox_test if missing (requires CREATEDB privilege)."""
    default_url = settings.database_url.rsplit("/", 1)[0] + "/postgres"
    admin_engine = create_engine(default_url, isolation_level="AUTOCOMMIT")
    db_name = TEST_DATABASE_URL.rsplit("/", 1)[-1]
    with admin_engine.connect() as conn:
        exists = conn.execute(
            text("SELECT 1 FROM pg_database WHERE datname = :name"),
            {"name": db_name},
        ).scalar()
        if not exists:
            conn.execute(text(f'CREATE DATABASE "{db_name}"'))
    admin_engine.dispose()


@pytest.fixture(scope="session", autouse=True)
def setup_test_database() -> Generator[None, None, None]:
    _ensure_test_database()
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


@pytest.fixture
def db_session() -> Generator[Session, None, None]:
    connection = test_engine.connect()
    transaction = connection.begin()
    session = TestSessionLocal(bind=connection, join_transaction_mode="create_savepoint")
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db_session: Session) -> Generator[TestClient, None, None]:
    def override_get_db() -> Generator[Session, None, None]:
        try:
            yield db_session
        finally:
            pass

    from app.api import deps

    app.dependency_overrides[deps.get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def test_user_credentials() -> dict[str, str]:
    return {
        "email": "auth-user@example.com",
        "password": "securepass123",
        "display_name": "Auth User",
    }


@pytest.fixture
def registered_user(client: TestClient, test_user_credentials: dict[str, str]) -> dict[str, str]:
    response = client.post("/api/v1/auth/register", json=test_user_credentials)
    assert response.status_code == 201
    body = response.json()
    return {
        "email": test_user_credentials["email"],
        "password": test_user_credentials["password"],
        "access_token": body["data"]["access_token"],
        "refresh_cookie": response.cookies.get(REFRESH_COOKIE_NAME, ""),
    }


@pytest.fixture
def auth_headers(registered_user: dict[str, str]) -> dict[str, str]:
    return {"Authorization": f"Bearer {registered_user['access_token']}"}
