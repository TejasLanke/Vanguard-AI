"""Authentication API."""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_current_user
from app.auth.models import (
    AuthResponse,
    LoginRequest,
    LogoutResponse,
    PasswordChangeRequest,
    RegisterRequest,
    UserResponse,
)
from app.database.models import User
from app.database.session import get_db
from app.schemas.common import ApiResponse
from app.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/register", response_model=ApiResponse[AuthResponse])
async def register(
    payload: RegisterRequest, request: Request, db: AsyncSession = Depends(get_db)
) -> ApiResponse[AuthResponse]:
    return ApiResponse.ok(
        data=await AuthService(db).register(payload), request_id=request.state.request_id
    )


@router.post("/login", response_model=ApiResponse[AuthResponse])
async def login(
    payload: LoginRequest, request: Request, db: AsyncSession = Depends(get_db)
) -> ApiResponse[AuthResponse]:
    return ApiResponse.ok(
        data=await AuthService(db).login(payload), request_id=request.state.request_id
    )


@router.post("/logout", response_model=ApiResponse[LogoutResponse])
async def logout(
    request: Request, _: User = Depends(get_current_user)
) -> ApiResponse[LogoutResponse]:
    return ApiResponse.ok(
        data=LogoutResponse(status="logged_out"), request_id=request.state.request_id
    )


@router.get("/me", response_model=ApiResponse[UserResponse])
async def me(request: Request, user: User = Depends(get_current_user)) -> ApiResponse[UserResponse]:
    return ApiResponse.ok(
        data=UserResponse(id=str(user.id), email=user.email, role=user.role),
        request_id=request.state.request_id,
    )


@router.put("/password", response_model=ApiResponse[LogoutResponse])
async def change_password(
    payload: PasswordChangeRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ApiResponse[LogoutResponse]:
    await AuthService(db).change_password(user.id, payload.current_password, payload.new_password)
    return ApiResponse.ok(
        data=LogoutResponse(status="password_changed"), request_id=request.state.request_id
    )
