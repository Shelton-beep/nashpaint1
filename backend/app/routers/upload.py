import os
import uuid
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse


router = APIRouter(prefix="/api/upload", tags=["upload"])

UPLOAD_DIR = Path("backend/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/image")
async def upload_image(file: UploadFile = File(...)):
    """
    Accepts an uploaded image and stores it locally.
    In production, integrate Cloudinary or S3 and return the public URL.
    """
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image.")

    ext = os.path.splitext(file.filename or "")[1] or ".png"
    filename = f"{uuid.uuid4().hex}{ext}"
    dest = UPLOAD_DIR / filename

    content = await file.read()
    dest.write_bytes(content)

    # For local dev we can expose this via a static route (e.g. /static/uploads/...)
    public_url = f"/static/uploads/{filename}"

    return JSONResponse({"url": public_url, "filename": filename})


