from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional

class DatasetSplitSchema(BaseModel):
    train: int = 80
    val: int = 10
    test: int = 10

class DatasetSummarySchema(BaseModel):
    language_code: str
    language_name: str
    script: str
    sample_count: int
    manifest_exists: bool
    manifest_path: str
    categories: Dict[str, int] = Field(default_factory=dict)
    splits: DatasetSplitSchema = Field(default_factory=DatasetSplitSchema)
    vocab_size: Optional[int] = 0
    synthetic_ratio: float = 0.8
    warnings: List[str] = Field(default_factory=list)

class DatasetsResponseSchema(BaseModel):
    datasets: Dict[str, DatasetSummarySchema]
    total_samples: int
    note: str

class SampleManifestEntrySchema(BaseModel):
    sample_id: str
    language: str
    image_file: str
    ground_truth_text: str
    category: str
