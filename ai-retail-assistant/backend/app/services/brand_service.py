"""
Business logic for Brand management.

Mirrors CategoryService: enforces name uniqueness and blocks
deletion of a brand still referenced by products, for the same
"explicit intent over silent cascade" reasoning.
"""

import uuid

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, NotFoundException
from app.models.brand import Brand
from app.repositories.brand_repository import BrandRepository
from app.schemas.brand import BrandCreate, BrandUpdate


class BrandService:
    def __init__(self, db: Session) -> None:
        self.brand_repository = BrandRepository(db)

    def get_by_id(self, brand_id: uuid.UUID) -> Brand:
        brand = self.brand_repository.get_by_id(brand_id)
        if brand is None:
            raise NotFoundException(f"Brand with id '{brand_id}' was not found.")
        return brand

    def list_brands(self, skip: int, limit: int) -> tuple[list[Brand], int]:
        return self.brand_repository.list_paginated(skip=skip, limit=limit)

    def create(self, payload: BrandCreate) -> Brand:
        if self.brand_repository.get_by_name(payload.name):
            raise ConflictException(f"A brand named '{payload.name}' already exists.")

        brand = Brand(**payload.model_dump())
        return self.brand_repository.create(brand)

    def update(self, brand_id: uuid.UUID, payload: BrandUpdate) -> Brand:
        brand = self.get_by_id(brand_id)
        updates = payload.model_dump(exclude_unset=True)

        if "name" in updates and updates["name"] != brand.name:
            if self.brand_repository.get_by_name(updates["name"]):
                raise ConflictException(f"A brand named '{updates['name']}' already exists.")

        for field, value in updates.items():
            setattr(brand, field, value)

        return self.brand_repository.update(brand)

    def delete(self, brand_id: uuid.UUID) -> None:
        brand = self.get_by_id(brand_id)

        if self.brand_repository.has_products(brand_id):
            raise ConflictException(
                "This brand cannot be deleted because it still has products assigned to it. "
                "Reassign or remove those products first."
            )

        self.brand_repository.delete(brand)
