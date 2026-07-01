"""API routes for product search."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user
from app.db.session import get_db
from app.schemas.search import ProductSearchParams, ProductSearchResponse
from app.services.search_service import SearchService

router = APIRouter(prefix="/search", tags=["Search"])


@router.get("/products", response_model=ProductSearchResponse, dependencies=[Depends(get_current_user)])
def search_products(
    params: ProductSearchParams = Depends(),
    db: Session = Depends(get_db),
) -> ProductSearchResponse:
    service = SearchService(db)
    items, total = service.search_products(params)
    return ProductSearchResponse(
        total=total,
        skip=params.skip,
        limit=params.limit,
        items=items,
    )
