
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from meetmind.core.security import (
    InvalidAccessTokenError,
    decode_access_token,
)
from meetmind.db.dependencies import get_database_session
from meetmind.models.user import User
from meetmind.repositories.user_repository import get_user_by_id


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/login"
)


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_database_session)],
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_access_token(token)
        user_id = int(payload["sub"])
    except (InvalidAccessTokenError, KeyError, TypeError, ValueError):
        raise credentials_exception

    user = get_user_by_id(db=db, user_id=user_id)

    if user is None or not user.is_active:
        raise credentials_exception

    return user
