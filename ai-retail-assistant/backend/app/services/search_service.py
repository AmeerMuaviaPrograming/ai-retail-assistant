"""
Business logic for product search.

Deliberately thin — validation of the search params is handled by
Pydantic, and the heavy lifting (filtering, joins) lives in the
repository since it's pure data access. This service exists as the
stable entry point that other modules (AI, barcode, frontend) call,
so the underlying query implementation can change without those
callers needing to know.
"""

from app.repositories.product_repository import ProductRepository
from app.schemas.search import ProductSearchParams, ProductSearchResult


class SearchService:
    def __init__(self, db) -> None:
        self.product_repository = ProductRepository(db)

    def search_products(
        self, params: ProductSearchParams
    ) -> tuple[list[ProductSearchResult], int]:
        rows, total = self.product_repository.search(
            query=params.query,
            category_id=params.category_id,
            brand_id=params.brand_id,
            min_price=params.min_price,
            max_price=params.max_price,
            in_stock_only=params.in_stock_only,
            skip=params.skip,
            limit=params.limit,
        )

        results = [
            ProductSearchResult(
                **ProductRead.model_validate(product).model_dump(),
                available_quantity=quantity,
            )
            for product, quantity in rows
        ]

        return results, total


from app.schemas.product import ProductRead  # noqa: E402  (avoids circular import at module load)
