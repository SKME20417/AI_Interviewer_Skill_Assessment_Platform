from typing import Annotated

from fastapi import Depends, Header
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.exceptions import ForbiddenException, UnauthorizedException
from app.core.security import decode_token

bearer_scheme = HTTPBearer(auto_error=False)


class CurrentUser:
    """Parsed JWT claims for the authenticated user."""

    def __init__(self, user_id: str, role: str, raw_claims: dict) -> None:
        self.user_id = user_id
        self.role = role
        self.raw_claims = raw_claims


async def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None, Depends(bearer_scheme)
    ] = None,
) -> CurrentUser:
    if credentials is None:
        raise UnauthorizedException(detail="No authentication token provided")
    claims = decode_token(credentials.credentials)
    if claims.get("type") != "access":
        raise UnauthorizedException(detail="Invalid token type")
    return CurrentUser(
        user_id=claims["sub"],
        role=claims.get("role", ""),
        raw_claims=claims,
    )


def require_roles(*roles: str):
    """Factory that returns a dependency enforcing one of the given roles."""

    async def _check(
        current_user: Annotated[CurrentUser, Depends(get_current_user)],
    ) -> CurrentUser:
        if current_user.role not in roles:
            raise ForbiddenException(
                detail=f"Role '{current_user.role}' is not permitted for this operation."
            )
        return current_user

    return _check


# Convenience role dependencies
RequireCandidate = Annotated[CurrentUser, Depends(require_roles("candidate"))]
RequireRecruiter = Annotated[CurrentUser, Depends(require_roles("recruiter", "admin"))]
RequireAdmin = Annotated[CurrentUser, Depends(require_roles("admin"))]
RequireAuditor = Annotated[CurrentUser, Depends(require_roles("auditor", "admin"))]
AuthenticatedUser = Annotated[CurrentUser, Depends(get_current_user)]


async def get_socket_user(token: str) -> CurrentUser:
    """Parse and validate a JWT from a Socket.IO handshake token."""
    claims = decode_token(token)
    if claims.get("type") != "access":
        raise UnauthorizedException(detail="Invalid token type for socket connection")
    return CurrentUser(
        user_id=claims["sub"],
        role=claims.get("role", ""),
        raw_claims=claims,
    )
