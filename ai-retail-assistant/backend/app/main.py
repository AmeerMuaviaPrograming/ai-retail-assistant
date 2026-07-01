"""
FastAPI application entrypoint.
"""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.exceptions import (
    AppException,
    ConflictException,
    ForbiddenException,
    NotFoundException,
    UnauthorizedException,
    ValidationException,
)
from app.db.session import engine

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
)

app.include_router(api_router)

_EXCEPTION_STATUS_MAP = {
    NotFoundException: status.HTTP_404_NOT_FOUND,
    ConflictException: status.HTTP_409_CONFLICT,
    UnauthorizedException: status.HTTP_401_UNAUTHORIZED,
    ForbiddenException: status.HTTP_403_FORBIDDEN,
    ValidationException: status.HTTP_422_UNPROCESSABLE_ENTITY,
}


@app.exception_handler(AppException)
def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    """
    Centralized translation of domain exceptions into HTTP responses.
    Services never construct HTTPException directly, which keeps
    them framework-agnostic; this handler is the single place that
    maps business errors to status codes.
    """
    status_code = _EXCEPTION_STATUS_MAP.get(type(exc), status.HTTP_400_BAD_REQUEST)
    return JSONResponse(status_code=status_code, content={"detail": exc.message})


@app.get("/health", tags=["Health"])
def health_check() -> dict:
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    return {
        "status": "ok",
        "app": settings.app_name,
        "environment": settings.app_env,
    }
