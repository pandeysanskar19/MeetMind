from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from meetmind.db.dependencies import get_database_session
from meetmind.schemas.auth import UserRegisterRequest, UserResponse
from meetmind.services.user_service import (
    DuplicateEmailError,
    register_user,
)


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    user_data: UserRegisterRequest,
    db: Session = Depends(get_database_session),
) -> UserResponse:
    try:
        user = register_user(
            db=db,
            email=str(user_data.email),
            password=user_data.password,
        )

        return UserResponse.model_validate(user)

    except DuplicateEmailError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc