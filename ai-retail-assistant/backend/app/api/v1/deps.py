"""
Shared FastAPI dependencies for the v1 API.

Provides the current authenticated user (decoded from the JWT), a
role-based access guard, and the LLM client used by the AI module.
"""

import uuid

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.session import get_db
from app.integrations.llm.llm_client import LLMClient
from app.integrations.llm.llm_provider import AnthropicLLMClient
from app.models.user import User, UserRole
from app.repositories.user_repository import UserRepository

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_access_token(token)
        user_id = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = UserRepository(db).get_by_id(uuid.UUID(user_id))
    if user is None or not user.is_active:
        raise credentials_exception

    return user


def require_roles(*allowed_roles: UserRole):
    """
    Dependency factory returning a guard that only permits the
    specified roles. Usage:
        Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER))
    """

    def _guard(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action.",
            )
        return current_user

    return _guard


def get_llm_client() -> LLMClient:
    """
    Provides the configured LLM client. Centralizing this here means
    swapping providers is a one-line change, and tests can override
    this dependency with a fake client without touching AIService.
    """
    return AnthropicLLMClient()
