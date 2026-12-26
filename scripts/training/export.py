"""
INDICVISION AI — Model Exporter & Registry Synchronizer.
Exports trained PyTorch checkpoints to the backend model registry,
computes SHA-256 checksums, registers metadata in SQLite, and
verifies live end-to-end inference via OCRService.
"""

import os
import sys
import json
import shutil
import hashlib
from pathlib import Path
from typing import Dict, List, Any, Optional
import cv2
import torch

# Ensure project root in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.core.config import settings
from backend.app.database.repository import repo
from backend.app.database.db import init_db
from backend.app.utils.security import calculate_file_checksum
from backend.app.services.ocr_service import OCRService
from backend.app.services.model_registry import model_registry_service

LANG_META: Dict[str, Dict[str, str]] = {
    "te": {"name": "Telugu", "script": "Telugu"},
    "hi": {"name": "Hindi", "script": "Devanagari"},
    "ta": {"name": "Tamil", "script": "Tamil"},
    "kn": {"name": "Kannada", "script": "Kannada"},
    "ml": {"name": "Malayalam", "script": "Malayalam"},
}


def export_model_to_registry(
    src_checkpoint_path: Path,
    architecture_name: str,
    eval_metrics: Dict[str, Any],
    training_history: List[Dict[str, Any]],
    training_config: Dict[str, Any],
    version: str = "1.0.0",
    lang: str = "te",
) -> Dict[str, Any]:
    """
    Saves best checkpoint, config.json, evaluation.json, and syncs SQLite database for any supported language.
    """
    registry_ckpt_dir = settings.CHECKPOINTS_DIR / lang
    registry_ckpt_dir.mkdir(parents=True, exist_ok=True)
    target_ckpt = registry_ckpt_dir / "model.pt"
    target_config = registry_ckpt_dir / "config.json"
    target_eval = registry_ckpt_dir / "evaluation.json"
    target_history = registry_ckpt_dir / "training_history.json"

    # 1. Copy weights
    shutil.copy2(src_checkpoint_path, target_ckpt)
    checksum = calculate_file_checksum(target_ckpt)
    file_size_mb = round(os.path.getsize(target_ckpt) / (1024 * 1024), 2)

    # 2. Save config.json
    meta = LANG_META.get(lang, {"name": lang.upper(), "script": lang.upper()})
    config_data = {
        "language": lang,
        "language_name": meta["name"],
        "script": meta["script"],
        "architecture": architecture_name,
        "version": version,
        "epochs": len(training_history),
        "learning_rate": training_config.get("lr", 1e-3),
        "batch_size": training_config.get("batch_size", 16),
        "dataset_mode": training_config.get("dataset_mode", "combined"),
        "best_val_cer": eval_metrics.get("cer", 1.0),
        "device": training_config.get("device", "cpu"),
        "checkpoint_file": "model.pt",
        "checkpoint_sha256": checksum,
    }
    with open(target_config, "w", encoding="utf-8") as f:
        json.dump(config_data, f, indent=2)

    # 3. Save evaluation.json
    with open(target_eval, "w", encoding="utf-8") as f:
        json.dump(eval_metrics, f, indent=2, ensure_ascii=False)

    # 4. Save training history
    with open(target_history, "w", encoding="utf-8") as f:
        json.dump(training_history, f, indent=2)

    # 5. Update SQLite Database
    try:
        init_db()
        repo.upsert_model_version(
            language=lang,
            architecture=architecture_name,
            version=version,
            checkpoint_path=str(target_ckpt),
            checkpoint_exists=True,
            checksum=checksum,
            status="ready",
            metrics=eval_metrics,
        )
        print(f"[Model Registry] Successfully registered {meta['name']} model in SQLite database.")
    except Exception as e:
        print(f"[Warning] Failed updating SQLite model registry for {lang}: {e}")

    # Invalidate model cache in backend so it reloads the new checkpoint
    if lang in model_registry_service._loaded_models:
        del model_registry_service._loaded_models[lang]

    print(f"[Export OK] {meta['name']} checkpoint exported to {target_ckpt} ({file_size_mb} MB, SHA-256: {checksum[:12]}...)")

    return {
        "status": "EXPORTED",
        "language": lang,
        "checkpoint_path": str(target_ckpt),
        "checksum": checksum,
        "file_size_mb": file_size_mb,
        "config_path": str(target_config),
        "eval_path": str(target_eval),
    }


def verify_live_backend_inference(lang: str = "te") -> Dict[str, Any]:
    """
    Tests live inference using the backend OCRService on a genuine language test image.
    Verifies that the saved checkpoint loads and returns predictions.
    """
    test_img_path = PROJECT_ROOT / "data" / "ground_truth" / lang / "images" / f"{lang}_01.png"
    if not test_img_path.exists():
        # Fallback to sample_images
        test_img_path = PROJECT_ROOT / "data" / "sample_images" / f"{lang}_{lang}_01.png"

    if not test_img_path.exists():
        return {"error": f"Test image for {lang} not found at {test_img_path}"}

    img = cv2.imread(str(test_img_path))
    if img is None:
        return {"error": f"Failed to decode test image for {lang}"}

    meta = LANG_META.get(lang, {"name": lang.upper()})
    print(f"\n--- Running Live Backend Inference Test on {meta['name']} ({test_img_path.name}) ---")
    result = OCRService.recognize_image(
        img=img,
        filename=test_img_path.name,
        language=lang,
        pipeline_mode="printed",
        file_size_bytes=test_img_path.stat().st_size,
    )

    raw_text = result.get('full_text', '')
    try:
        print(f"  Recognized text: '{raw_text}'")
    except UnicodeEncodeError:
        print(f"  Recognized text (escaped): '{raw_text.encode('ascii', 'backslashreplace').decode('ascii')}'")
    print(f"  Confidence:      {result.get('average_confidence', 0.0):.2%}")
    print(f"  Latency:         {result.get('execution_time_ms', {}).get('total_ms', 0.0)} ms")

    return result
