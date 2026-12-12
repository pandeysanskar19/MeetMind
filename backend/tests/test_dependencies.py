
from datetime import datetime, timedelta, timezone
from typing import Annotated

import jwt
import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy.orm import Session

from meetmind.core.config import settings
from meetmind.core.security import create_access_token
from meetmind.db.dependencies import get_database_session
from meetmind.models.user import User
from meetmind.api.dependencies import get_current_user


TEST_JWT_SECRET = "test-secret-key-for-unit-tests-32-bytes-minimum"


@pytest.fixture
def jwt_settings(monkeypatch):
    monkeypatch.setattr(
        settings,
        "JWT_SECRET_KEY",
        SecretStr(TEST_JWT_SECRET),
    )
    monkeypatch.setattr(settings, "JWT_ALGORITHM", "HS256")
    monkeypatch.setattr(settings, "ACCESS_TOKEN_EXPIRE_MINUTES", 15)


@pytest.fixture
def protected_client(db_session):
    test_app = FastAPI()

    @test_app.get("/protected")
    def protected_route(
        current_user: Annotated[User, Depends(get_current_user)],
    ):
        return {
            "id": current_user.id,
            "email": current_user.email,
        }

    def override_database_session():
        yield db_session

    test_app.dependency_overrides[get_database_session] = (
        override_database_session
    )

    with TestClient(test_app) as test_client:
        yield test_client


def create_test_user(db_session: Session, is_active: bool = True) -> User:
    user = User(
        email="dependency@example.com",
        hashed_password="unused-test-hash",
        is_active=is_active,
        is_verified=False,
    )

    db_session.add(user)
    db_session.flush()

    return user


def test_get_current_user_valid_token(
    protected_client,
    db_session,
    jwt_settings,
):
    user = create_test_user(db_session)
    token = create_access_token(user_id=user.id)

    response = protected_client.get(
        "/protected",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["id"] == user.id
    assert response.json()["email"] == user.email


def test_get_current_user_missing_token(protected_client):
    response = protected_client.get("/protected")

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_get_current_user_invalid_token(protected_client, jwt_settings):
    response = protected_client.get(
        "/protected",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401


def test_get_current_user_expired_token(
    protected_client,
    db_session,
    jwt_settings,
):
    user = create_test_user(db_session)

    now = datetime.now(timezone.utc)

    expired_token = jwt.encode(
        {
            "sub": str(user.id),
            "iat": now - timedelta(minutes=20),
            "exp": now - timedelta(minutes=5),
        },
        TEST_JWT_SECRET,
        algorithm="HS256",
    )

    response = protected_client.get(
        "/protected",
        headers={"Authorization": f"Bearer {expired_token}"},
    )

    assert response.status_code == 401


def test_get_current_user_nonexistent_user(
    protected_client,
    jwt_settings,
):
    token = create_access_token(user_id=999999)

    response = protected_client.get(
        "/protected",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_get_current_user_inactive_user(
    protected_client,
    db_session,
    jwt_settings,
):
    user = create_test_user(db_session, is_active=False)
    token = create_access_token(user_id=user.id)

    response = protected_client.get(
        "/protected",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401
