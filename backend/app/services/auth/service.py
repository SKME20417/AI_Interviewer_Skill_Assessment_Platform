from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictException, UnauthorizedException
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.candidate import Candidate
from app.services.auth.repository import UserRepository
from app.services.auth.schemas import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)

# Roles that may self-register. Admin/auditor accounts are created by admins only.
_SELF_REGISTER_ROLES = {"candidate", "recruiter"}


class AuthService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db
        self._repo = UserRepository(db)

    async def register(self, request: RegisterRequest) -> TokenResponse:
        if request.role not in _SELF_REGISTER_ROLES:
            request = request.model_copy(update={"role": "candidate"})

        existing = await self._repo.get_by_email(request.email)
        if existing:
            raise ConflictException(detail="An account with this email already exists.")

        user = await self._repo.create(
            email=request.email,
            hashed_password=hash_password(request.password),
            full_name=request.full_name,
            role=request.role,
        )

        # Auto-create candidate profile for candidate role
        if user.role == "candidate":
            candidate = Candidate(
                user_id=user.id,
                email=user.email,
                full_name=user.full_name,
            )
            self._db.add(candidate)
            await self._db.flush()

        return TokenResponse(
            access_token=create_access_token(user.id, user.role),
            refresh_token=create_refresh_token(user.id, user.role),
            role=user.role,
        )

    async def login(self, request: LoginRequest) -> TokenResponse:
        user = await self._repo.get_by_email(request.email)
        if not user or not verify_password(request.password, user.hashed_password):
            raise UnauthorizedException(detail="Invalid email or password.")
        if not user.is_active:
            raise UnauthorizedException(detail="Account is deactivated.")

        user.last_login_at = datetime.now(timezone.utc).isoformat()
        await self._db.flush()

        return TokenResponse(
            access_token=create_access_token(user.id, user.role),
            refresh_token=create_refresh_token(user.id, user.role),
            role=user.role,
        )

    async def refresh(self, refresh_token: str) -> TokenResponse:
        claims = decode_token(refresh_token)
        if claims.get("type") != "refresh":
            raise UnauthorizedException(detail="Invalid token type — expected refresh token.")

        user = await self._repo.get_by_id(UUID(claims["sub"]))
        if not user or not user.is_active:
            raise UnauthorizedException(detail="User not found or account deactivated.")

        return TokenResponse(
            access_token=create_access_token(user.id, user.role),
            refresh_token=create_refresh_token(user.id, user.role),
            role=user.role,
        )

    async def get_me(self, user_id: str) -> UserResponse:
        user = await self._repo.get_by_id(UUID(user_id))
        if not user:
            raise UnauthorizedException(detail="User not found.")
        return UserResponse.model_validate(user)
