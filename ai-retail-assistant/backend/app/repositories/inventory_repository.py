"""Data access layer for the Inventory entity."""

import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.inventory import Inventory
from app.repositories.base_repository import BaseRepository


class InventoryRepository(BaseRepository[Inventory]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Inventory)

    def get_by_product_id(self, product_id: uuid.UUID) -> Inventory | None:
        stmt = select(Inventory).where(Inventory.product_id == product_id)
        return self.db.execute(stmt).scalar_one_or_none()

    def list_paginated_with_product(self, skip: int, limit: int) -> tuple[list[Inventory], int]:
        items_stmt = (
            select(Inventory)
            .options(joinedload(Inventory.product))
            .offset(skip)
            .limit(limit)
        )
        items = list(self.db.execute(items_stmt).scalars().all())

        count_stmt = select(func.count()).select_from(Inventory)
        total = self.db.execute(count_stmt).scalar_one()

        return items, total

    def list_low_stock(self, skip: int, limit: int) -> tuple[list[Inventory], int]:
        """Returns inventory rows where quantity has fallen to/below reorder_level."""
        condition = Inventory.quantity <= Inventory.reorder_level

        items_stmt = (
            select(Inventory)
            .options(joinedload(Inventory.product))
            .where(condition)
            .offset(skip)
            .limit(limit)
        )
        items = list(self.db.execute(items_stmt).scalars().all())

        count_stmt = select(func.count()).select_from(Inventory).where(condition)
        total = self.db.execute(count_stmt).scalar_one()

        return items, total
