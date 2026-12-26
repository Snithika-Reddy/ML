from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class DiffTokenSchema(BaseModel):
    type: str  # 'equal', 'delete', 'insert', 'replace'
    gt_char: str
    hyp_char: str

class CharacterAlignmentItem(BaseModel):
    ref_char: str
    hyp_char: str
    operation: str  # 'match', 'substitution', 'insertion', 'deletion'
    is_matra: bool = False
    is_virama: bool = False

class WordAlignmentItem(BaseModel):
    ref_word: str
    hyp_word: str
    operation: str  # 'correct', 'substituted', 'deleted', 'inserted'
    edit_distance: int
    confidence: Optional[float] = 1.0

class ErrorCategoriesSchema(BaseModel):
    substitutions: int = 0
    insertions: int = 0
    deletions: int = 0
    vowel_sign_matra_errors: int = 0
    conjunct_virama_errors: int = 0
    rare_character_errors: int = 0
    blur_related_inferred: int = 0
    low_res_related_inferred: int = 0
    noise_related_inferred: int = 0
    handwriting_related_inferred: int = 0

class EvaluationCompareRequest(BaseModel):
    ground_truth: str = Field(..., description="Reference ground truth transcription")
    hypothesis: str = Field(..., description="OCR hypothesis output string")
    language: str = Field("te", description="Language code")
    normalization_mode: str = Field("nfc_strict", description="Normalization mode: nfc_strict, nfc_relaxed, raw")
    inference_latency_ms: Optional[float] = 0.0

class EvaluationResponseSchema(BaseModel):
    language: str
    ground_truth: str
    hypothesis: str
    char_edit_distance: int
    num_ground_truth_chars: int
    num_hypothesis_chars: int
    cer: float
    char_accuracy: float
    correct_matched_words: int
    total_ground_truth_words: int
    exact_matched_words: int
    exact_word_match_rate: float
    wer: float
    word_accuracy: float
    inference_latency_ms: Optional[float] = 0.0
    difficult_char_accuracy: float = 100.0
    normalization_mode: str
    diff_tokens: List[DiffTokenSchema] = Field(default_factory=list)
    character_alignments: List[CharacterAlignmentItem] = Field(default_factory=list)
    word_alignments: List[WordAlignmentItem] = Field(default_factory=list)
    error_categories: ErrorCategoriesSchema = Field(default_factory=ErrorCategoriesSchema)
    warnings: List[str] = Field(default_factory=list)

class EvaluationRunRecordSchema(BaseModel):
    run_id: str
    language: str
    ground_truth_len: int
    hypothesis_len: int
    cer: float
    wer: float
    char_accuracy: float
    word_accuracy: float
    normalization_mode: str
    created_at: str

class DatasetEvaluationRequest(BaseModel):
    language: str = Field("te", description="Language code: te, hi, ta, kn, ml")
    split: str = Field("test", description="Dataset split: test, val, train")
    model_version: Optional[str] = Field("1.0.0", description="Model version identifier")
    normalization_mode: Optional[str] = Field("nfc_strict", description="Unicode normalization mode")

class SampleEvaluationResult(BaseModel):
    sample_id: str
    image_name: str
    ground_truth: str
    hypothesis: str
    cer: float
    wer: float
    char_accuracy: float
    word_accuracy: float
    latency_ms: float
    error_categories: ErrorCategoriesSchema

class DatasetEvaluationResponseSchema(BaseModel):
    dataset_version: str
    model_version: str
    language: str
    split: str
    evaluation_date: str
    total_samples_evaluated: int
    mean_cer: float
    mean_wer: float
    mean_char_accuracy: float
    mean_word_accuracy: float
    exact_word_match_rate: float
    mean_latency_ms: float
    aggregate_error_categories: ErrorCategoriesSchema
    samples: List[SampleEvaluationResult] = Field(default_factory=list)
