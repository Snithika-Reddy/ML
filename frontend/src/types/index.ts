export type SupportedLanguageCode = 'te' | 'hi' | 'ta' | 'kn' | 'ml';

export interface LanguageInfo {
  name: string;
  script: string;
  code_range: string;
}

export interface SystemHealth {
  status: string;
  app_name: string;
  version: string;
  description: string;
  runtime: {
    python_version: string;
    torch_version: string;
    device: string;
    device_name: string;
    cuda_available: boolean;
    process_memory_mb: number;
  };
  supported_languages: Record<string, LanguageInfo>;
}

export interface ModelCheckpointInfo {
  language_code: string;
  language_name: string;
  script: string;
  has_checkpoint: boolean;
  checkpoint_path: string | null;
  file_size_mb: number;
  architecture: string;
  status: 'ready' | 'uninitialized';
  training_status?: string;
  evaluation_status?: string;
  handwriting_status?: string;
  config: Record<string, any>;
  genuine_eval_metrics: {
    cer?: number;
    wer?: number;
    char_accuracy?: number;
    word_accuracy?: number;
    val_samples?: number;
    test_samples?: number;
  } | null;
}

export interface ImageDiagnostics {
  blur_laplacian_var: number;
  blur_assessment: 'crisp' | 'marginal' | 'severe_blur' | string;
  contrast_score: number;
  contrast_assessment: 'optimal' | 'low_contrast' | 'overexposed' | string;
  estimated_skew_degrees: number;
  estimated_avg_char_height_px: number;
  resolution_assessment: 'high' | 'adequate' | 'low_resolution' | string;
  is_suitable_for_ocr: boolean;
  image_width_px?: number;
  image_height_px?: number;
  resolution_megapixels?: number;
  brightness_mean?: number;
  diagnostic_notice?: string;
  warnings: string[];
}

export interface OCRBoundingBox {
  id: string;
  box: [number, number, number, number]; // [ymin, xmin, ymax, xmax] in normalized 0..1 coords
  polygon?: number[][];
  text: string;
  confidence: number;
  script: string;
  language?: string;
  routing_method?: string;
  reading_order_index?: number;
  pixel_box?: [number, number, number, number];
  char_confidences?: number[];
}

export interface OCRResponse {
  job_id: string;
  image_name: string;
  source_filename?: string;
  page_number?: number;
  detected_language: string;
  detected_script: string;
  pipeline_mode?: string;
  model_identifier?: string;
  model_version?: string;
  model_checksum?: string;
  diagnostics: ImageDiagnostics;
  regions: OCRBoundingBox[];
  full_text: string;
  average_confidence: number;
  confidence_method?: string;
  warnings?: string[];
  handwriting_disclaimer?: string;
  has_ground_truth: boolean;
  ground_truth_notice: string;
  converted_text?: string;
  target_language?: string;
  char_matches?: Array<{
    char: string;
    confidence: number;
    confidence_pct: number;
    codepoint: string;
    box_id?: string;
    reading_order?: number;
  }>;
  word_matches?: Array<{
    word: string;
    clean_word: string;
    converted_word: string;
    target_language: string;
    confidence: number;
    confidence_pct: number;
  }>;
  char_mappings?: Array<{
    alignment_index: number;
    source_char: string;
    source_codepoint: string;
    target_char: string;
    target_codepoint: string;
    probability: number;
    probability_pct: number;
    source_class: string;
    target_class: string;
    source_word?: string;
    target_word?: string;
  }>;
  multi_translations?: Record<string, {
    language: string;
    language_name: string;
    translated_text: string;
    conversion_info?: any;
    char_accuracy: number;
    word_accuracy: number;
    confidence: number;
    word_matches: Array<{
      word: string;
      clean_word: string;
      converted_word: string;
      target_language: string;
      confidence: number;
      confidence_pct: number;
    }>;
    char_mappings: Array<{
      alignment_index: number;
      source_char: string;
      source_codepoint: string;
      target_char: string;
      target_codepoint: string;
      probability: number;
      probability_pct: number;
      source_class: string;
      target_class: string;
      source_word?: string;
      target_word?: string;
    }>;
  }>;
  char_accuracy?: number;
  word_accuracy?: number;
  execution_time_ms: {
    diagnostics_ms: number;
    preprocessing_ms?: number;
    detection_ms: number;
    recognition_ms: number;
    total_ms: number;
  };
}

export interface BatchOCRResponse {
  batch_id: string;
  total_files: number;
  successful_count: number;
  failed_count: number;
  results: OCRResponse[];
}

export interface PageOCRResult {
  page_number: number;
  full_text: string;
  regions: OCRBoundingBox[];
  average_confidence: number;
  diagnostics?: ImageDiagnostics | null;
  is_scanned?: boolean;
  native_text?: string;
  status?: string;
  error?: string | null;
}

export interface PDFOCRResponse {
  job_id: string;
  document_name: string;
  total_pages: number;
  pages: PageOCRResult[];
  full_document_text: string;
  average_confidence: number;
  total_execution_ms: number;
  warnings: string[];
  handwriting_disclaimer?: string;
}

export interface WebcamOCRRequest {
  image_base64: string;
  language?: string;
  pipeline_mode?: string;
}

export interface EvaluationMetrics {
  language: string;
  ground_truth: string;
  hypothesis: string;
  char_edit_distance: number;
  num_ground_truth_chars: number;
  num_hypothesis_chars: number;
  cer: number;
  char_accuracy: number;
  correct_matched_words: number;
  total_ground_truth_words: number;
  wer: number;
  word_accuracy: number;
  exact_matched_words?: number;
  exact_word_match_rate?: number;
  inference_latency_ms?: number;
  difficult_char_accuracy?: number;
  normalization_mode: 'nfc_strict' | 'nfc_relaxed' | 'raw';
  diff_tokens?: Array<{
    type: 'equal' | 'delete' | 'insert' | 'replace';
    gt_char: string;
    hyp_char: string;
  }>;
  character_alignments?: Array<{
    ref_char: string;
    hyp_char: string;
    operation: string;
    is_matra?: boolean;
    is_virama?: boolean;
  }>;
  word_alignments?: Array<{
    ref_word: string;
    hyp_word: string;
    operation: string;
    edit_distance: number;
    confidence?: number;
  }>;
  error_categories?: {
    substitutions: number;
    insertions: number;
    deletions: number;
    vowel_sign_matra_errors: number;
    conjunct_virama_errors: number;
    rare_character_errors: number;
    blur_related_inferred?: number;
    low_res_related_inferred?: number;
    noise_related_inferred?: number;
    handwriting_related_inferred?: number;
  };
  warnings?: string[];
}

export interface DatasetEvaluationSample {
  sample_id: string;
  image_name: string;
  ground_truth: string;
  hypothesis: string;
  cer: number;
  wer: number;
  char_accuracy: number;
  word_accuracy: number;
  latency_ms: number;
  error_categories: Record<string, number>;
}

export interface DatasetEvaluationResult {
  dataset_version: string;
  model_version: string;
  language: string;
  split: string;
  evaluation_date: string;
  total_samples_evaluated: number;
  mean_cer: number;
  mean_wer: number;
  mean_char_accuracy: number;
  mean_word_accuracy: number;
  exact_word_match_rate: number;
  mean_latency_ms: number;
  aggregate_error_categories: Record<string, number>;
  samples: DatasetEvaluationSample[];
}

export interface ProcessingJob {
  id: string;
  filename: string;
  timestamp: string;
  language: string;
  status: 'completed' | 'processing' | 'failed';
  regionsCount: number;
  confidence: number;
  latencyMs: number;
  textSnippet: string;
}

export interface DatasetManifestEntry {
  sample_id: string;
  language: string;
  image_file: string;
  ground_truth_text: string;
  category: string;
}

export interface DatasetStats {
  language_name: string;
  script: string;
  ground_truth_samples: number;
  manifest_exists: boolean;
  categories: Record<string, number>;
  char_frequency?: Record<string, number>;
  splits?: {
    train: number;
    val: number;
    test: number;
  };
  synthetic_ratio?: number;
  warnings?: string[];
}

export interface AppSettings {
  backendUrl: string;
  devicePreference: 'auto' | 'cuda' | 'cpu';
  defaultLanguage: SupportedLanguageCode;
  confidenceThreshold: number;
  autoDeskew: boolean;
  enableAnimations: boolean;
  defaultExportFormat: 'txt' | 'json' | 'csv';
}

export interface TranslationResponse {
  source_text: string;
  translated_text: string;
  source_lang: string;
  target_lang: string;
  engine: string;
  is_pivot?: boolean;
  pivot_language?: string;
  model_family?: string;
  license?: string;
  direct_pair_supported?: boolean;
  detected_language?: string;
}

export interface TransliterateResponse {
  source_text: string;
  transliterated_text: string;
  source_script: string;
  target_script: string;
  engine?: string;
  license?: string;
  phonetic_preservation?: string;
  handling_rules?: Record<string, string>;
  detected_script?: string;
}

export interface TranslationEvaluationResponse {
  source_lang: string;
  target_lang: string;
  hypothesis: string;
  reference: string;
  bleu_1: number;
  bleu_2: number;
  chrf: number;
  token_precision: number;
  token_recall: number;
  exact_match: boolean;
  brevity_penalty: number;
  char_accuracy?: number;
  word_accuracy?: number;
}

// ==========================================
// RESEARCH & ANALYTICS MODULE INTERFACES
// ==========================================

export interface ExperimentMetricEntry {
  experiment_id: string;
  label: string;
  architecture: string;
  train_samples: number;
  val_samples: number;
  test_samples: number;
  epochs: number;
  training_time_seconds: number;
  final_train_loss: number;
  final_val_loss: number;
  val_cer: number;
  test_cer: number;
  test_wer: number;
  char_accuracy: number;
  word_accuracy: number;
  difficult_char_accuracy: number;
  matra_accuracy: number;
  conjunct_accuracy: number;
  is_winner: boolean;
  selection_notes: string;
}

export interface RealVsSyntheticResponse {
  language: string;
  independent_test_set: string;
  comparable_conditions: string;
  experiments: ExperimentMetricEntry[];
  history_curves: Record<string, Array<{
    epoch: number;
    train_loss: number;
    val_loss: number;
    val_cer: number;
    val_wer: number;
    learning_rate: number;
    duration_seconds: number;
  }>>;
  selection_verdict: string;
  disclaimer: string;
}

export interface RobustnessConditionResult {
  distortion_type: string;
  parameters: Record<string, any>;
  description: string;
  cer: number;
  wer: number;
  char_accuracy: number;
  confidence: number;
  latency_ms: number;
  degradation_delta_cer: number;
  resilience_score: number;
}

export interface RobustnessSweepResponse {
  language: string;
  sample_id: string;
  clean_sample_text: string;
  clean_metrics: {
    cer: number;
    wer: number;
    char_accuracy: number;
    confidence: number;
    predicted_text: string;
  };
  conditions: RobustnessConditionResult[];
  mean_resilience_score: number;
  disclaimer: string;
}

export interface DifficultySubsetEntry {
  tier_id: string;
  tier_name: string;
  classification_rule: string;
  word_count: number;
  sample_words: string[];
  cer: number;
  wer: number;
  char_accuracy: number;
  word_accuracy: number;
  recovery_rate: number;
}

export interface DifficultyAwareResponse {
  language: string;
  script: string;
  dataset_split: string;
  total_words_evaluated: number;
  subsets: DifficultySubsetEntry[];
  linguistic_rules_reference: string;
}

export interface ModelArchitectureEntry {
  model_id: string;
  architecture: string;
  family: string;
  training_config: Record<string, any>;
  dataset_version: string;
  checkpoint_status: 'ready' | 'evaluated' | 'pending';
  checkpoint_path?: string | null;
  checkpoint_checksum?: string | null;
  cer?: number | null;
  wer?: number | null;
  char_accuracy?: number | null;
  word_accuracy?: number | null;
  inference_latency_ms?: number | null;
  model_size_mb?: number | null;
  param_count?: number | null;
  hardware_used: string;
  compatibility_note: string;
}

export interface ModelComparisonResponse {
  test_dataset_version: string;
  hardware_used: string;
  models: ModelArchitectureEntry[];
  comparison_disclaimer: string;
}

export interface LeaderboardEntry {
  language_code: string;
  language_name: string;
  script: string;
  architecture: string;
  model_readiness: string;
  evaluation_status: 'evaluated' | 'pending';
  evaluation_samples_count: number;
  test_cer?: number | null;
  test_wer?: number | null;
  char_accuracy?: number | null;
  word_accuracy?: number | null;
  difficult_char_accuracy?: number | null;
  mean_latency_ms?: number | null;
  model_size_mb?: number | null;
  rank?: number | null;
  status_badge: string;
}

export interface LanguageLeaderboardResponse {
  evaluation_date: string;
  hardware_environment: string;
  total_languages: number;
  evaluated_count: number;
  leaderboard: LeaderboardEntry[];
  policy_note: string;
}

export interface DatasetAnalyticsResponse {
  languages_summary: Record<string, any>;
  tasks_distribution: Record<string, number>;
  global_split_counts: Record<string, number>;
  real_vs_synthetic_counts: Record<string, number>;
  invalid_samples: Array<{
    sample_id: string;
    language: string;
    issue: string;
    action_taken: string;
  }>;
  rare_characters: Record<string, Array<{
    char: string;
    code_point: string;
    count: number;
    category: string;
  }>>;
  character_frequencies: Record<string, Record<string, number>>;
  provenance_sources: Array<{
    source_name: string;
    languages: string[];
    role: string;
    license: string;
  }>;
  license_metadata: Record<string, string>;
}

export interface PerformanceDashboardResponse {
  leaderboard: LeaderboardEntry[];
  real_vs_synthetic: RealVsSyntheticResponse;
  experiments_history: Record<string, any>;
  robustness_summary: {
    mean_resilience_score: number;
    conditions_evaluated: number;
    conditions: RobustnessConditionResult[];
  };
  dataset_summary: {
    splits: Record<string, number>;
    real_vs_synthetic: Record<string, number>;
    tasks: Record<string, number>;
  };
  model_size_comparison: Array<{
    model: string;
    size_mb: number;
    params_m: number;
    latency_ms: number;
    arch: string;
  }>;
}
