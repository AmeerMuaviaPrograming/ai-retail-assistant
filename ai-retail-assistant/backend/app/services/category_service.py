"""
Business logic for Category management.

Enforces name uniqueness and prevents deletion of categories still
referenced by products — even though the FK is set to CASCADE at the
DB level (Module 3), we deliberately block the delete at the service
layer so an admin can't silently wipe out an entire product line by
mistake. Explicit intent is safer than relying on cascade behavior.
"""

import uuid

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, NotFoundException
from app.models.category import Category
from app.repositories.category_repository import CategoryRepository
from app.schemas.category import CategoryCreate, CategoryUpdate


class CategoryService:
    def __init__(self, db: Session) -> None:
        self.category_repository = CategoryRepository(db)

    def get_by_id(self, category_id: uuid.UUID) -> Category:
        category = self.category_repository.get_by_id(category_id)
        if category is None:
            raise NotFoundException(f"Category with id '{category_id}' was not found.")
        return category

    def list_categories(self, skip: int, limit: int) -> tuple[list[Category], int]:
        return self.category_repository.list_paginated(skip=skip, limit=limit)

    def create(self, payload: CategoryCreate) -> Category:
        if self.category_repository.get_by_name(payload.name):
            raise ConflictException(f"A category named '{payload.name}' already exists.")

        category = Category(**payload.model_dump())
        return self.category_repository.create(category)

    def update(self, category_id: uuid.UUID, payload: CategoryUpdate) -> Category:
        category = self.get_by_id(category_id)
        updates = payload.model_dump(exclude_unset=True)

        if "name" in updates and updates["name"] != category.name:
            if self.category_repository.get_by_name(updates["name"]):
                raise ConflictException(f"A category named '{updates['name']}' already exists.")

        for field, value in updates.items():
            setattr(category, field, value)

        return self.category_repository.update(category)

    def delete(self, category_id: uuid.UUID) -> None:
        category = self.get_by_id(category_id)

        if self.category_repository.has_products(category_id):
            raise ConflictException(
                "This category cannot be deleted because it still has products assigned to it. "
                "Reassign or remove those products first."
            )

        self.category_repository.delete(category)
