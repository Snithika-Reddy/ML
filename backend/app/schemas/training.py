from pydantic import BaseModel, Field
from typing import Optional, List

class TrainingJobCreateSchema(BaseModel):
    language: str = Field(..., description="Target Indic language: te, hi, ta, kn, ml")
    architecture: str = Field("crnn", description="Model architecture: crnn or parseq")
    epochs: int = Field(5, ge=1, le=100, description="Number of training epochs")
    batch_size: int = Field(16, ge=1, le=128, description="Batch size")
    learning_rate: float = Field(5e-4, gt=0, le=0.1, description="Learning rate")

class TrainingJobResponseSchema(BaseModel):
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

class TrainingJobsListResponse(BaseModel):
    jobs: List[TrainingJobResponseSchema]
    total_count: int
