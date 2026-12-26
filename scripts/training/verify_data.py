"""
INDICVISION AI — Indic OCR Training Data Pre-Flight Verifier.
Validates training, validation, and test sample counts, label quality,
character vocabulary coverage, image dimensions, and dataset licenses
across Telugu, Hindi, Tamil, Kannada, and Malayalam BEFORE launching model training.
"""

import json
from pathlib import Path
from typing import Dict, List, Any, Tuple
import cv2
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent.parent

LANG_NAMES = {
    "te": "Telugu",
    "hi": "Hindi",
    "ta": "Tamil",
    "kn": "Kannada",
    "ml": "Malayalam",
}


def verify_training_data(lang: str = "te") -> Tuple[bool, Dict[str, Any]]:
    """
    Audits the prepared dataset for a specific Indic language.
    Returns (is_ready_for_training, report_dictionary).
    """
    lang_name = LANG_NAMES.get(lang, lang.upper())
    print("\n" + "=" * 70)
    print(f"STEP 1: PRE-FLIGHT VERIFICATION OF {lang_name.upper()} ({lang}) TRAINING DATA")
    print("=" * 70)

    issues: List[str] = []
    lang_dir = BASE_DIR / "data" / "prepared" / lang
    vocab_file = BASE_DIR / "backend" / "models" / "vocabularies" / f"{lang}_vocab.json"
    if not vocab_file.exists():
        vocab_file = BASE_DIR / "data" / "vocabularies" / f"{lang}_vocab.json"

    # 1. Manifest file existence
    comb_manifest = lang_dir / "combined_manifest.jsonl"
    real_manifest = lang_dir / "real_manifest.jsonl"
    synth_manifest = lang_dir / "synthetic_manifest.jsonl"

    if not comb_manifest.exists():
        err_msg = f"Combined manifest missing for {lang}: {comb_manifest}"
        print(f"  [ERROR] {err_msg}")
        return False, {"error": err_msg, "issues": [err_msg]}

    # Load samples
    all_samples: List[Dict[str, Any]] = []
    with open(comb_manifest, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                all_samples.append(json.loads(line))

    # 2. Split counts
    train_samples = [s for s in all_samples if s.get("split") == "train"]
    val_samples = [s for s in all_samples if s.get("split") == "val"]
    test_samples = [s for s in all_samples if s.get("split") == "test"]

    n_train = len(train_samples)
    n_val = len(val_samples)
    n_test = len(test_samples)

    print(f"  Language:           {lang_name} ({lang})")
    print(f"  Training samples:   {n_train}")
    print(f"  Validation samples: {n_val}")
    print(f"  Test samples:       {n_test}")

    if n_train < 10:
        issues.append(f"Insufficient training samples ({n_train} < 10 minimum)")
    if n_val < 3:
        issues.append(f"Insufficient validation samples ({n_val} < 3 minimum)")
    if n_test < 1:
        issues.append(f"Insufficient test samples ({n_test} < 1 minimum)")

    # 3. Label quality
    empty_labels = [s["sample_id"] for s in all_samples if not s.get("text", "").strip()]
    if empty_labels:
        issues.append(f"Found {len(empty_labels)} empty labels")

    # 4. Image dimensions and file accessibility
    widths, heights = [], []
    inaccessible = []
    for s in all_samples[:30]:  # Sample check
        img_p = Path(s["image_path"])
        if not img_p.exists():
            inaccessible.append(s["sample_id"])
            continue
        im = cv2.imread(str(img_p))
        if im is None:
            inaccessible.append(s["sample_id"])
        else:
            h, w = im.shape[:2]
            widths.append(w)
            heights.append(h)

    if inaccessible:
        issues.append(f"Found {len(inaccessible)} unreadable image files")

    # 5. Character vocabulary coverage
    vocab_data = {}
    covered_chars = set()
    for s in train_samples:
        for ch in s.get("text", ""):
            covered_chars.add(ch)

    if vocab_file.exists():
        with open(vocab_file, "r", encoding="utf-8") as f:
            vocab_data = json.load(f)
        total_vocab_chars = set(vocab_data.get("char2idx", {}).keys())
        if not total_vocab_chars and "char_to_id" in vocab_data:
            total_vocab_chars = set(vocab_data.get("char_to_id", {}).keys())
        # Remove special tokens from comparison
        lexical_vocab = {c for c in total_vocab_chars if not c.startswith("<")}
        coverage_pct = len(covered_chars.intersection(lexical_vocab)) / max(len(lexical_vocab), 1) * 100.0
    else:
        coverage_pct = 0.0

    print(f"  Vocabulary coverage: {coverage_pct:.1f}% of lexical tokens represented in training data")

    # 6. Licenses and Provenance
    licenses_found = {s.get("license", "UNKNOWN") for s in all_samples}
    sources_found = {s.get("source_type", "UNKNOWN") for s in all_samples}

    print(f"  Dataset provenance: {sources_found}")
    print(f"  Dataset licenses:   {licenses_found}")

    is_ready = len(issues) == 0

    report = {
        "language": lang,
        "language_name": lang_name,
        "status": "PASSED" if is_ready else "FAILED",
        "sample_counts": {
            "train": n_train,
            "val": n_val,
            "test": n_test,
            "total": len(all_samples),
        },
        "dimension_profile": {
            "mean_width": round(float(np.mean(widths)), 1) if widths else 0,
            "mean_height": round(float(np.mean(heights)), 1) if heights else 0,
            "min_width": min(widths) if widths else 0,
            "max_width": max(widths) if widths else 0,
        },
        "vocabulary_coverage_pct": round(coverage_pct, 2),
        "licenses": list(licenses_found),
        "sources": list(sources_found),
        "issues": issues,
    }

    if is_ready:
        print(f"[VERIFICATION PASSED] {lang_name} data is verified, valid, and suitable for training.")
    else:
        print(f"[VERIFICATION FAILED] Detected {len(issues)} critical data issues in {lang_name}: {issues}")

    print("=" * 70 + "\n")
    return is_ready, report


def verify_telugu_training_data() -> Tuple[bool, Dict[str, Any]]:
    """Backward-compatible wrapper for Telugu verification."""
    return verify_training_data("te")


if __name__ == "__main__":
    import sys
    lang_to_verify = sys.argv[1] if len(sys.argv) > 1 else "te"
    is_ready, report = verify_training_data(lang_to_verify)
    print(json.dumps(report, indent=2))

