from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from backend.app.schemas.ocr import DiagnosticsSchema, OCRResponseSchema

class RobustnessEvaluationRequestSchema(BaseModel):
    language: str = Field("te", description="Language code")
    blur_level: float = Field(0.0, ge=0.0, le=20.0)
    noise_level: float = Field(0.0, ge=0.0, le=100.0)
    brightness: int = Field(0, ge=-255, le=255)
    rotation_angle: float = Field(0.0, ge=-90.0, le=90.0)
    resolution_scale: float = Field(1.0, ge=0.1, le=1.0)
    perspective_skew: float = Field(0.0, ge=-45.0, le=45.0)
    compression_quality: int = Field(95, ge=10, le=100)
    text_sample: Optional[str] = None

class RobustnessEvaluationResponseSchema(BaseModel):
    diagnostics: DiagnosticsSchema
    ocr_result: Optional[OCRResponseSchema] = None
    resilience_score: float = Field(..., description="0-100 retention index under degradation")
    degradation_summary: Dict[str, Any]
