import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.tool_history import ToolHistory


@pytest.mark.integration
def test_json_tool_requires_auth(client: TestClient) -> None:
    response = client.post(
        "/api/v1/tools/json",
        json={"input": '{"a":1}', "operation": "format"},
    )
    assert response.status_code == 401


@pytest.mark.integration
def test_json_tool_happy_path(
    client: TestClient,
    auth_headers: dict[str, str],
    db_session: Session,
) -> None:
    response = client.post(
        "/api/v1/tools/json",
        headers=auth_headers,
        json={"input": '{"name":"dev"}', "operation": "format"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert '"name"' in body["data"]["output"]

    entries = list(db_session.scalars(select(ToolHistory)).all())
    assert len(entries) == 1
    assert entries[0].tool == "json_formatter"
    assert entries[0].operation == "format"


@pytest.mark.integration
def test_json_tool_invalid_input(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    response = client.post(
        "/api/v1/tools/json",
        headers=auth_headers,
        json={"input": "{bad", "operation": "validate"},
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_json"


@pytest.mark.integration
def test_jwt_decode_endpoint(client: TestClient, auth_headers: dict[str, str]) -> None:
    token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0b29sIn0.sig"
    response = client.post(
        "/api/v1/tools/jwt/decode",
        headers=auth_headers,
        json={"token": token},
    )
    assert response.status_code == 200
    assert response.json()["data"]["output"]["payload"]["sub"] == "tool"


@pytest.mark.integration
def test_uuid_endpoint(client: TestClient, auth_headers: dict[str, str]) -> None:
    response = client.post(
        "/api/v1/tools/uuid",
        headers=auth_headers,
        json={"count": 2},
    )
    assert response.status_code == 200
    uuids = response.json()["data"]["output"]["uuids"]
    assert len(uuids) == 2
