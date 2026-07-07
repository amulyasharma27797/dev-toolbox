from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from jose import JWTError, jwt

from app.core.config import settings
from app.core.security import (
    ACCESS_TOKEN_TYPE,
    ALGORITHM,
    create_access_token,
    decode_access_token,
    generate_refresh_token,
    hash_password,
    hash_refresh_token,
    validate_access_payload,
    verify_password,
)


def test_hash_and_verify_password() -> None:
    hashed = hash_password("my-secret-password")
    assert hashed != "my-secret-password"
    assert verify_password("my-secret-password", hashed)
    assert not verify_password("wrong-password", hashed)


def test_create_and_decode_access_token() -> None:
    user_id = uuid4()
    token = create_access_token(user_id)
    payload = decode_access_token(token)
    assert payload["sub"] == str(user_id)
    assert payload["type"] == ACCESS_TOKEN_TYPE
    assert validate_access_payload(payload) == user_id


def test_expired_access_token_raises() -> None:
    user_id = uuid4()
    expire = datetime.now(UTC) - timedelta(minutes=1)
    token = jwt.encode(
        {"sub": str(user_id), "exp": expire, "type": ACCESS_TOKEN_TYPE},
        settings.jwt_secret,
        algorithm=ALGORITHM,
    )
    with pytest.raises(JWTError):
        decode_access_token(token)


def test_invalid_token_type_raises() -> None:
    user_id = uuid4()
    expire = datetime.now(UTC) + timedelta(minutes=15)
    token = jwt.encode(
        {"sub": str(user_id), "exp": expire, "type": "refresh"},
        settings.jwt_secret,
        algorithm=ALGORITHM,
    )
    with pytest.raises(JWTError):
        validate_access_payload(decode_access_token(token))


def test_refresh_tokens_are_unique() -> None:
    tokens = {generate_refresh_token() for _ in range(20)}
    assert len(tokens) == 20


def test_refresh_token_hash_is_deterministic() -> None:
    token = generate_refresh_token()
    assert hash_refresh_token(token) == hash_refresh_token(token)
    assert hash_refresh_token(token) != hash_refresh_token(generate_refresh_token())
