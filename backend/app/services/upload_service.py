import os
import cv2
import numpy as np
from pathlib import Path
from typing import Tuple, Union, Optional
from fastapi import UploadFile, HTTPException
from backend.app.core.config import settings
from backend.app.core.logging import logger
from backend.app.utils.security import sanitize_filename, validate_path_within_directory, generate_id

class UploadService:
    @staticmethod
    def validate_file(file: UploadFile) -> None:
        """
        Validates file size, extension, and MIME type.
        Raises HTTPException(400) if validation fails.
        """
        if not file.filename:
            raise HTTPException(status_code=400, detail="Missing filename in upload.")

        ext = Path(file.filename).suffix.lower()
        allowed = settings.ALLOWED_IMAGE_EXTENSIONS.union(settings.ALLOWED_DOCUMENT_EXTENSIONS)
        if ext not in allowed:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file format '{ext}'. Allowed: {', '.join(sorted(allowed))}"
            )

        if file.content_type and file.content_type not in settings.ALLOWED_MIME_TYPES:
            # Allow fallback if content-type is generic octet-stream and ext is valid
            if file.content_type != "application/octet-stream":
                raise HTTPException(
                    status_code=400,
                    detail=f"Unsupported MIME type '{file.content_type}'."
                )

    @staticmethod
    async def read_and_validate_bytes(file: UploadFile) -> bytes:
        """
        Reads upload content and enforces strict size limits.
        """
        UploadService.validate_file(file)
        contents = await file.read()
        if len(contents) == 0:
            raise HTTPException(status_code=400, detail="Uploaded file is empty (0 bytes).")
        if len(contents) > settings.MAX_FILE_SIZE_BYTES:
            raise HTTPException(
                status_code=400,
                detail=f"File exceeds maximum allowed size of {settings.MAX_FILE_SIZE_MB}MB."
            )
        return contents

    @staticmethod
    async def save_upload(file: UploadFile, subfolder: str = "images") -> Tuple[Path, str]:
        """
        Safely saves uploaded file to local disk preventing path traversal.
        Returns (saved_path, safe_filename).
        """
        contents = await UploadService.read_and_validate_bytes(file)
        safe_name = sanitize_filename(file.filename or "upload.bin")
        file_id = generate_id("upload")
        dest_dir = settings.UPLOAD_DIR / subfolder
        os.makedirs(dest_dir, exist_ok=True)

        target_path = dest_dir / f"{file_id}_{safe_name}"
        if not validate_path_within_directory(target_path, settings.UPLOAD_DIR):
            raise HTTPException(status_code=400, detail="Illegal file path detected.")

        with open(target_path, "wb") as f:
            f.write(contents)

        return target_path, safe_name

    @staticmethod
    def decode_image(contents: bytes) -> np.ndarray:
        """
        Decodes byte buffer into OpenCV BGR image array.
        Handles corrupt or truncated images safely.
        """
        try:
            nparr = np.frombuffer(contents, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            if img is None or img.size == 0:
                raise ValueError("cv2.imdecode returned None or empty array.")
            return img
        except Exception as e:
            logger.error(f"Failed to decode image buffer: {e}")
            raise HTTPException(status_code=400, detail="Corrupted or unreadable image file.")

upload_service = UploadService()
