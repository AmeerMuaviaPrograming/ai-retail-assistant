"""Aggregates all v1 endpoint routers into a single APIRouter."""

from fastapi import APIRouter

from app.api.v1.endpoints import (
    ai_assistant,
    auth,
    barcode,
    brands,
    categories,
    inventory,
    products,
    sales,
    search,
)

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(categories.router)
api_router.include_router(brands.router)
api_router.include_router(products.router)
api_router.include_router(inventory.router)
api_router.include_router(sales.router)
api_router.include_router(search.router)
api_router.include_router(ai_assistant.router)
api_router.include_router(barcode.router)
