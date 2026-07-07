import pytest
from fastapi.testclient import TestClient

from app.services.tool_service import TOOL_JSON_FORMATTER


def _create_history(client: TestClient, auth_headers: dict[str, str], payload: str) -> None:
    response = client.post(
        "/api/v1/tools/json",
        headers=auth_headers,
        json={"input": payload, "operation": "format"},
    )
    assert response.status_code == 200


@pytest.mark.integration
def test_history_requires_auth(client: TestClient) -> None:
    response = client.get("/api/v1/history")
    assert response.status_code == 401


@pytest.mark.integration
def test_history_pagination(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    for index in range(3):
        _create_history(client, auth_headers, f'{{"n":{index}}}')

    response = client.get("/api/v1/history?page=1&page_size=2", headers=auth_headers)
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert len(body["data"]) == 2
    assert body["meta"]["total"] == 3


@pytest.mark.integration
def test_history_filter_by_tool(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    _create_history(client, auth_headers, '{"a":1}')
    client.post(
        "/api/v1/tools/uuid",
        headers=auth_headers,
        json={"count": 1},
    )

    response = client.get(
        f"/api/v1/history?tool={TOOL_JSON_FORMATTER}",
        headers=auth_headers,
    )
    assert response.status_code == 200
    body = response.json()
    assert all(item["tool"] == TOOL_JSON_FORMATTER for item in body["data"])


@pytest.mark.integration
def test_history_get_by_id_and_delete(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    _create_history(client, auth_headers, '{"delete":true}')
    listed = client.get("/api/v1/history", headers=auth_headers).json()
    entry_id = listed["data"][0]["id"]

    detail = client.get(f"/api/v1/history/{entry_id}", headers=auth_headers)
    assert detail.status_code == 200
    assert detail.json()["data"]["id"] == entry_id

    deleted = client.delete(f"/api/v1/history/{entry_id}", headers=auth_headers)
    assert deleted.status_code == 200

    missing = client.get(f"/api/v1/history/{entry_id}", headers=auth_headers)
    assert missing.status_code == 404


@pytest.mark.integration
def test_history_delete_all(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    _create_history(client, auth_headers, '{"one":1}')
    _create_history(client, auth_headers, '{"two":2}')

    cleared = client.delete("/api/v1/history", headers=auth_headers)
    assert cleared.status_code == 200
    assert cleared.json()["data"]["deleted"] == 2

    listed = client.get("/api/v1/history", headers=auth_headers).json()
    assert listed["meta"]["total"] == 0


@pytest.mark.integration
def test_history_get_other_users_entry_not_found(
    client: TestClient,
    auth_headers: dict[str, str],
    test_user_credentials: dict[str, str],
) -> None:
    _create_history(client, auth_headers, '{"owned":true}')
    entry_id = client.get("/api/v1/history", headers=auth_headers).json()["data"][0]["id"]

    other = client.post(
        "/api/v1/auth/register",
        json={
            "email": "other-history@example.com",
            "password": test_user_credentials["password"],
        },
    )
    assert other.status_code == 201
    other_token = other.json()["data"]["access_token"]

    response = client.get(
        f"/api/v1/history/{entry_id}",
        headers={"Authorization": f"Bearer {other_token}"},
    )
    assert response.status_code == 404
