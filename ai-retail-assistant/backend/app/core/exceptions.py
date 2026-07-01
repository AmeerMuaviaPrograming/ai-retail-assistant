"""
Custom application exceptions.

Services raise these instead of framework-specific HTTPExceptions,
keeping business logic decoupled from FastAPI. The API layer
(app/api/v1/endpoints) or a central exception handler translates
them into HTTP responses.
"""


class AppException(Exception):
    """Base class for all application-level exceptions."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class NotFoundException(AppException):
    """Raised when a requested resource does not exist."""
    pass


class ConflictException(AppException):
    """Raised when a resource already exists / violates a uniqueness rule."""
    pass


class UnauthorizedException(AppException):
    """Raised when authentication fails (bad credentials, invalid token)."""
    pass


class ForbiddenException(AppException):
    """Raised when an authenticated user lacks permission for an action."""
    pass


class ValidationException(AppException):
    """Raised for business-rule validation failures not caught by Pydantic."""
    pass


class LLMProviderError(AppException):
    """Raised when the external LLM API fails (network, auth, rate limit, timeout)."""
    pass
