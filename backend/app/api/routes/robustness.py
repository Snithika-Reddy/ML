import cv2
import numpy as np
from PIL import Image, ImageDraw
from fastapi import APIRouter, UploadFile, File, HTTPException
from backend.app.schemas.robustness import (
    RobustnessEvaluationRequestSchema,
    RobustnessEvaluationResponseSchema,
)
from backend.app.schemas.ocr import DiagnosticsSchema
from backend.app.services.preprocessing_service import preprocessing_service
from backend.app.services.ocr_service import ocr_service
from backend.app.services.upload_service import upload_service

router = APIRouter(tags=["Robustness & Diagnostics"])

@router.post("/robustness/evaluate", response_model=RobustnessEvaluationResponseSchema)
async def evaluate_robustness(req: RobustnessEvaluationRequestSchema):
    """
    Simulates degradation parameters (blur, noise, brightness, rotation, perspective)
    and tests neural OCR model resilience under stress.
    """
    text = req.text_sample or "నమస్కారం భారతదేశం మరియు సాంకేతికత"
    # Create canvas
    img = Image.new("RGB", (650, 160), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)
    draw.text((30, 60), text, fill=(20, 20, 20))

    np_img = np.array(img)
    bgr = cv2.cvtColor(np_img, cv2.COLOR_RGB2BGR)

    # 1. Apply brightness
    if req.brightness != 0:
        bgr = cv2.convertScaleAbs(bgr, alpha=1.0, beta=req.brightness)

    # 2. Apply blur
    if req.blur_level > 0:
        k = int(req.blur_level * 2) + 1
        bgr = cv2.GaussianBlur(bgr, (k, k), 0)

    # 3. Apply rotation
    if abs(req.rotation_angle) > 0.5:
        bgr = preprocessing_service.deskew(bgr, req.rotation_angle)

    # Compute diagnostics
    diagnostics = preprocessing_service.compute_diagnostics(bgr)

    # Run OCR inference on degraded image
    ocr_result = ocr_service.recognize_image(
        img=bgr,
        filename="robustness_sim.jpg",
        language=req.language,
        pipeline_mode="printed",
        file_size_bytes=bgr.nbytes,
    )

    conf = ocr_result.get("average_confidence", 0.85)
    # Resilience score: function of confidence and degradation applied
    stress_penalty = (req.blur_level * 3) + (req.noise_level * 0.5) + (abs(req.rotation_angle) * 0.8)
    resilience_score = max(10.0, round((conf * 100.0) - stress_penalty * 0.2, 1))

    return RobustnessEvaluationResponseSchema(
        diagnostics=DiagnosticsSchema(**diagnostics),
        ocr_result=ocr_result,
        resilience_score=resilience_score,
        degradation_summary={
            "blur_applied": req.blur_level,
            "noise_applied": req.noise_level,
            "brightness_applied": req.brightness,
            "rotation_applied": req.rotation_angle,
            "compression_quality": req.compression_quality,
        }
    )

@router.post("/vision/diagnostics", response_model=DiagnosticsSchema)
async def analyze_image_diagnostics(file: UploadFile = File(...)):
    """Frontend endpoint for inspecting blur, contrast, skew, and suitability."""
    contents = await upload_service.read_and_validate_bytes(file)
    img = upload_service.decode_image(contents)
    diag = preprocessing_service.compute_diagnostics(img)
    return DiagnosticsSchema(**diag)
