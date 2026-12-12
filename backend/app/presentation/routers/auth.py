from fastapi import APIRouter, Depends, status

from app.presentation.dependencies import get_auth_service
from app.presentation.schemas import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from app.services.auth_service import AuthService

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(
    payload: RegisterRequest,
    auth_service: AuthService = Depends(get_auth_service),
):
    user = await auth_service.register(
        name=payload.name,
        email=payload.email,
        password=payload.password,
        role=payload.role,
    )
    return UserResponse(
        id=user.id or "",
        name=user.name,
        email=user.email,
        role=user.role,
    )


@router.post("/login", response_model=TokenResponse)
async def login(
    payload: LoginRequest,
    auth_service: AuthService = Depends(get_auth_service),
):
    token, user = await auth_service.login(
        email=payload.email,
        password=payload.password,
    )
    return TokenResponse(
        access_token=token,
        user=UserResponse(
            id=user.id or "",
            name=user.name,
            email=user.email,
            role=user.role,
        ),
    )
