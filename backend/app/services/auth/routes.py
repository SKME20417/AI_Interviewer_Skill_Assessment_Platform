from fastapi import APIRouter

from app.core.database import DbSession
from app.core.dependencies import AuthenticatedUser
from app.services.auth.schemas import (
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from app.services.auth.service import AuthService

router = APIRouter()


@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(body: RegisterRequest, db: DbSession) -> TokenResponse:
    return await AuthService(db).register(body)


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest, db: DbSession) -> TokenResponse:
    return await AuthService(db).login(body)


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(body: RefreshRequest, db: DbSession) -> TokenResponse:
    return await AuthService(db).refresh(body.refresh_token)


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: AuthenticatedUser, db: DbSession) -> UserResponse:
    return await AuthService(db).get_me(current_user.user_id)
