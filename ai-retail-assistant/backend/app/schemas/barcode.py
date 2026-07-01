"""Pydantic schemas for barcode scanning."""

from pydantic import BaseModel

from app.schemas.product import ProductRead


class BarcodeDecodeResult(BaseModel):
    barcode_value: str
    barcode_type: str


class BarcodeScanResponse(BaseModel):
    decoded: list[BarcodeDecodeResult]
    """All barcodes found in the image, even ones that don't match a product."""

    product: ProductRead | None
    """The matched product, if any decoded barcode corresponds to one in the catalog."""

    matched: bool
