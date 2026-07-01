"""Data access layer for the Sale and SaleItem entities."""

import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.sale import Sale, SaleItem
from app.repositories.base_repository import BaseRepository


class SaleRepository(BaseRepository[Sale]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Sale)

    def get_by_id_with_items(self, sale_id: uuid.UUID) -> Sale | None:
        stmt = (
            select(Sale)
            .options(joinedload(Sale.items).joinedload(SaleItem.product))
            .where(Sale.id == sale_id)
        )
        return self.db.execute(stmt).unique().scalar_one_or_none()

    def list_paginated_with_items(self, skip: int, limit: int) -> tuple[list[Sale], int]:
        items_stmt = (
            select(Sale)
            .options(joinedload(Sale.items).joinedload(SaleItem.product))
            .order_by(Sale.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        items = list(self.db.execute(items_stmt).unique().scalars().all())

        count_stmt = select(func.count()).select_from(Sale)
        total = self.db.execute(count_stmt).scalar_one()

        return items, total
