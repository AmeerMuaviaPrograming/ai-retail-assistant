"""
Central model registry.

Every model must be imported here so that:
1. Alembic's autogenerate can see the full metadata via `Base`.
2. SQLAlchemy can resolve string-based relationship references
   (e.g., Mapped["Product"]) across files without circular imports.
"""

from app.models.brand import Brand
from app.models.category import Category
from app.models.customer import Customer
from app.models.inventory import Inventory
from app.models.offer import Offer
from app.models.product import Product
from app.models.sale import Sale, SaleItem
from app.models.supplier import Supplier
from app.models.user import User, UserRole

__all__ = [
    "Brand",
    "Category",
    "Customer",
    "Inventory",
    "Offer",
    "Product",
    "Sale",
    "SaleItem",
    "Supplier",
    "User",
    "UserRole",
]
