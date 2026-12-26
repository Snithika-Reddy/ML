"""
Vision Diagnostics Router.
Analyzes document quality, blur, contrast, skew, and text resolution.
"""

from fastapi import APIRouter, UploadFile, File, HTTPException
import cv2
import numpy as np
from backend.app.ml.diagnostics import compute_image_diagnostics

router = APIRouter(prefix="/vision", tags=["Vision Diagnostics"])

@router.post("/diagnostics")
async def analyze_diagnostics(file: UploadFile = File(...)):
    """Computes Laplacian blur, contrast, skew, and resolution diagnostics."""
    try:
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is None:
            raise HTTPException(status_code=400, detail="Invalid image file or unsupported format.")

        diagnostics = compute_image_diagnostics(img)
        return diagnostics
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Diagnostics analysis failed: {str(e)}")
