"""Data access layer for the Product entity."""

import uuid
from decimal import Decimal

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.models.inventory import Inventory
from app.models.product import Product
from app.repositories.base_repository import BaseRepository


class ProductRepository(BaseRepository[Product]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Product)

    def get_by_sku(self, sku: str) -> Product | None:
        stmt = select(Product).where(Product.sku == sku)
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_barcode(self, barcode: str) -> Product | None:
        stmt = select(Product).where(Product.barcode == barcode)
        return self.db.execute(stmt).scalar_one_or_none()

    def list_paginated(self, skip: int, limit: int) -> tuple[list[Product], int]:
        items_stmt = select(Product).offset(skip).limit(limit)
        items = list(self.db.execute(items_stmt).scalars().all())

        count_stmt = select(func.count()).select_from(Product)
        total = self.db.execute(count_stmt).scalar_one()

        return items, total

    def search(
        self,
        *,
        query: str | None,
        category_id: uuid.UUID | None,
        brand_id: uuid.UUID | None,
        min_price: Decimal | None,
        max_price: Decimal | None,
        in_stock_only: bool,
        skip: int,
        limit: int,
    ) -> tuple[list[tuple[Product, int | None]], int]:
        """
        Returns a list of (Product, available_quantity) tuples plus a
        total count, applying every provided filter as an AND condition.
        Text search matches name, SKU, barcode, or description
        (case-insensitive, partial match).
        """
        conditions = []

        if query:
            pattern = f"%{query}%"
            conditions.append(
                or_(
                    Product.name.ilike(pattern),
                    Product.sku.ilike(pattern),
                    Product.barcode.ilike(pattern),
                    Product.description.ilike(pattern),
                )
            )

        if category_id:
            conditions.append(Product.category_id == category_id)

        if brand_id:
            conditions.append(Product.brand_id == brand_id)

        if min_price is not None:
            conditions.append(Product.price >= min_price)

        if max_price is not None:
            conditions.append(Product.price <= max_price)

        if in_stock_only:
            conditions.append(Inventory.quantity > 0)

        base_stmt = (
            select(Product, Inventory.quantity)
            .outerjoin(Inventory, Inventory.product_id == Product.id)
            .options(joinedload(Product.category), joinedload(Product.brand))
        )

        for condition in conditions:
            base_stmt = base_stmt.where(condition)

        items_stmt = base_stmt.order_by(Product.name).offset(skip).limit(limit)
        rows = self.db.execute(items_stmt).unique().all()
        items = [(row[0], row[1]) for row in rows]

        count_stmt = (
            select(func.count(func.distinct(Product.id)))
            .select_from(Product)
            .outerjoin(Inventory, Inventory.product_id == Product.id)
        )
        for condition in conditions:
            count_stmt = count_stmt.where(condition)

        total = self.db.execute(count_stmt).scalar_one()

        return items, total
