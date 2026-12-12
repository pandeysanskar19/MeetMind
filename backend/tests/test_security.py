
from datetime import datetime, timedelta, timezone

import jwt
import pytest
from pydantic import SecretStr

from meetmind.core.config import settings
from meetmind.core.security import (
    InvalidAccessTokenError,
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)

TEST_JWT_SECRET = "test-secret-key-for-unit-tests-32-bytes-minimum"

@pytest.fixture
def jwt_settings(monkeypatch):
    monkeypatch.setattr(
        settings,
        "JWT_SECRET_KEY",
        SecretStr(TEST_JWT_SECRET),
    )
    monkeypatch.setattr(settings, "JWT_ALGORITHM", "HS256")
    monkeypatch.setattr(
        settings,
        "ACCESS_TOKEN_EXPIRE_MINUTES",
        15,
    )


def test_create_and_decode_access_token(jwt_settings):
    token = create_access_token(user_id=123)

    payload = decode_access_token(token)

    assert payload["sub"] == "123"
    assert "iat" in payload
    assert "exp" in payload


def test_decode_expired_token(jwt_settings):
    now = datetime.now(timezone.utc)

    expired_token = jwt.encode(
        {
            "sub": "123",
            "iat": now - timedelta(minutes=20),
            "exp": now - timedelta(minutes=5),
        },
        TEST_JWT_SECRET,
        algorithm="HS256",
    )

    with pytest.raises(InvalidAccessTokenError):
        decode_access_token(expired_token)


def test_decode_token_with_invalid_signature(jwt_settings):
    token = jwt.encode(
        {
            "sub": "123",
            "iat": datetime.now(timezone.utc),
            "exp": datetime.now(timezone.utc) + timedelta(minutes=15),
        },
        "different-secret-key-for-testing-32-bytes-minimum",
        algorithm="HS256",
    )

    with pytest.raises(InvalidAccessTokenError):
        decode_access_token(token)


def test_decode_malformed_token(jwt_settings):
    with pytest.raises(InvalidAccessTokenError):
        decode_access_token("this-is-not-a-valid-jwt")


def test_password_hashing_still_works():
    password = "MeetMindTest123!"
    hashed_password = hash_password(password)

    assert hashed_password != password
    assert verify_password(password, hashed_password)
    assert not verify_password("WrongPassword123!", hashed_password)
