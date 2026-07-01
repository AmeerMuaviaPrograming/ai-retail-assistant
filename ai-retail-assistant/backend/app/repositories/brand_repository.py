"""Data access layer for the Brand entity."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.brand import Brand
from app.repositories.base_repository import BaseRepository


class BrandRepository(BaseRepository[Brand]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Brand)

    def get_by_name(self, name: str) -> Brand | None:
        stmt = select(Brand).where(Brand.name == name)
        return self.db.execute(stmt).scalar_one_or_none()

    def list_paginated(self, skip: int, limit: int) -> tuple[list[Brand], int]:
        items_stmt = select(Brand).offset(skip).limit(limit)
        items = list(self.db.execute(items_stmt).scalars().all())

        count_stmt = select(func.count()).select_from(Brand)
        total = self.db.execute(count_stmt).scalar_one()

        return items, total

    def has_products(self, brand_id) -> bool:
        """Checks whether any product still references this brand."""
        from app.models.product import Product

        stmt = select(func.count()).select_from(Product).where(Product.brand_id == brand_id)
        return self.db.execute(stmt).scalar_one() > 0
