"""Pydantic schemas for product search."""

import uuid
from decimal import Decimal

from pydantic import BaseModel, Field

from app.schemas.product import ProductRead


class ProductSearchParams(BaseModel):
    """
    All fields optional and combinable — an empty query with only
    filters set (e.g., category_id + max_price) is a valid search.
    """

    query: str | None = Field(default=None, min_length=1, max_length=200)
    category_id: uuid.UUID | None = None
    brand_id: uuid.UUID | None = None
    min_price: Decimal | None = Field(default=None, ge=0)
    max_price: Decimal | None = Field(default=None, ge=0)
    in_stock_only: bool = False
    skip: int = Field(default=0, ge=0)
    limit: int = Field(default=50, ge=1, le=200)


class ProductSearchResult(ProductRead):
    """Extends ProductRead with the current stock level, useful for search UIs."""

    available_quantity: int | None = None


class ProductSearchResponse(BaseModel):
    total: int
    skip: int
    limit: int
    items: list[ProductSearchResult]
