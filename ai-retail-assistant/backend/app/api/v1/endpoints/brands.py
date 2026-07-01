"""API routes for Brand management."""

import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models.user import UserRole
from app.schemas.brand import BrandCreate, BrandListResponse, BrandRead, BrandUpdate
from app.services.brand_service import BrandService

router = APIRouter(prefix="/brands", tags=["Brands"])


@router.get("", response_model=BrandListResponse, dependencies=[Depends(get_current_user)])
def list_brands(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> BrandListResponse:
    service = BrandService(db)
    items, total = service.list_brands(skip=skip, limit=limit)
    return BrandListResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=[BrandRead.model_validate(item) for item in items],
    )


@router.get("/{brand_id}", response_model=BrandRead, dependencies=[Depends(get_current_user)])
def get_brand(brand_id: uuid.UUID, db: Session = Depends(get_db)) -> BrandRead:
    service = BrandService(db)
    brand = service.get_by_id(brand_id)
    return BrandRead.model_validate(brand)


@router.post(
    "",
    response_model=BrandRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER))],
)
def create_brand(payload: BrandCreate, db: Session = Depends(get_db)) -> BrandRead:
    service = BrandService(db)
    brand = service.create(payload)
    return BrandRead.model_validate(brand)


@router.patch(
    "/{brand_id}",
    response_model=BrandRead,
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER))],
)
def update_brand(
    brand_id: uuid.UUID, payload: BrandUpdate, db: Session = Depends(get_db)
) -> BrandRead:
    service = BrandService(db)
    brand = service.update(brand_id, payload)
    return BrandRead.model_validate(brand)


@router.delete(
    "/{brand_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER))],
)
def delete_brand(brand_id: uuid.UUID, db: Session = Depends(get_db)) -> None:
    service = BrandService(db)
    service.delete(brand_id)
