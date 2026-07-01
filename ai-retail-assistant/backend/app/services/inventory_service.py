"""
Business logic for Inventory management.

Owns the critical invariant: stock quantity must never go negative.
All stock movements (sales, restocks, corrections) flow through
`adjust_stock`, giving one auditable choke point — this is also
exactly where the future robot's "item picked up / returned" sensor
events will plug in without needing new business rules.
"""

import uuid

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, NotFoundException, ValidationException
from app.models.inventory import Inventory
from app.repositories.inventory_repository import InventoryRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.supplier_repository import SupplierRepository
from app.schemas.inventory import InventoryAdjust, InventoryInitialize, InventoryUpdate


class InventoryService:
    def __init__(self, db: Session) -> None:
        self.inventory_repository = InventoryRepository(db)
        self.product_repository = ProductRepository(db)
        self.supplier_repository = SupplierRepository(db)

    def get_by_id(self, inventory_id: uuid.UUID) -> Inventory:
        inventory = self.inventory_repository.get_by_id(inventory_id)
        if inventory is None:
            raise NotFoundException(f"Inventory record with id '{inventory_id}' was not found.")
        return inventory

    def get_by_product_id(self, product_id: uuid.UUID) -> Inventory:
        inventory = self.inventory_repository.get_by_product_id(product_id)
        if inventory is None:
            raise NotFoundException(
                f"No inventory record exists for product id '{product_id}'."
            )
        return inventory

    def list_inventory(self, skip: int, limit: int) -> tuple[list[Inventory], int]:
        return self.inventory_repository.list_paginated_with_product(skip=skip, limit=limit)

    def list_low_stock(self, skip: int, limit: int) -> tuple[list[Inventory], int]:
        return self.inventory_repository.list_low_stock(skip=skip, limit=limit)

    def initialize(self, payload: InventoryInitialize) -> Inventory:
        if self.product_repository.get_by_id(payload.product_id) is None:
            raise NotFoundException(f"Product with id '{payload.product_id}' was not found.")

        if self.inventory_repository.get_by_product_id(payload.product_id) is not None:
            raise ConflictException(
                f"Inventory tracking already exists for product id '{payload.product_id}'."
            )

        if payload.supplier_id and self.supplier_repository.get_by_id(payload.supplier_id) is None:
            raise NotFoundException(f"Supplier with id '{payload.supplier_id}' was not found.")

        inventory = Inventory(
            product_id=payload.product_id,
            supplier_id=payload.supplier_id,
            quantity=payload.quantity,
            reorder_level=payload.reorder_level,
        )
        return self.inventory_repository.create(inventory)

    def update_settings(self, inventory_id: uuid.UUID, payload: InventoryUpdate) -> Inventory:
        inventory = self.get_by_id(inventory_id)
        updates = payload.model_dump(exclude_unset=True)

        if "supplier_id" in updates and updates["supplier_id"] is not None:
            if self.supplier_repository.get_by_id(updates["supplier_id"]) is None:
                raise NotFoundException(
                    f"Supplier with id '{updates['supplier_id']}' was not found."
                )

        for field, value in updates.items():
            setattr(inventory, field, value)

        return self.inventory_repository.update(inventory)

    def adjust_stock(self, inventory_id: uuid.UUID, payload: InventoryAdjust) -> Inventory:
        """
        Applies a relative stock movement.

        This is the single choke point for all quantity changes.
        The Sales module (Module 10) calls this with a negative
        `quantity_change` at checkout instead of writing to
        `Inventory.quantity` directly.
        """
        inventory = self.get_by_id(inventory_id)
        new_quantity = inventory.quantity + payload.quantity_change

        if new_quantity < 0:
            raise ValidationException(
                f"Cannot apply this adjustment: resulting quantity ({new_quantity}) "
                f"would be negative. Current stock is {inventory.quantity}."
            )

        inventory.quantity = new_quantity
        return self.inventory_repository.update(inventory)
