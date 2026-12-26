import pytest
from backend.app.database.db import init_db, get_db_connection
from backend.app.database.repository import repo
from backend.app.database.models import ProcessingJobRecord, TrainingJobRecord, EvaluationRunRecord
from backend.app.utils.security import generate_id

def test_database_init():
    init_db()
    with get_db_connection() as conn:
        cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row["name"] for row in cursor.fetchall()]
        assert "processing_jobs" in tables
        assert "training_jobs" in tables
        assert "evaluation_runs" in tables
        assert "dataset_metadata" in tables
        assert "model_versions" in tables

def test_processing_job_crud():
    job_id = generate_id("test_job")
    record = ProcessingJobRecord(
        job_id=job_id,
        filename="scan.png",
        file_type="image",
        file_size_bytes=1024,
        language="te",
        status="completed",
        confidence=0.92,
        regions_count=3,
        latency_ms=45.2,
    )
    repo.create_processing_job(record)

    fetched = repo.get_processing_job(job_id)
    assert fetched is not None
    assert fetched["job_id"] == job_id
    assert fetched["filename"] == "scan.png"
    assert fetched["confidence"] == 0.92

def test_training_job_crud():
    job_id = generate_id("test_train")
    record = TrainingJobRecord(
        job_id=job_id,
        language="hi",
        architecture="crnn",
        epochs=3,
        batch_size=16,
        status="queued",
    )
    repo.create_training_job(record)

    fetched = repo.get_training_job(job_id)
    assert fetched is not None
    assert fetched["status"] == "queued"

    # Update job
    repo.update_training_job(job_id=job_id, status="running", current_epoch=1, loss=0.45)
    updated = repo.get_training_job(job_id)
    assert updated["status"] == "running"
    assert updated["current_epoch"] == 1
    assert updated["loss"] == 0.45
