
from sqlalchemy import select

from meetmind.core.security import verify_password
from meetmind.models.user import User

from meetmind.core.config import settings
from meetmind.core.security import decode_access_token


def test_register_user_success(client, db_session):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "test@example.com",
            "password": "StrongPassword123!",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["email"] == "test@example.com"
    assert data["is_active"] is True
    assert data["is_verified"] is False
    assert "hashed_password" not in data

    user = db_session.scalar(
        select(User).where(User.email == "test@example.com")
    )

    assert user is not None
    assert user.hashed_password != "StrongPassword123!"
    assert verify_password("StrongPassword123!", user.hashed_password)


def test_register_user_duplicate_email(client):
    payload = {
        "email": "duplicate@example.com",
        "password": "StrongPassword123!",
    }

    first_response = client.post(
        "/api/v1/auth/register", json=payload
    )
    second_response = client.post(
        "/api/v1/auth/register", json=payload
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    error_data = second_response.json()["error"]

    assert error_data["code"] == "HTTP_409"
    assert error_data["message"] == (
        "An account with this email already exists."
    )


def test_register_user_invalid_email(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "invalid-email",
            "password": "StrongPassword123!",
        },
    )

    assert response.status_code == 422


def test_register_user_short_password(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "short@example.com",
            "password": "123",
        },
    )

    assert response.status_code == 422


def test_login_success(client):
    registration = client.post(
        "/api/v1/auth/register",
        json={
            "email": "login@example.com",
            "password": "StrongPassword123!",
        },
    )
    assert registration.status_code == 201

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "login@example.com",
            "password": "StrongPassword123!",
        },
    )

    assert response.status_code == 200

    data = response.json()
    assert data["token_type"] == "bearer"
    assert data["expires_in"] == settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    assert data["access_token"]

    payload = decode_access_token(data["access_token"])
    assert payload["sub"] == str(registration.json()["id"])


def test_login_wrong_password(client):
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "wrongpass@example.com",
            "password": "StrongPassword123!",
        },
    )

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "wrongpass@example.com",
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401
    assert response.json()["error"]["message"] == "Invalid email or password."


def test_login_unknown_email(client):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "unknown@example.com",
            "password": "StrongPassword123!",
        },
    )

    assert response.status_code == 401
    assert response.json()["error"]["message"] == "Invalid email or password."


def test_login_inactive_user(client, db_session):
    registration = client.post(
        "/api/v1/auth/register",
        json={
            "email": "inactive@example.com",
            "password": "StrongPassword123!",
        },
    )
    assert registration.status_code == 201

    user = db_session.scalar(
        select(User).where(User.email == "inactive@example.com")
    )
    assert user is not None

    user.is_active = False
    db_session.flush()

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "inactive@example.com",
            "password": "StrongPassword123!",
        },
    )

    assert response.status_code == 401
    assert response.json()["error"]["message"] == "Invalid email or password."
