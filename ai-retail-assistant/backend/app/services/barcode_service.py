"""
Business logic for barcode decoding and product lookup.

Uses OpenCV to decode the uploaded image bytes into a numpy array
and pyzbar to detect/decode any barcodes present. Decoding is a
pure image-processing operation with no product knowledge — the
resulting barcode string is then looked up against the real
Product table, so a match (or non-match) always reflects the
actual database state, never a guess.
"""

import numpy as np
from cv2 import IMREAD_COLOR, imdecode
from pyzbar.pyzbar import decode as zbar_decode
from sqlalchemy.orm import Session

from app.core.exceptions import ValidationException
from app.repositories.product_repository import ProductRepository
from app.schemas.barcode import BarcodeDecodeResult, BarcodeScanResponse
from app.schemas.product import ProductRead


class BarcodeService:
    def __init__(self, db: Session) -> None:
        self.product_repository = ProductRepository(db)

    def scan(self, image_bytes: bytes) -> BarcodeScanResponse:
        image_array = np.frombuffer(image_bytes, dtype=np.uint8)
        image = imdecode(image_array, IMREAD_COLOR)

        if image is None:
            raise ValidationException(
                "The uploaded file could not be read as an image. "
                "Please upload a valid JPEG or PNG file."
            )

        decoded_objects = zbar_decode(image)

        decoded_results = [
            BarcodeDecodeResult(
                barcode_value=obj.data.decode("utf-8", errors="replace"),
                barcode_type=obj.type,
            )
            for obj in decoded_objects
        ]

        if not decoded_results:
            return BarcodeScanResponse(decoded=[], product=None, matched=False)

        # If multiple barcodes are detected in one image, try each
        # against the catalog in order and return the first real match.
        for result in decoded_results:
            product = self.product_repository.get_by_barcode(result.barcode_value)
            if product is not None:
                return BarcodeScanResponse(
                    decoded=decoded_results,
                    product=ProductRead.model_validate(product),
                    matched=True,
                )

        return BarcodeScanResponse(decoded=decoded_results, product=None, matched=False)
