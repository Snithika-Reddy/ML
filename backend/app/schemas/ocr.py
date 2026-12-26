from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Tuple


class DiagnosticsSchema(BaseModel):
    blur_laplacian_var: float
    blur_assessment: str
    contrast_score: float
    contrast_assessment: str
    estimated_skew_degrees: float
    estimated_avg_char_height_px: float
    resolution_assessment: str
    is_suitable_for_ocr: bool
    image_width_px: Optional[int] = None
    image_height_px: Optional[int] = None
    resolution_megapixels: Optional[float] = None
    brightness_mean: Optional[float] = None
    diagnostic_notice: Optional[str] = None
    warnings: List[str] = Field(default_factory=list)


class OCRBoundingBoxSchema(BaseModel):
    id: str
    box: List[float]  # [ymin, xmin, ymax, xmax] in 0.0..1.0
    text: str
    confidence: float
    script: str
    language: Optional[str] = None
    routing_method: Optional[str] = None
    reading_order_index: Optional[int] = None
    pixel_box: Optional[List[int]] = None
    char_confidences: List[float] = Field(default_factory=list)


class ExecutionTimeBreakdown(BaseModel):
    diagnostics_ms: float
    preprocessing_ms: Optional[float] = 0.0
    detection_ms: float
    recognition_ms: float
    total_ms: float


class OCRResponseSchema(BaseModel):
    job_id: str
    image_name: str
    source_filename: Optional[str] = None
    page_number: Optional[int] = None
    detected_language: str
    detected_script: str
    pipeline_mode: Optional[str] = "printed"
    model_identifier: Optional[str] = "CRNN (CNN + 2xBiLSTM + CTC)"
    model_version: Optional[str] = "1.0.0"
    model_checksum: Optional[str] = None
    diagnostics: DiagnosticsSchema
    regions: List[OCRBoundingBoxSchema]
    full_text: str
    average_confidence: float
    confidence_method: Optional[str] = "Peak softmax probability along CTC greedy emission path"
    warnings: List[str] = Field(default_factory=list)
    handwriting_disclaimer: Optional[str] = None
    has_ground_truth: bool = False
    ground_truth_notice: str = ""
    converted_text: Optional[str] = None
    target_language: Optional[str] = None
    char_matches: List[Dict[str, Any]] = Field(default_factory=list)
    word_matches: List[Dict[str, Any]] = Field(default_factory=list)
    char_mappings: List[Dict[str, Any]] = Field(default_factory=list)
    multi_translations: Dict[str, Dict[str, Any]] = Field(default_factory=dict)
    char_accuracy: Optional[float] = None
    word_accuracy: Optional[float] = None
    execution_time_ms: ExecutionTimeBreakdown


class BatchOCRResponseSchema(BaseModel):
    batch_id: str
    total_files: int
    successful_count: int
    failed_count: int
    results: List[OCRResponseSchema]


class PageOCRResultSchema(BaseModel):
    page_number: int
    full_text: str
    regions: List[OCRBoundingBoxSchema]
    average_confidence: float
    diagnostics: Optional[DiagnosticsSchema] = None
    is_scanned: Optional[bool] = False
    native_text: Optional[str] = ""
    status: Optional[str] = "completed"
    error: Optional[str] = None


class PDFOCRResponseSchema(BaseModel):
    job_id: str
    document_name: str
    total_pages: int
    pages: List[PageOCRResultSchema]
    full_document_text: str
    average_confidence: float
    total_execution_ms: float
    warnings: List[str] = Field(default_factory=list)
    handwriting_disclaimer: Optional[str] = None


class WebcamOCRRequest(BaseModel):
    image_base64: str
    language: str = "te"
    pipeline_mode: str = "printed"
