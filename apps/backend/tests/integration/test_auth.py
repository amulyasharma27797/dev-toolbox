import pytest
from fastapi.testclient import TestClient

from app.core.security import REFRESH_COOKIE_NAME


@pytest.mark.integration
def test_register_login_me_flow(client: TestClient, test_user_credentials: dict[str, str]) -> None:
    register = client.post("/api/v1/auth/register", json=test_user_credentials)
    assert register.status_code == 201
    register_body = register.json()
    assert register_body["success"] is True
    assert register_body["data"]["token_type"] == "bearer"
    assert register_body["data"]["user"]["email"] == test_user_credentials["email"]
    assert REFRESH_COOKIE_NAME in register.cookies

    login = client.post(
        "/api/v1/auth/login",
        json={
            "email": test_user_credentials["email"],
            "password": test_user_credentials["password"],
        },
    )
    assert login.status_code == 200
    access_token = login.json()["data"]["access_token"]

    me = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert me.status_code == 200
    assert me.json()["data"]["email"] == test_user_credentials["email"]


@pytest.mark.integration
def test_register_duplicate_email(
    client: TestClient, test_user_credentials: dict[str, str]
) -> None:
    first = client.post("/api/v1/auth/register", json=test_user_credentials)
    assert first.status_code == 201

    second = client.post("/api/v1/auth/register", json=test_user_credentials)
    assert second.status_code == 409
    assert second.json()["success"] is False
    assert second.json()["error"]["code"] == "email_taken"


@pytest.mark.integration
def test_login_wrong_password(client: TestClient, registered_user: dict[str, str]) -> None:
    response = client.post(
        "/api/v1/auth/login",
        json={"email": registered_user["email"], "password": "wrong-password"},
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_credentials"


@pytest.mark.integration
def test_me_requires_auth(client: TestClient) -> None:
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401


@pytest.mark.integration
def test_refresh_rotates_token(client: TestClient, registered_user: dict[str, str]) -> None:
    old_cookie = registered_user["refresh_cookie"]
    response = client.post(
        "/api/v1/auth/refresh",
        cookies={REFRESH_COOKIE_NAME: old_cookie},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["data"]["access_token"]
    new_cookie = response.cookies.get(REFRESH_COOKIE_NAME)
    assert new_cookie
    assert new_cookie != old_cookie

    stale = client.post(
        "/api/v1/auth/refresh",
        cookies={REFRESH_COOKIE_NAME: old_cookie},
    )
    assert stale.status_code == 401


@pytest.mark.integration
def test_logout_revokes_session(
    client: TestClient,
    registered_user: dict[str, str],
    auth_headers: dict[str, str],
) -> None:
    refresh_cookie = registered_user["refresh_cookie"]
    logout = client.post(
        "/api/v1/auth/logout",
        headers=auth_headers,
        cookies={REFRESH_COOKIE_NAME: refresh_cookie},
    )
    assert logout.status_code == 200

    refresh = client.post(
        "/api/v1/auth/refresh",
        cookies={REFRESH_COOKIE_NAME: refresh_cookie},
    )
    assert refresh.status_code == 401
