"""Data access layer for the Customer entity."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.customer import Customer
from app.repositories.base_repository import BaseRepository


class CustomerRepository(BaseRepository[Customer]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Customer)

    def get_by_email(self, email: str) -> Customer | None:
        stmt = select(Customer).where(Customer.email == email)
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_phone(self, phone: str) -> Customer | None:
        stmt = select(Customer).where(Customer.phone == phone)
        return self.db.execute(stmt).scalar_one_or_none()

    def list_paginated(self, skip: int, limit: int) -> tuple[list[Customer], int]:
        items_stmt = select(Customer).offset(skip).limit(limit)
        items = list(self.db.execute(items_stmt).scalars().all())

        count_stmt = select(func.count()).select_from(Customer)
        total = self.db.execute(count_stmt).scalar_one()

        return items, total
