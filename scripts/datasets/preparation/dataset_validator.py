"""
INDICVISION AI — Dataset Validation & Quality Engine.
Performs 10-point rigorous audit on real and synthetic Indic OCR datasets:
1. Image openability (OpenCV & Pillow)
2. Transcription existence
3. Image-to-transcription alignment
4. Missing/invalid label detection
5. Exact & near-duplicate detection (SHA-256 + Perceptual dHash)
6. Language and script consistency
7. Dimension and aspect ratio profiling
8. Empty/unusable image detection (low variance, blank canvas)
9. Source and license metadata provenance
10. Data-quality report generation
"""

import os
import hashlib
from pathlib import Path
from typing import Dict, List, Tuple, Any, Optional, Set
from collections import defaultdict
from PIL import Image
import cv2
import numpy as np

from scripts.datasets.preparation.unicode_normalizer import UnicodeNormalizer


def compute_dhash(image: Image.Image, hash_size: int = 8) -> int:
    """
    Computes difference perceptual hash (dHash) for near-duplicate image detection.
    Resizes to (hash_size + 1, hash_size), converts to grayscale, and computes adjacent gradients.
    """
    resized = image.convert("L").resize((hash_size + 1, hash_size), Image.Resampling.BILINEAR)
    pixels = np.array(resized)
    # Compare adjacent pixels
    diff = pixels[:, 1:] > pixels[:, :-1]
    # Pack boolean array into integer
    decimal_val = 0
    for idx, bit in enumerate(diff.flatten()):
        if bit:
            decimal_val |= 1 << idx
    return decimal_val


def hamming_distance(hash1: int, hash2: int) -> int:
    """Computes bitwise Hamming distance between two perceptual hashes."""
    return bin(hash1 ^ hash2).count("1")


class DatasetValidator:
    """Audits samples against strict quality, alignment, and script standards."""

    def __init__(self, language: str):
        self.language = language
        self.exact_hashes: Dict[str, str] = {}  # sha256 -> sample_id
        self.perceptual_hashes: Dict[int, str] = {}  # dhash -> sample_id
        self.text_occurrences: Dict[str, List[str]] = defaultdict(list)

    def validate_sample(self, sample: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Runs the 10-point validation suite on a single sample dictionary.
        Returns (is_valid, list_of_error_reasons).
        """
        errors = []
        sample_id = sample.get("sample_id", "unknown")
        text = sample.get("text", "")
        img_path_str = sample.get("image_path", "")

        # 1. Image file exists and can be opened
        if not img_path_str or not Path(img_path_str).exists():
            return False, [f"Image file does not exist: {img_path_str}"]

        img_path = Path(img_path_str)

        try:
            pil_img = Image.open(img_path)
            pil_img.verify()  # Verifies file integrity
            # Reopen for pixel operations
            pil_img = Image.open(img_path)
        except Exception as e:
            errors.append(f"Pillow failed to open image: {e}")
            return False, errors

        cv_img = cv2.imread(str(img_path))
        if cv_img is None:
            errors.append("OpenCV failed to decode image")
            return False, errors

        # 2. Transcription annotations exist
        if not text or not str(text).strip():
            errors.append("Missing transcription label (empty or None)")

        norm_text = UnicodeNormalizer.normalize_text(str(text))

        # 3. Image-to-transcription alignment
        w, h = pil_img.size
        char_count = len(norm_text)
        if char_count > 0:
            # If line has 20 characters but image is only 15px wide, alignment is impossible
            if w < char_count * 2:
                errors.append(f"Image too narrow ({w}px) for text length ({char_count} chars)")

        # 4. Identify invalid labels (unprintable or purely punctuation)
        if norm_text and not any(ch.isalnum() for ch in norm_text):
            errors.append("Label contains no alphanumeric or Indic script characters")

        # 5. Language/script consistency
        is_consistent, ratio, invalid_chars = UnicodeNormalizer.validate_script_consistency(norm_text, self.language)
        if not is_consistent:
            errors.append(f"Script inconsistency ({ratio:.1%} target chars, invalid: {', '.join(invalid_chars[:3])})")

        # 6. Analyze image dimensions
        if w < 16 or h < 12:
            errors.append(f"Image dimensions too small ({w}x{h} px)")
        aspect = w / max(h, 1)
        if aspect > 45.0:
            errors.append(f"Unrealistic aspect ratio ({aspect:.1f})")

        # 7. Detect empty or unusable images (pixel variance check)
        variance = float(np.var(cv_img))
        if variance < 2.0:
            errors.append(f"Image appears empty/blank (pixel variance = {variance:.2f} < 2.0)")

        # 8. Record source dataset and license metadata
        if not sample.get("source_type"):
            errors.append("Missing source_type metadata ('real' or 'synthetic')")
        if not sample.get("license"):
            errors.append("Missing license metadata")

        # 9. Duplicate detection
        # Exact SHA-256
        with open(img_path, "rb") as f:
            file_hash = hashlib.sha256(f.read()).hexdigest()

        if file_hash in self.exact_hashes:
            dup_id = self.exact_hashes[file_hash]
            errors.append(f"Exact duplicate image of sample '{dup_id}'")
        else:
            self.exact_hashes[file_hash] = sample_id

        # Near-duplicate perceptual dHash
        try:
            d_hash = compute_dhash(pil_img)
            for existing_hash, existing_id in self.perceptual_hashes.items():
                if hamming_distance(d_hash, existing_hash) <= 1:
                    errors.append(f"Near-duplicate image visually identical to '{existing_id}'")
                    break
            self.perceptual_hashes[d_hash] = sample_id
        except Exception:
            pass

        self.text_occurrences[norm_text].append(sample_id)

        is_valid = len(errors) == 0
        return is_valid, errors

    def audit_dataset(self, samples: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Audits a full list of sample manifests and compiles data quality report."""
        valid_samples: List[Dict[str, Any]] = []
        invalid_samples: List[Dict[str, Any]] = []
        error_breakdown: Dict[str, int] = defaultdict(int)
        widths, heights, aspects = [], [], []

        for s in samples:
            is_valid, errors = self.validate_sample(s)
            if is_valid:
                valid_samples.append(s)
                w = s.get("width", 0)
                h = s.get("height", 0)
                if w and h:
                    widths.append(w)
                    heights.append(h)
                    aspects.append(w / h)
            else:
                invalid_samples.append({
                    "sample_id": s.get("sample_id", "unknown"),
                    "image_path": s.get("image_path", ""),
                    "text": s.get("text", ""),
                    "reasons": errors
                })
                for err in errors:
                    err_type = err.split(":")[0] if ":" in err else err
                    error_breakdown[err_type] += 1

        total = len(samples)
        valid_count = len(valid_samples)
        quality_score = (valid_count / total * 100.0) if total > 0 else 0.0

        report = {
            "language": self.language,
            "total_samples_audited": total,
            "valid_samples_count": valid_count,
            "invalid_samples_count": len(invalid_samples),
            "data_quality_score_pct": round(quality_score, 2),
            "rejection_reasons": dict(error_breakdown),
            "dimension_profile": {
                "mean_width": round(float(np.mean(widths)), 1) if widths else 0,
                "mean_height": round(float(np.mean(heights)), 1) if heights else 0,
                "mean_aspect_ratio": round(float(np.mean(aspects)), 2) if aspects else 0,
                "min_width": min(widths) if widths else 0,
                "max_width": max(widths) if widths else 0,
            },
            "valid_samples": valid_samples,
            "invalid_samples": invalid_samples,
        }

        print(f"[{self.language.upper()}] Audit completed: {valid_count}/{total} valid ({quality_score:.1f}% quality score).")
        return report
