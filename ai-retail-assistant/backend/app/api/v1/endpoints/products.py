"""API routes for Product management."""

import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models.user import UserRole
from app.schemas.product import (
    ProductCreate,
    ProductListResponse,
    ProductRead,
    ProductUpdate,
)
from app.services.product_service import ProductService

router = APIRouter(prefix="/products", tags=["Products"])


@router.get("", response_model=ProductListResponse, dependencies=[Depends(get_current_user)])
def list_products(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> ProductListResponse:
    service = ProductService(db)
    items, total = service.list_products(skip=skip, limit=limit)
    return ProductListResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=[ProductRead.model_validate(item) for item in items],
    )


@router.get("/{product_id}", response_model=ProductRead, dependencies=[Depends(get_current_user)])
def get_product(product_id: uuid.UUID, db: Session = Depends(get_db)) -> ProductRead:
    service = ProductService(db)
    product = service.get_by_id(product_id)
    return ProductRead.model_validate(product)


@router.post(
    "",
    response_model=ProductRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER))],
)
def create_product(payload: ProductCreate, db: Session = Depends(get_db)) -> ProductRead:
    service = ProductService(db)
    product = service.create(payload)
    return ProductRead.model_validate(product)


@router.patch(
    "/{product_id}",
    response_model=ProductRead,
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER))],
)
def update_product(
    product_id: uuid.UUID, payload: ProductUpdate, db: Session = Depends(get_db)
) -> ProductRead:
    service = ProductService(db)
    product = service.update(product_id, payload)
    return ProductRead.model_validate(product)


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER))],
)
def delete_product(product_id: uuid.UUID, db: Session = Depends(get_db)) -> None:
    service = ProductService(db)
    service.delete(product_id)
