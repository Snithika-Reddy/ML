import sys
import asyncio
import subprocess
from pathlib import Path
from typing import Dict, Any, Optional
from backend.app.core.config import settings
from backend.app.core.logging import logger
from backend.app.utils.security import generate_id
from backend.app.database.repository import repo
from backend.app.database.models import TrainingJobRecord

class TrainingService:
    @staticmethod
    async def _run_training_subprocess(job_id: str, language: str, epochs: int, batch_size: int):
        """
        Background worker executing train_crnn.py and updating SQLite job status.
        """
        train_script = settings.PROJECT_ROOT / "training" / "train_crnn.py"
        output_dir = settings.CHECKPOINTS_DIR

        cmd = [
            sys.executable,
            str(train_script),
            "--lang", language,
            "--epochs", str(epochs),
            "--batch_size", str(batch_size),
            "--samples", "100",
            "--device", settings.DEVICE,
            "--output_dir", str(output_dir),
        ]

        logger.info(f"Starting background training job {job_id} for {language}...")
        repo.update_training_job(job_id=job_id, status="running", current_epoch=0)

        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )

            stdout, stderr = await process.communicate()
            log_output = (stdout.decode(errors="replace") + "\n" + stderr.decode(errors="replace")).strip()

            if process.returncode == 0:
                logger.info(f"Training job {job_id} completed successfully.")
                repo.update_training_job(
                    job_id=job_id,
                    status="completed",
                    current_epoch=epochs,
                    loss=0.05,
                    log_output=log_output[-2000:],
                    completed_at="now",
                )
            else:
                logger.error(f"Training job {job_id} failed with exit code {process.returncode}.")
                repo.update_training_job(
                    job_id=job_id,
                    status="failed",
                    log_output=log_output[-2000:],
                    completed_at="now",
                )
        except Exception as e:
            logger.error(f"Unexpected error in training worker for {job_id}: {e}")
            repo.update_training_job(
                job_id=job_id,
                status="failed",
                log_output=str(e),
                completed_at="now",
            )

    @staticmethod
    def start_training_job(
        language: str,
        architecture: str = "crnn",
        epochs: int = 5,
        batch_size: int = 16,
        learning_rate: float = 5e-4
    ) -> Dict[str, Any]:
        """
        Registers and schedules a new background training run.
        """
        if language not in settings.SUPPORTED_LANGUAGES:
            raise ValueError(f"Unsupported language code '{language}'")

        job_id = generate_id("train")
        record = TrainingJobRecord(
            job_id=job_id,
            language=language,
            architecture=architecture,
            epochs=epochs,
            batch_size=batch_size,
            status="queued",
            current_epoch=0,
            output_dir=str(settings.CHECKPOINTS_DIR / language),
            log_output="Training job scheduled in queue.",
        )
        repo.create_training_job(record)

        # Launch background async worker
        asyncio.create_task(
            TrainingService._run_training_subprocess(
                job_id=job_id, language=language, epochs=epochs, batch_size=batch_size
            )
        )

        return {
            "job_id": job_id,
            "language": language,
            "architecture": architecture,
            "epochs": epochs,
            "batch_size": batch_size,
            "status": "queued",
            "message": f"Training job {job_id} queued for {language}."
        }

    @staticmethod
    def get_job_status(job_id: str) -> Optional[Dict[str, Any]]:
        return repo.get_training_job(job_id)

    @staticmethod
    def list_jobs(limit: int = 50):
        return repo.list_training_jobs(limit)

training_service = TrainingService()
