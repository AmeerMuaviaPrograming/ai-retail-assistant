"""Pydantic schemas for Inventory request/response models."""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.product import ProductRead


class InventoryBase(BaseModel):
    reorder_level: int = Field(default=10, ge=0)
    supplier_id: uuid.UUID | None = None


class InventoryInitialize(InventoryBase):
    """Used when stock tracking begins for a product (initial quantity)."""

    product_id: uuid.UUID
    quantity: int = Field(default=0, ge=0)


class InventoryAdjust(BaseModel):
    """
    A relative stock movement.

    `quantity_change` is positive for stock-in (received shipment)
    and negative for stock-out (sale, damage, correction). The
    service enforces that the resulting quantity never goes below zero.
    """

    quantity_change: int
    reason: str = Field(min_length=1, max_length=255)


class InventoryUpdate(BaseModel):
    reorder_level: int | None = Field(default=None, ge=0)
    supplier_id: uuid.UUID | None = None


class InventoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    product_id: uuid.UUID
    supplier_id: uuid.UUID | None
    quantity: int
    reorder_level: int
    created_at: datetime
    updated_at: datetime


class InventoryWithProductRead(InventoryRead):
    """Enriched view used by low-stock reports and dashboards."""

    product: ProductRead


class InventoryListResponse(BaseModel):
    total: int
    skip: int
    limit: int
    items: list[InventoryWithProductRead]
