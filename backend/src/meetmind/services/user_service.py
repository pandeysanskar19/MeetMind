
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from meetmind.core.security import hash_password
from meetmind.models.user import User
from meetmind.repositories.user_repository import (
    create_user,
    get_user_by_email,
)

class DuplicateEmailError(Exception):
    """Raised when a registration email already exists."""


def register_user(
    db: Session,
    email: str,
    password: str,
) -> User:
    normalized_email = email.strip().lower()

    existing_user = get_user_by_email(
        db=db,
        email=normalized_email,
    )

    if existing_user is not None:
        raise DuplicateEmailError(
            "An account with this email already exists."
        )

    hashed_password = hash_password(password)

    try:
         return create_user(
            db=db,
            email=normalized_email,
            hashed_password=hashed_password,
        )
    except IntegrityError as exc:
        raise DuplicateEmailError(
            "An account with this email already exists"
        ) from exc
