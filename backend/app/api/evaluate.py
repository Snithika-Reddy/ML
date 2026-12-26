"""
Evaluation API Router.
Provides on-demand quantitative benchmark calculations: CER, WER, Accuracy, and diff alignments.
"""

from fastapi import APIRouter
from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from backend.app.evaluation.metrics import compute_ocr_metrics

router = APIRouter(prefix="/evaluate", tags=["Evaluation & Benchmarks"])

class EvaluationRequest(BaseModel):
    language: str = "te"
    ground_truth: str
    hypothesis: str
    normalization_mode: str = "nfc_strict"

@router.post("/metrics")
async def evaluate_metrics(req: EvaluationRequest):
    """Computes exact Character Error Rate, Word Error Rate, and Unicode diff tokens."""
    return compute_ocr_metrics(
        ground_truth=req.ground_truth,
        hypothesis=req.hypothesis,
        language=req.language,
        normalization_mode=req.normalization_mode,
    )
