from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from meetmind.db.dependencies import get_database_session
from meetmind.schemas.auth import UserRegisterRequest, UserResponse
from meetmind.services.user_service import (
    DuplicateEmailError,
    register_user,
)

from meetmind.core.config import settings
from meetmind.core.security import create_access_token
from meetmind.schemas.auth import TokenResponse, UserLoginRequest
from meetmind.services.user_service import (
    InvalidCredentialsError,
    authenticate_user,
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

@router.post("/login", response_model=TokenResponse)

def login(
    credentials: UserLoginRequest,
    db: Session = Depends(get_database_session),
) -> TokenResponse:
    try:
        user = authenticate_user(
            db=db,
            email=str(credentials.email),
            password=credentials.password,
        )
    except InvalidCredentialsError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        ) from exc

    access_token = create_access_token(user_id=user.id)

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )