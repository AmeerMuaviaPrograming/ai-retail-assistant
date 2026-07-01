"""
Business logic for Product management.

Owns all product invariants (unique SKU/barcode, referenced
category/brand must exist) so this logic is identical regardless
of caller — REST API today, robot process tomorrow.
"""

import uuid

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, NotFoundException
from app.models.product import Product
from app.repositories.brand_repository import BrandRepository
from app.repositories.category_repository import CategoryRepository
from app.repositories.product_repository import ProductRepository
from app.schemas.product import ProductCreate, ProductUpdate


class ProductService:
    def __init__(self, db: Session) -> None:
        self.product_repository = ProductRepository(db)
        self.category_repository = CategoryRepository(db)
        self.brand_repository = BrandRepository(db)

    def get_by_id(self, product_id: uuid.UUID) -> Product:
        product = self.product_repository.get_by_id(product_id)
        if product is None:
            raise NotFoundException(f"Product with id '{product_id}' was not found.")
        return product

    def list_products(self, skip: int, limit: int) -> tuple[list[Product], int]:
        return self.product_repository.list_paginated(skip=skip, limit=limit)

    def create(self, payload: ProductCreate) -> Product:
        if self.product_repository.get_by_sku(payload.sku):
            raise ConflictException(f"A product with SKU '{payload.sku}' already exists.")

        if payload.barcode and self.product_repository.get_by_barcode(payload.barcode):
            raise ConflictException(f"A product with barcode '{payload.barcode}' already exists.")

        if self.category_repository.get_by_id(payload.category_id) is None:
            raise NotFoundException(f"Category with id '{payload.category_id}' was not found.")

        if self.brand_repository.get_by_id(payload.brand_id) is None:
            raise NotFoundException(f"Brand with id '{payload.brand_id}' was not found.")

        product = Product(**payload.model_dump())
        return self.product_repository.create(product)

    def update(self, product_id: uuid.UUID, payload: ProductUpdate) -> Product:
        product = self.get_by_id(product_id)
        updates = payload.model_dump(exclude_unset=True)

        if "sku" in updates and updates["sku"] != product.sku:
            if self.product_repository.get_by_sku(updates["sku"]):
                raise ConflictException(f"A product with SKU '{updates['sku']}' already exists.")

        if "barcode" in updates and updates["barcode"] != product.barcode:
            if updates["barcode"] and self.product_repository.get_by_barcode(updates["barcode"]):
                raise ConflictException(
                    f"A product with barcode '{updates['barcode']}' already exists."
                )

        if "category_id" in updates:
            if self.category_repository.get_by_id(updates["category_id"]) is None:
                raise NotFoundException(
                    f"Category with id '{updates['category_id']}' was not found."
                )

        if "brand_id" in updates:
            if self.brand_repository.get_by_id(updates["brand_id"]) is None:
                raise NotFoundException(f"Brand with id '{updates['brand_id']}' was not found.")

        for field, value in updates.items():
            setattr(product, field, value)

        return self.product_repository.update(product)

    def delete(self, product_id: uuid.UUID) -> None:
        product = self.get_by_id(product_id)
        self.product_repository.delete(product)
