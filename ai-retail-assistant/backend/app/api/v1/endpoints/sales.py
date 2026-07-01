"""API routes for Sales (checkout and history)."""

import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.sale import SaleCreate, SaleListResponse, SaleRead
from app.services.sale_service import SaleService

router = APIRouter(prefix="/sales", tags=["Sales"])


@router.get("", response_model=SaleListResponse, dependencies=[Depends(get_current_user)])
def list_sales(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> SaleListResponse:
    service = SaleService(db)
    items, total = service.list_sales(skip=skip, limit=limit)
    return SaleListResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=[SaleRead.model_validate(item) for item in items],
    )


@router.get("/{sale_id}", response_model=SaleRead, dependencies=[Depends(get_current_user)])
def get_sale(sale_id: uuid.UUID, db: Session = Depends(get_db)) -> SaleRead:
    service = SaleService(db)
    sale = service.get_by_id(sale_id)
    return SaleRead.model_validate(sale)


@router.post("", response_model=SaleRead, status_code=status.HTTP_201_CREATED)
def checkout(
    payload: SaleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SaleRead:
    """
    Any authenticated staff member (cashier, manager, or admin) can
    process a checkout — this is the day-to-day operational action,
    unlike catalog/inventory writes which are restricted to
    admin/manager.
    """
    service = SaleService(db)
    sale = service.checkout(payload, cashier_id=current_user.id)
    return SaleRead.model_validate(sale)
