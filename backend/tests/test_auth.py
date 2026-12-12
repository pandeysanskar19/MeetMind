
from sqlalchemy import select

from meetmind.core.security import verify_password
from meetmind.models.user import User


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
