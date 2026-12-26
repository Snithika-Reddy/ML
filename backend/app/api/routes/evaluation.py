from fastapi import APIRouter
from typing import List
from backend.app.schemas.evaluation import (
    EvaluationCompareRequest,
    EvaluationResponseSchema,
    EvaluationRunRecordSchema,
    DatasetEvaluationRequest,
    DatasetEvaluationResponseSchema,
)
from backend.app.services.evaluation_service import evaluation_service
from backend.app.database.repository import repo

router = APIRouter(tags=["Evaluation Center"])

@router.post("/evaluation/compare", response_model=EvaluationResponseSchema)
@router.post("/evaluate/metrics", response_model=EvaluationResponseSchema)  # Frontend alias
async def compare_transcriptions(req: EvaluationCompareRequest):
    """
    Computes exact Levenshtein CER, WER, Character/Word Accuracy, exact-word match rate,
    character/word alignment traces, and linguistic error categorization.
    """
    res = evaluation_service.compare(
        ground_truth=req.ground_truth,
        hypothesis=req.hypothesis,
        language=req.language,
        normalization_mode=req.normalization_mode,
        latency_ms=req.inference_latency_ms or 0.0,
    )
    return EvaluationResponseSchema(**res)

@router.post("/evaluation/dataset", response_model=DatasetEvaluationResponseSchema)
async def evaluate_dataset(req: DatasetEvaluationRequest):
    """
    Evaluates real model checkpoints against the independent test dataset split.
    Calculates mean CER, WER, Char/Word accuracy, exact-word match rate,
    aggregate error categories, and per-sample results.
    """
    res = evaluation_service.evaluate_dataset(
        language=req.language,
        split=req.split,
        model_version=req.model_version or "1.0.0",
        normalization_mode=req.normalization_mode or "nfc_strict",
    )
    return DatasetEvaluationResponseSchema(**res)

@router.get("/evaluation/results", response_model=List[EvaluationRunRecordSchema])
async def list_evaluation_results(limit: int = 50):
    """Retrieves historic evaluation benchmarks from SQLite database."""
    runs = repo.list_evaluation_runs(limit=limit)
    return [
        EvaluationRunRecordSchema(
            run_id=r["run_id"],
            language=r["language"],
            ground_truth_len=r["ground_truth_len"],
            hypothesis_len=r["hypothesis_len"],
            cer=r["cer"],
            wer=r["wer"],
            char_accuracy=r["char_accuracy"],
            word_accuracy=r["word_accuracy"],
            normalization_mode=r["normalization_mode"],
            created_at=str(r["created_at"]),
        )
        for r in runs
    ]
