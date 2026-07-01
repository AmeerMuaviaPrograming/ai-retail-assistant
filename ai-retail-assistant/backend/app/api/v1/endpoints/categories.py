"""API routes for Category management."""

import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models.user import UserRole
from app.schemas.category import (
    CategoryCreate,
    CategoryListResponse,
    CategoryRead,
    CategoryUpdate,
)
from app.services.category_service import CategoryService

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("", response_model=CategoryListResponse, dependencies=[Depends(get_current_user)])
def list_categories(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> CategoryListResponse:
    service = CategoryService(db)
    items, total = service.list_categories(skip=skip, limit=limit)
    return CategoryListResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=[CategoryRead.model_validate(item) for item in items],
    )


@router.get(
    "/{category_id}", response_model=CategoryRead, dependencies=[Depends(get_current_user)]
)
def get_category(category_id: uuid.UUID, db: Session = Depends(get_db)) -> CategoryRead:
    service = CategoryService(db)
    category = service.get_by_id(category_id)
    return CategoryRead.model_validate(category)


@router.post(
    "",
    response_model=CategoryRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER))],
)
def create_category(payload: CategoryCreate, db: Session = Depends(get_db)) -> CategoryRead:
    service = CategoryService(db)
    category = service.create(payload)
    return CategoryRead.model_validate(category)


@router.patch(
    "/{category_id}",
    response_model=CategoryRead,
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER))],
)
def update_category(
    category_id: uuid.UUID, payload: CategoryUpdate, db: Session = Depends(get_db)
) -> CategoryRead:
    service = CategoryService(db)
    category = service.update(category_id, payload)
    return CategoryRead.model_validate(category)


@router.delete(
    "/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER))],
)
def delete_category(category_id: uuid.UUID, db: Session = Depends(get_db)) -> None:
    service = CategoryService(db)
    service.delete(category_id)
