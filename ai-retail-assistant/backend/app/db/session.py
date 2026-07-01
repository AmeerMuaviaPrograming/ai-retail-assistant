"""
Database engine and session management.

Provides:
- `engine`: the SQLAlchemy engine, created once per process.
- `SessionLocal`: a session factory bound to that engine.
- `get_db`: a FastAPI dependency that yields a request-scoped
  session and guarantees it is closed afterward, regardless of
  success or failure.
"""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings

engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,   # Verifies connections are alive before use (handles DB restarts)
    pool_size=10,
    max_overflow=20,
    future=True,
)

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    future=True,
)


def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency that provides a database session per request.

    Usage:
        @router.get("/items")
        def list_items(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
