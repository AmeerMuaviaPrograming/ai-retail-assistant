"""API routes for Inventory management."""

import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models.user import UserRole
from app.schemas.inventory import (
    InventoryAdjust,
    InventoryInitialize,
    InventoryListResponse,
    InventoryRead,
    InventoryUpdate,
    InventoryWithProductRead,
)
from app.services.inventory_service import InventoryService

router = APIRouter(prefix="/inventory", tags=["Inventory"])


@router.get("", response_model=InventoryListResponse, dependencies=[Depends(get_current_user)])
def list_inventory(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> InventoryListResponse:
    service = InventoryService(db)
    items, total = service.list_inventory(skip=skip, limit=limit)
    return InventoryListResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=[InventoryWithProductRead.model_validate(item) for item in items],
    )


@router.get(
    "/low-stock",
    response_model=InventoryListResponse,
    dependencies=[Depends(get_current_user)],
)
def list_low_stock(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> InventoryListResponse:
    service = InventoryService(db)
    items, total = service.list_low_stock(skip=skip, limit=limit)
    return InventoryListResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=[InventoryWithProductRead.model_validate(item) for item in items],
    )


@router.get(
    "/product/{product_id}",
    response_model=InventoryRead,
    dependencies=[Depends(get_current_user)],
)
def get_inventory_by_product(product_id: uuid.UUID, db: Session = Depends(get_db)) -> InventoryRead:
    service = InventoryService(db)
    inventory = service.get_by_product_id(product_id)
    return InventoryRead.model_validate(inventory)


@router.post(
    "",
    response_model=InventoryRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER))],
)
def initialize_inventory(payload: InventoryInitialize, db: Session = Depends(get_db)) -> InventoryRead:
    service = InventoryService(db)
    inventory = service.initialize(payload)
    return InventoryRead.model_validate(inventory)


@router.patch(
    "/{inventory_id}",
    response_model=InventoryRead,
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER))],
)
def update_inventory_settings(
    inventory_id: uuid.UUID, payload: InventoryUpdate, db: Session = Depends(get_db)
) -> InventoryRead:
    service = InventoryService(db)
    inventory = service.update_settings(inventory_id, payload)
    return InventoryRead.model_validate(inventory)


@router.post(
    "/{inventory_id}/adjust",
    response_model=InventoryRead,
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER))],
)
def adjust_stock(
    inventory_id: uuid.UUID, payload: InventoryAdjust, db: Session = Depends(get_db)
) -> InventoryRead:
    service = InventoryService(db)
    inventory = service.adjust_stock(inventory_id, payload)
    return InventoryRead.model_validate(inventory)
