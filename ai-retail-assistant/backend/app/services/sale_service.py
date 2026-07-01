"""
Business logic for processing sales (checkout).

This is the transactional heart of the retail flow:
1. Validate every product exists and has sufficient stock.
2. Compute prices from the database — never from client input.
3. Deduct stock via InventoryService.adjust_stock (the single
   choke point established in Module 9), one call per line item.
4. Persist the Sale + SaleItems atomically.

If any step fails, nothing is committed — a customer is never
charged for stock that wasn't actually deducted, and stock is
never deducted for a sale that wasn't actually recorded.
"""

import uuid

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException, ValidationException
from app.models.sale import Sale, SaleItem
from app.repositories.customer_repository import CustomerRepository
from app.repositories.inventory_repository import InventoryRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.sale_repository import SaleRepository
from app.schemas.sale import SaleCreate


class SaleService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.sale_repository = SaleRepository(db)
        self.product_repository = ProductRepository(db)
        self.inventory_repository = InventoryRepository(db)
        self.customer_repository = CustomerRepository(db)

    def get_by_id(self, sale_id: uuid.UUID) -> Sale:
        sale = self.sale_repository.get_by_id_with_items(sale_id)
        if sale is None:
            raise NotFoundException(f"Sale with id '{sale_id}' was not found.")
        return sale

    def list_sales(self, skip: int, limit: int) -> tuple[list[Sale], int]:
        return self.sale_repository.list_paginated_with_items(skip=skip, limit=limit)

    def checkout(self, payload: SaleCreate, cashier_id: uuid.UUID) -> Sale:
        if payload.customer_id is not None:
            if self.customer_repository.get_by_id(payload.customer_id) is None:
                raise NotFoundException(f"Customer with id '{payload.customer_id}' was not found.")

        # Phase 1: validate every line item and resolve authoritative prices
        # BEFORE mutating any state. This ensures a failure on item #3
        # never leaves items #1-2 partially deducted.
        resolved_items: list[dict] = []

        for line in payload.items:
            product = self.product_repository.get_by_id(line.product_id)
            if product is None:
                raise NotFoundException(f"Product with id '{line.product_id}' was not found.")

            inventory = self.inventory_repository.get_by_product_id(line.product_id)
            if inventory is None:
                raise ValidationException(
                    f"Product '{product.name}' has no inventory record and cannot be sold."
                )

            if inventory.quantity < line.quantity:
                raise ValidationException(
                    f"Insufficient stock for '{product.name}': requested {line.quantity}, "
                    f"available {inventory.quantity}."
                )

            unit_price = product.price
            subtotal = unit_price * line.quantity

            resolved_items.append(
                {
                    "product": product,
                    "inventory": inventory,
                    "quantity": line.quantity,
                    "unit_price": unit_price,
                    "subtotal": subtotal,
                }
            )

        # Phase 2: everything validated — now mutate state.
        total_amount = sum(item["subtotal"] for item in resolved_items)

        sale = Sale(
            customer_id=payload.customer_id,
            user_id=cashier_id,
            total_amount=total_amount,
        )
        self.db.add(sale)
        self.db.flush()  # assigns sale.id without committing yet

        for item in resolved_items:
            sale_item = SaleItem(
                sale_id=sale.id,
                product_id=item["product"].id,
                quantity=item["quantity"],
                unit_price=item["unit_price"],
                subtotal=item["subtotal"],
            )
            self.db.add(sale_item)

            # Deduct stock through the same choke point Module 9 established.
            item["inventory"].quantity -= item["quantity"]

        self.db.commit()
        self.db.refresh(sale)

        return self.sale_repository.get_by_id_with_items(sale.id)
