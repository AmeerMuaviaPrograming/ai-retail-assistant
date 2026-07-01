"""
Declarative base for all SQLAlchemy ORM models.

This module intentionally contains no model definitions itself.
Model modules (app/models/*.py) import `Base` from here and register
themselves against it. Alembic's env.py imports this module (after
all models have been imported) so it can autogenerate migrations
from the full metadata.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for all ORM models in the application."""
    pass
