"""API routes for barcode scanning."""

from fastapi import APIRouter, Depends, UploadFile, status
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user
from app.core.exceptions import ValidationException
from app.db.session import get_db
from app.schemas.barcode import BarcodeScanResponse
from app.services.barcode_service import BarcodeService

router = APIRouter(prefix="/barcode", tags=["Barcode"])

_ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}
_MAX_UPLOAD_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB


@router.post(
    "/scan",
    response_model=BarcodeScanResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(get_current_user)],
)
async def scan_barcode(
    file: UploadFile,
    db: Session = Depends(get_db),
) -> BarcodeScanResponse:
    if file.content_type not in _ALLOWED_CONTENT_TYPES:
        raise ValidationException(
            f"Unsupported file type '{file.content_type}'. "
            f"Please upload a JPEG, PNG, or WEBP image."
        )

    image_bytes = await file.read()

    if len(image_bytes) > _MAX_UPLOAD_SIZE_BYTES:
        raise ValidationException("The uploaded image exceeds the 10 MB size limit.")

    if len(image_bytes) == 0:
        raise ValidationException("The uploaded file is empty.")

    service = BarcodeService(db)
    return service.scan(image_bytes)
