"""Data access layer for the Supplier entity."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.supplier import Supplier
from app.repositories.base_repository import BaseRepository


class SupplierRepository(BaseRepository[Supplier]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Supplier)

    def get_by_name(self, name: str) -> Supplier | None:
        stmt = select(Supplier).where(Supplier.name == name)
        return self.db.execute(stmt).scalar_one_or_none()

    def list_paginated(self, skip: int, limit: int) -> tuple[list[Supplier], int]:
        items_stmt = select(Supplier).offset(skip).limit(limit)
        items = list(self.db.execute(items_stmt).scalars().all())

        count_stmt = select(func.count()).select_from(Supplier)
        total = self.db.execute(count_stmt).scalar_one()

        return items, total
