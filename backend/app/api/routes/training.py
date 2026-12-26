from fastapi import APIRouter, HTTPException
from typing import List
from backend.app.schemas.training import (
    TrainingJobCreateSchema,
    TrainingJobResponseSchema,
    TrainingJobsListResponse,
)
from backend.app.services.training_service import training_service

router = APIRouter(prefix="/training", tags=["Training Job Management"])

@router.get("/jobs", response_model=TrainingJobsListResponse)
async def list_training_jobs(limit: int = 50):
    """Lists training jobs recorded in SQLite."""
    raw_jobs = training_service.list_jobs(limit=limit)
    jobs = [
        TrainingJobResponseSchema(
            job_id=j["job_id"],
            language=j["language"],
            architecture=j["architecture"],
            epochs=j["epochs"],
            batch_size=j["batch_size"],
            status=j["status"],
            current_epoch=j["current_epoch"],
            loss=j["loss"],
            output_dir=j["output_dir"],
            log_output=j["log_output"],
            created_at=str(j["created_at"]),
            completed_at=str(j["completed_at"]) if j["completed_at"] else None,
        )
        for j in raw_jobs
    ]
    return TrainingJobsListResponse(jobs=jobs, total_count=len(jobs))

@router.get("/jobs/{job_id}", response_model=TrainingJobResponseSchema)
async def get_training_job_status(job_id: str):
    """Retrieves live execution status and console logs for a background training run."""
    j = training_service.get_job_status(job_id)
    if not j:
        raise HTTPException(status_code=404, detail=f"Training job '{job_id}' not found.")

    return TrainingJobResponseSchema(
        job_id=j["job_id"],
        language=j["language"],
        architecture=j["architecture"],
        epochs=j["epochs"],
        batch_size=j["batch_size"],
        status=j["status"],
        current_epoch=j["current_epoch"],
        loss=j["loss"],
        output_dir=j["output_dir"],
        log_output=j["log_output"],
        created_at=str(j["created_at"]),
        completed_at=str(j["completed_at"]) if j["completed_at"] else None,
    )

@router.post("/jobs", response_model=TrainingJobResponseSchema)
async def create_training_job(req: TrainingJobCreateSchema):
    """Schedules a new background training process with CTCLoss."""
    try:
        res = training_service.start_training_job(
            language=req.language,
            architecture=req.architecture,
            epochs=req.epochs,
            batch_size=req.batch_size,
            learning_rate=req.learning_rate,
        )
        return TrainingJobResponseSchema(
            job_id=res["job_id"],
            language=res["language"],
            architecture=res["architecture"],
            epochs=res["epochs"],
            batch_size=res["batch_size"],
            status=res["status"],
            current_epoch=0,
            log_output=res["message"],
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
