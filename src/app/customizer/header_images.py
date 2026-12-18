from typing import Any

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Content


def validate_header_image(db: Session, attachment_id: int) -> dict[str, Any]:
    """Resolve a media reference before the caller changes any customizer setting."""
    if attachment_id <= 0:
        raise HTTPException(status_code=400, detail={"code": "rest_invalid_param", "message": "Invalid attachment id"})
    image = db.scalar(
        select(Content).where(Content.kind == "media", Content.id == attachment_id)
    )
    if image is None:
        raise HTTPException(status_code=404, detail={"code": "rest_attachment_invalid_id", "message": "Image not found"})
    mime_type = (image.extra or {}).get("mime_type")
    if not isinstance(mime_type, str) or mime_type.split("/", 1)[0] != "image":
        raise HTTPException(status_code=404, detail={"code": "rest_attachment_invalid_id", "message": "Image not found"})
    return {"id": image.id, "url": (image.extra or {}).get("url", ""), "title": image.title}
