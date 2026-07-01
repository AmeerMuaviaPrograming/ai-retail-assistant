"""Data access layer for the Category entity."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.category import Category
from app.repositories.base_repository import BaseRepository


class CategoryRepository(BaseRepository[Category]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Category)

    def get_by_name(self, name: str) -> Category | None:
        stmt = select(Category).where(Category.name == name)
        return self.db.execute(stmt).scalar_one_or_none()

    def list_paginated(self, skip: int, limit: int) -> tuple[list[Category], int]:
        items_stmt = select(Category).offset(skip).limit(limit)
        items = list(self.db.execute(items_stmt).scalars().all())

        count_stmt = select(func.count()).select_from(Category)
        total = self.db.execute(count_stmt).scalar_one()

        return items, total

    def has_products(self, category_id) -> bool:
        """Checks whether any product still references this category."""
        from app.models.product import Product

        stmt = select(func.count()).select_from(Product).where(Product.category_id == category_id)
        return self.db.execute(stmt).scalar_one() > 0
