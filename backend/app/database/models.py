from dataclasses import dataclass
from typing import Optional, Dict, Any

@dataclass
class ProcessingJobRecord:
    job_id: str
    filename: str
    file_type: str
    file_size_bytes: int
    language: str
    status: str
    confidence: Optional[float] = None
    regions_count: int = 0
    latency_ms: float = 0.0
    error_message: Optional[str] = None
    metadata_json: Optional[str] = None
    created_at: Optional[str] = None

@dataclass
class TrainingJobRecord:
    job_id: str
    language: str
    architecture: str
    epochs: int
    batch_size: int
    status: str
    current_epoch: int = 0
    loss: Optional[float] = None
    output_dir: Optional[str] = None
    log_output: Optional[str] = None
    created_at: Optional[str] = None
    completed_at: Optional[str] = None

@dataclass
class EvaluationRunRecord:
    run_id: str
    language: str
    ground_truth_len: int
    hypothesis_len: int
    cer: float
    wer: float
    char_accuracy: float
    word_accuracy: float
    normalization_mode: str
    created_at: Optional[str] = None
