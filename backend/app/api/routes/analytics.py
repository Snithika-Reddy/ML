from fastapi import APIRouter, Query, Response, HTTPException
from typing import Optional
from backend.app.schemas.analytics import (
    RealVsSyntheticResponse,
    RobustnessSweepResponse,
    DifficultyAwareResponse,
    ModelComparisonResponse,
    LanguageLeaderboardResponse,
    DatasetAnalyticsResponse,
    PerformanceDashboardResponse,
)
from backend.app.services.analytics_service import analytics_service

router = APIRouter(prefix="/analytics", tags=["Research & Analytics Engine"])

@router.get("/real-vs-synthetic", response_model=RealVsSyntheticResponse)
async def get_real_vs_synthetic(language: str = Query("te", description="Language code: te, hi, ta, kn, ml")):
    """
    FEATURE 1: Compares real-data-only, synthetic-data-only, and real-plus-synthetic training.
    Evaluated under comparable conditions on the independent held-out test split.
    """
    try:
        data = analytics_service.get_real_vs_synthetic_comparison(language=language)
        return RealVsSyntheticResponse(**data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load real vs synthetic comparison: {str(e)}")

@router.get("/robustness-sweep", response_model=RobustnessSweepResponse)
async def get_robustness_sweep(
    language: str = Query("te", description="Language code: te, hi, ta, kn, ml"),
    sample_id: str = Query("te_01", description="Test sample identifier"),
    custom_text: Optional[str] = Query(None, description="Optional custom text sample to evaluate")
):
    """
    FEATURE 2: Evaluates the same sample under 8 distinct distortions:
    Blur, Noise, Low resolution, Brightness, Contrast, Rotation, Perspective, and Compression.
    Records transformation parameters and compares against clean performance.
    """
    try:
        data = analytics_service.evaluate_robustness_sweep(
            language=language,
            sample_id=sample_id,
            custom_text=custom_text
        )
        return RobustnessSweepResponse(**data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to execute robustness sweep: {str(e)}")

@router.get("/difficulty-aware", response_model=DifficultyAwareResponse)
async def get_difficulty_aware_evaluation(language: str = Query("te", description="Language code: te, hi, ta, kn, ml")):
    """
    FEATURE 3: Evaluates recognition performance across 5 linguistic difficulty subsets:
    Simple words, Matra-heavy, Conjunct-heavy, Complex combinations, and Rare characters.
    """
    try:
        data = analytics_service.get_difficulty_aware_evaluation(language=language)
        return DifficultyAwareResponse(**data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to compute difficulty-aware evaluation: {str(e)}")

@router.get("/model-comparison", response_model=ModelComparisonResponse)
async def get_model_comparison(language: str = Query("te", description="Language code: te, hi, ta, kn, ml")):
    """
    FEATURE 4: Compares compatible architectures (CRNN, PARSeq, Transformer Recognizer).
    Records architecture, training configuration, dataset version, checkpoint status,
    CER, WER, accuracy, latency, model size, and hardware used.
    """
    try:
        data = analytics_service.get_model_comparison(language=language)
        return ModelComparisonResponse(**data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve model comparison: {str(e)}")

@router.get("/leaderboard", response_model=LanguageLeaderboardResponse)
async def get_language_leaderboard():
    """
    FEATURE 5: Leaderboard dashboard for Telugu, Hindi, Tamil, Kannada, and Malayalam.
    Displays actual measured metrics and evaluation sample counts.
    Never ranks an untrained model or treats a missing metric as zero.
    """
    try:
        data = analytics_service.get_language_leaderboard()
        return LanguageLeaderboardResponse(**data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate leaderboard: {str(e)}")

@router.get("/dataset-analytics", response_model=DatasetAnalyticsResponse)
@router.get("/dataset-stats", response_model=DatasetAnalyticsResponse)
async def get_dataset_analytics():
    """
    FEATURE 6: Dataset analytics displaying samples per language, per task,
    train/val/test splits, character frequencies, rare glyphs, invalid samples,
    synthetic vs real sample counts, provenance, and license metadata.
    """
    try:
        data = analytics_service.get_dataset_analytics()
        return DatasetAnalyticsResponse(**data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load dataset analytics: {str(e)}")

@router.get("/performance-dashboard", response_model=PerformanceDashboardResponse)
async def get_performance_dashboard():
    """
    FEATURE 7: Aggregated performance telemetry showing CER/WER trends,
    accuracy, latency, model size, training history curves, and robustness.
    """
    try:
        data = analytics_service.get_performance_dashboard()
        return PerformanceDashboardResponse(**data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate performance dashboard: {str(e)}")

@router.get("/export/json")
async def export_evaluation_report_json():
    """
    FEATURE 8: Downloadable evaluation report in JSON format with model version,
    dataset version, evaluation configuration, and timestamp.
    """
    try:
        report = analytics_service.export_report_json()
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to export JSON report: {str(e)}")

@router.get("/export/csv")
async def export_evaluation_report_csv():
    """
    FEATURE 8: Downloadable evaluation report in CSV format.
    """
    try:
        csv_content = analytics_service.export_report_csv()
        return Response(
            content=csv_content,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=indicvision_leaderboard_report.csv"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to export CSV report: {str(e)}")
