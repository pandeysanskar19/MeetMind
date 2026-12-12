from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash
from pydantic import SecretStr

from meetmind.core.config import settings


password_hash = PasswordHash.recommended()


class InvalidAccessTokenError(Exception):
    """Raised when an access token is invalid or expired."""


def hash_password(password: str) -> str:
    """Generate a secure password hash."""
    return password_hash.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """Verify a password against its stored hash."""
    return password_hash.verify(password, hashed_password)

def _get_jwt_secret() -> str:
    """Return the configured JWT secret or fail securely."""
    secret: SecretStr | None = settings.JWT_SECRET_KEY

    if secret is None or not secret.get_secret_value().strip():
        raise RuntimeError("JWT_SECRET_KEY is not configured.")

    return secret.get_secret_value()


def create_access_token(user_id: int) -> str:
    """Create a signed JWT access token for a user."""
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": expires_at,
    }

    return jwt.encode(
        payload,
        _get_jwt_secret(),
        algorithm=settings.JWT_ALGORITHM,
    )

def decode_access_token(token: str) -> dict:
    """Verify a JWT and return its claims."""
    try:
        payload = jwt.decode(
            token,
            _get_jwt_secret(),
            algorithms=[settings.JWT_ALGORITHM],
            options={"require": ["sub", "iat", "exp"]},
        )
        return payload

    except jwt.InvalidTokenError as exc:
        raise InvalidAccessTokenError(
            "The access token is invalid or expired."
        ) from exc