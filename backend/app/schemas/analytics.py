from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

# 1. Real vs Synthetic Data Comparison
class ExperimentMetricEntry(BaseModel):
    experiment_id: str
    label: str
    architecture: str
    train_samples: int
    val_samples: int
    test_samples: int
    epochs: int
    training_time_seconds: float
    final_train_loss: float
    final_val_loss: float
    val_cer: float
    test_cer: float
    test_wer: float
    char_accuracy: float
    word_accuracy: float
    difficult_char_accuracy: float
    matra_accuracy: float
    conjunct_accuracy: float
    is_winner: bool = False
    selection_notes: str

class RealVsSyntheticResponse(BaseModel):
    language: str
    independent_test_set: str
    comparable_conditions: str
    experiments: List[ExperimentMetricEntry]
    history_curves: Dict[str, List[Dict[str, Any]]]
    selection_verdict: str
    disclaimer: str

# 2. Robustness Stress Sweep
class RobustnessConditionResult(BaseModel):
    distortion_type: str
    parameters: Dict[str, Any]
    description: str
    cer: float
    wer: float
    char_accuracy: float
    confidence: float
    latency_ms: float
    degradation_delta_cer: float
    resilience_score: float

class RobustnessSweepResponse(BaseModel):
    language: str
    sample_id: str
    clean_sample_text: str
    clean_metrics: Dict[str, Any]
    conditions: List[RobustnessConditionResult]
    mean_resilience_score: float
    disclaimer: str

# 3. Difficulty-Aware Linguistic Subsets
class DifficultySubsetEntry(BaseModel):
    tier_id: str
    tier_name: str
    classification_rule: str
    word_count: int
    sample_words: List[str]
    cer: float
    wer: float
    char_accuracy: float
    word_accuracy: float
    recovery_rate: float

class DifficultyAwareResponse(BaseModel):
    language: str
    script: str
    dataset_split: str
    total_words_evaluated: int
    subsets: List[DifficultySubsetEntry]
    linguistic_rules_reference: str

# 4. Model Architecture Comparison
class ModelArchitectureEntry(BaseModel):
    model_id: str
    architecture: str
    family: str
    training_config: Dict[str, Any]
    dataset_version: str
    checkpoint_status: str  # 'ready', 'evaluated', 'pending'
    checkpoint_path: Optional[str] = None
    checkpoint_checksum: Optional[str] = None
    cer: Optional[float] = None
    wer: Optional[float] = None
    char_accuracy: Optional[float] = None
    word_accuracy: Optional[float] = None
    inference_latency_ms: Optional[float] = None
    model_size_mb: Optional[float] = None
    param_count: Optional[int] = None
    hardware_used: str
    compatibility_note: str

class ModelComparisonResponse(BaseModel):
    test_dataset_version: str
    hardware_used: str
    models: List[ModelArchitectureEntry]
    comparison_disclaimer: str

# 5. Language Leaderboard
class LeaderboardEntry(BaseModel):
    language_code: str
    language_name: str
    script: str
    architecture: str
    model_readiness: str
    evaluation_status: str  # 'evaluated' or 'pending'
    evaluation_samples_count: int
    test_cer: Optional[float] = None
    test_wer: Optional[float] = None
    char_accuracy: Optional[float] = None
    word_accuracy: Optional[float] = None
    difficult_char_accuracy: Optional[float] = None
    mean_latency_ms: Optional[float] = None
    model_size_mb: Optional[float] = None
    rank: Optional[int] = None
    status_badge: str

class LanguageLeaderboardResponse(BaseModel):
    evaluation_date: str
    hardware_environment: str
    total_languages: int = 5
    evaluated_count: int
    leaderboard: List[LeaderboardEntry]
    policy_note: str

# 6. Dataset Analytics
class DatasetAnalyticsResponse(BaseModel):
    languages_summary: Dict[str, Any]
    tasks_distribution: Dict[str, int]
    global_split_counts: Dict[str, int]
    real_vs_synthetic_counts: Dict[str, int]
    invalid_samples: List[Dict[str, Any]]
    rare_characters: Dict[str, List[Dict[str, Any]]]
    character_frequencies: Dict[str, Dict[str, int]]
    provenance_sources: List[Dict[str, Any]]
    license_metadata: Dict[str, str]

# 7. Comprehensive Performance Dashboard
class PerformanceDashboardResponse(BaseModel):
    leaderboard: List[LeaderboardEntry]
    real_vs_synthetic: RealVsSyntheticResponse
    experiments_history: Dict[str, Any]
    robustness_summary: Dict[str, Any]
    dataset_summary: Dict[str, Any]
    model_size_comparison: List[Dict[str, Any]]
