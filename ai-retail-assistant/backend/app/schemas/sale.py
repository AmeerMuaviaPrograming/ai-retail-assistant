"""Pydantic schemas for Sale and SaleItem request/response models."""

import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.product import ProductRead


class SaleItemCreate(BaseModel):
    """
    Checkout input for a single line item.

    Only `product_id` and `quantity` are accepted from the client.
    `unit_price` and `subtotal` are NEVER trusted from the request —
    the service always looks up the current price from the database,
    satisfying the "AI/system must never guess, facts come from DB" rule
    applied here to money as well.
    """

    product_id: uuid.UUID
    quantity: int = Field(gt=0)


class SaleCreate(BaseModel):
    customer_id: uuid.UUID | None = None
    items: list[SaleItemCreate] = Field(min_length=1)


class SaleItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    product_id: uuid.UUID
    quantity: int
    unit_price: Decimal
    subtotal: Decimal
    product: ProductRead


class SaleRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    customer_id: uuid.UUID | None
    user_id: uuid.UUID
    total_amount: Decimal
    created_at: datetime
    items: list[SaleItemRead]


class SaleListResponse(BaseModel):
    total: int
    skip: int
    limit: int
    items: list[SaleRead]
