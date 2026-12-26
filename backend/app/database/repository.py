import json
from typing import List, Optional, Dict, Any
from backend.app.database.db import get_db_connection
from backend.app.database.models import ProcessingJobRecord, TrainingJobRecord, EvaluationRunRecord

class Repository:
    # --- Processing Jobs ---
    @staticmethod
    def create_processing_job(record: ProcessingJobRecord) -> None:
        with get_db_connection() as conn:
            conn.execute(
                """
                INSERT INTO processing_jobs (
                    job_id, filename, file_type, file_size_bytes, language,
                    status, confidence, regions_count, latency_ms, error_message, metadata_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record.job_id, record.filename, record.file_type, record.file_size_bytes,
                    record.language, record.status, record.confidence, record.regions_count,
                    record.latency_ms, record.error_message, record.metadata_json
                )
            )

    @staticmethod
    def get_processing_job(job_id: str) -> Optional[Dict[str, Any]]:
        with get_db_connection() as conn:
            cursor = conn.execute("SELECT * FROM processing_jobs WHERE job_id = ?", (job_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    @staticmethod
    def list_processing_jobs(limit: int = 50) -> List[Dict[str, Any]]:
        with get_db_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM processing_jobs ORDER BY created_at DESC LIMIT ?", (limit,)
            )
            return [dict(row) for row in cursor.fetchall()]

    # --- Training Jobs ---
    @staticmethod
    def create_training_job(record: TrainingJobRecord) -> None:
        with get_db_connection() as conn:
            conn.execute(
                """
                INSERT INTO training_jobs (
                    job_id, language, architecture, epochs, batch_size,
                    status, current_epoch, loss, output_dir, log_output
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record.job_id, record.language, record.architecture, record.epochs,
                    record.batch_size, record.status, record.current_epoch, record.loss,
                    record.output_dir, record.log_output
                )
            )

    @staticmethod
    def update_training_job(
        job_id: str,
        status: str,
        current_epoch: Optional[int] = None,
        loss: Optional[float] = None,
        log_output: Optional[str] = None,
        completed_at: Optional[str] = None
    ) -> None:
        with get_db_connection() as conn:
            updates = ["status = ?"]
            params = [status]
            if current_epoch is not None:
                updates.append("current_epoch = ?")
                params.append(current_epoch)
            if loss is not None:
                updates.append("loss = ?")
                params.append(loss)
            if log_output is not None:
                updates.append("log_output = ?")
                params.append(log_output)
            if completed_at is not None:
                updates.append("completed_at = CURRENT_TIMESTAMP")
            params.append(job_id)
            query = f"UPDATE training_jobs SET {', '.join(updates)} WHERE job_id = ?"
            conn.execute(query, tuple(params))

    @staticmethod
    def get_training_job(job_id: str) -> Optional[Dict[str, Any]]:
        with get_db_connection() as conn:
            cursor = conn.execute("SELECT * FROM training_jobs WHERE job_id = ?", (job_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    @staticmethod
    def list_training_jobs(limit: int = 50) -> List[Dict[str, Any]]:
        with get_db_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM training_jobs ORDER BY created_at DESC LIMIT ?", (limit,)
            )
            return [dict(row) for row in cursor.fetchall()]

    # --- Evaluation Runs ---
    @staticmethod
    def record_evaluation_run(record: EvaluationRunRecord) -> None:
        with get_db_connection() as conn:
            conn.execute(
                """
                INSERT INTO evaluation_runs (
                    run_id, language, ground_truth_len, hypothesis_len,
                    cer, wer, char_accuracy, word_accuracy, normalization_mode
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record.run_id, record.language, record.ground_truth_len, record.hypothesis_len,
                    record.cer, record.wer, record.char_accuracy, record.word_accuracy,
                    record.normalization_mode
                )
            )

    @staticmethod
    def list_evaluation_runs(limit: int = 50) -> List[Dict[str, Any]]:
        with get_db_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM evaluation_runs ORDER BY created_at DESC LIMIT ?", (limit,)
            )
            return [dict(row) for row in cursor.fetchall()]

    # --- Dataset Metadata ---
    @staticmethod
    def upsert_dataset_metadata(
        language: str,
        script: str,
        sample_count: int,
        manifest_exists: bool,
        categories: Dict[str, Any],
        splits: Dict[str, Any]
    ) -> None:
        with get_db_connection() as conn:
            conn.execute(
                """
                INSERT INTO dataset_metadata (
                    language, script, sample_count, manifest_exists, categories_json, splits_json, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(language) DO UPDATE SET
                    sample_count=excluded.sample_count,
                    manifest_exists=excluded.manifest_exists,
                    categories_json=excluded.categories_json,
                    splits_json=excluded.splits_json,
                    updated_at=CURRENT_TIMESTAMP
                """,
                (
                    language, script, sample_count, 1 if manifest_exists else 0,
                    json.dumps(categories, ensure_ascii=False), json.dumps(splits)
                )
            )

    @staticmethod
    def list_dataset_metadata() -> List[Dict[str, Any]]:
        with get_db_connection() as conn:
            cursor = conn.execute("SELECT * FROM dataset_metadata")
            return [dict(row) for row in cursor.fetchall()]

    # --- Model Versions ---
    @staticmethod
    def upsert_model_version(
        language: str,
        architecture: str,
        version: str,
        checkpoint_path: Optional[str],
        checkpoint_exists: bool,
        checksum: Optional[str],
        status: str,
        metrics: Optional[Dict[str, Any]]
    ) -> None:
        with get_db_connection() as conn:
            conn.execute(
                """
                INSERT INTO model_versions (
                    language, architecture, version, checkpoint_path,
                    checkpoint_exists, checksum, status, metrics_json, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(language) DO UPDATE SET
                    architecture=excluded.architecture,
                    version=excluded.version,
                    checkpoint_path=excluded.checkpoint_path,
                    checkpoint_exists=excluded.checkpoint_exists,
                    checksum=excluded.checksum,
                    status=excluded.status,
                    metrics_json=excluded.metrics_json,
                    updated_at=CURRENT_TIMESTAMP
                """,
                (
                    language, architecture, version, checkpoint_path,
                    1 if checkpoint_exists else 0, checksum, status,
                    json.dumps(metrics) if metrics else None
                )
            )

    @staticmethod
    def get_model_version(language: str) -> Optional[Dict[str, Any]]:
        with get_db_connection() as conn:
            cursor = conn.execute("SELECT * FROM model_versions WHERE language = ?", (language,))
            row = cursor.fetchone()
            return dict(row) if row else None

    @staticmethod
    def list_model_versions() -> List[Dict[str, Any]]:
        with get_db_connection() as conn:
            cursor = conn.execute("SELECT * FROM model_versions")
            return [dict(row) for row in cursor.fetchall()]

repo = Repository()
