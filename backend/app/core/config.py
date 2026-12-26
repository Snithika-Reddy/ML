import os
from pathlib import Path
from typing import Dict, List, Set
from pydantic import BaseModel, Field

# Base directories
BASE_DIR = Path(__file__).resolve().parent.parent.parent
PROJECT_ROOT = BASE_DIR.parent
DATA_DIR = PROJECT_ROOT / "data"
CHECKPOINTS_DIR = BASE_DIR / "models" / "checkpoints"
VOCAB_DIR = BASE_DIR / "models" / "vocabularies"
UPLOAD_DIR = BASE_DIR / "data" / "uploads"
DB_DIR = BASE_DIR / "data" / "database"

class Settings(BaseModel):
    APP_NAME: str = os.getenv("APP_NAME", "INDICVISION AI")
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0-rc1")
    APP_ENV: str = os.getenv("APP_ENV", "development")
    API_PREFIX: str = "/api"

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "*"
    ]

    # File Upload Limits
    MAX_FILE_SIZE_MB: int = int(os.getenv("MAX_FILE_SIZE_MB", "25"))
    MAX_FILE_SIZE_BYTES: int = MAX_FILE_SIZE_MB * 1024 * 1024
    MAX_IMAGE_DIM: int = 4096
    ALLOWED_IMAGE_EXTENSIONS: Set[str] = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff", ".tif"}
    ALLOWED_DOCUMENT_EXTENSIONS: Set[str] = {".pdf"}
    ALLOWED_MIME_TYPES: Set[str] = {
        "image/jpeg",
        "image/png",
        "image/webp",
        "image/bmp",
        "image/tiff",
        "application/pdf",
        "application/octet-stream"
    }

    # Supported Indic Languages
    SUPPORTED_LANGUAGES: Dict[str, Dict[str, str]] = {
        "te": {
            "name": "Telugu",
            "script": "Telugu",
            "code_range": "0C00-0C7F",
            "native_name": "తెలుగు",
            "iso_639_1": "te"
        },
        "hi": {
            "name": "Hindi",
            "script": "Devanagari",
            "code_range": "0900-097F",
            "native_name": "हिन्दी",
            "iso_639_1": "hi"
        },
        "ta": {
            "name": "Tamil",
            "script": "Tamil",
            "code_range": "0B80-0BFF",
            "native_name": "தமிழ்",
            "iso_639_1": "ta"
        },
        "kn": {
            "name": "Kannada",
            "script": "Kannada",
            "code_range": "0C80-0CFF",
            "native_name": "ಕನ್ನಡ",
            "iso_639_1": "kn"
        },
        "ml": {
            "name": "Malayalam",
            "script": "Malayalam",
            "code_range": "0D00-0D7F",
            "native_name": "മലയാളം",
            "iso_639_1": "ml"
        },
    }

    # Device configuration
    DEVICE: str = os.getenv("DEVICE", "cpu")
    NUM_WORKERS: int = int(os.getenv("NUM_WORKERS", "2"))

    # Model Defaults
    DEFAULT_IMG_H: int = 32
    DEFAULT_IMG_W: int = 256
    DEFAULT_HIDDEN_SIZE: int = 256

    # Paths
    BASE_DIR: Path = BASE_DIR
    PROJECT_ROOT: Path = PROJECT_ROOT
    DATA_DIR: Path = DATA_DIR
    CHECKPOINTS_DIR: Path = CHECKPOINTS_DIR
    VOCAB_DIR: Path = VOCAB_DIR
    UPLOAD_DIR: Path = UPLOAD_DIR
    DB_DIR: Path = DB_DIR
    SQLITE_DB_PATH: Path = DB_DIR / "indicvision.db"

settings = Settings()

# Ensure required directories exist safely
os.makedirs(settings.CHECKPOINTS_DIR, exist_ok=True)
os.makedirs(settings.VOCAB_DIR, exist_ok=True)
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.DB_DIR, exist_ok=True)
os.makedirs(settings.DATA_DIR / "ground_truth", exist_ok=True)
os.makedirs(settings.DATA_DIR / "sample_images", exist_ok=True)
