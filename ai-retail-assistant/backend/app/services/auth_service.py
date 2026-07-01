"""
Business logic for authentication: registration and login.

Contains no FastAPI or HTTP-specific code, only domain rules and
raises AppException subclasses on failure. This makes the logic
directly reusable outside the API layer (e.g., a future robot
process authenticating locally against the same database).
"""

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, UnauthorizedException
from app.core.security import create_access_token, hash_password, verify_password
from app.core.config import settings
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import TokenResponse
from app.schemas.user import UserCreate


class AuthService:
    def __init__(self, db: Session) -> None:
        self.user_repository = UserRepository(db)

    def register(self, payload: UserCreate) -> User:
        if self.user_repository.get_by_email(payload.email):
            raise ConflictException("A user with this email already exists.")
        if self.user_repository.get_by_username(payload.username):
            raise ConflictException("A user with this username already exists.")

        user = User(
            username=payload.username,
            email=payload.email,
            hashed_password=hash_password(payload.password),
            role=payload.role,
        )
        return self.user_repository.create(user)

    def authenticate(self, email: str, password: str) -> TokenResponse:
        user = self.user_repository.get_by_email(email)

        if user is None or not verify_password(password, user.hashed_password):
            raise UnauthorizedException("Invalid email or password.")

        if not user.is_active:
            raise UnauthorizedException("This account has been deactivated.")

        access_token = create_access_token(
            subject=str(user.id),
            extra_claims={"role": user.role.value},
        )

        return TokenResponse(
            access_token=access_token,
            expires_in=settings.jwt_access_token_expire_minutes * 60,
        )
