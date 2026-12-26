from pydantic import BaseModel, Field
from typing import Dict, Any, Optional

class RuntimeInfo(BaseModel):
    python_version: str
    torch_version: str
    device: str
    device_name: str
    cuda_available: bool
    process_memory_mb: float

class LanguageInfo(BaseModel):
    name: str
    script: str
    code_range: str
    native_name: Optional[str] = None
    iso_639_1: Optional[str] = None

class HealthResponse(BaseModel):
    status: str
    app_name: str
    version: str
    description: str
    runtime: RuntimeInfo
    supported_languages: Dict[str, LanguageInfo]

class ErrorDetail(BaseModel):
    code: str
    message: str
    details: Optional[Dict[str, Any]] = None

class ErrorResponse(BaseModel):
    detail: str
    error: Optional[ErrorDetail] = None
