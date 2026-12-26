from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List

class ModelEvaluationMetricsSchema(BaseModel):
    cer: Optional[float] = None
    wer: Optional[float] = None
    char_accuracy: Optional[float] = None
    word_accuracy: Optional[float] = None
    val_samples: Optional[int] = None
    test_samples: Optional[int] = None

class ModelEntrySchema(BaseModel):
    language_id: str
    language_name: str
    script: str
    architecture: str
    checkpoint_path: Optional[str] = None
    checkpoint_exists: bool
    checkpoint_checksum: Optional[str] = None
    file_size_mb: float = 0.0
    vocab_size: int = 0
    vocab_config: Dict[str, Any] = Field(default_factory=dict)
    training_status: str  # "trained", "ready_for_training", "checkpoint_missing"
    evaluation_status: str  # "evaluated", "not_evaluated"
    model_version: str = "1.0.0"
    dataset_version: str = "v1"
    device_config: str = "cpu"
    genuine_eval_metrics: Optional[ModelEvaluationMetricsSchema] = None

class ModelsListResponse(BaseModel):
    models: List[ModelEntrySchema]
    total_languages: int = 5
    ready_count: int
    device: str
    note: str
