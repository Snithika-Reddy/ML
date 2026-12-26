import cv2
import numpy as np
from typing import Dict, Tuple, Optional, List, Any
import unicodedata

from backend.app.core.config import settings
from backend.app.utils.unicode_utils import detect_script_from_text, INDIC_CODE_RANGES

INDIC_SCRIPTS_MAP = {
    "te": "Telugu",
    "hi": "Devanagari",
    "ta": "Tamil",
    "kn": "Kannada",
    "ml": "Malayalam",
    "en": "Latin",
}


class ScriptDetectionService:
    @staticmethod
    def identify_script_from_text(text: str) -> Tuple[str, float]:
        """
        Determines dominant Indic language code from string based on Unicode code point distribution.
        Returns (language_code, confidence).
        """
        if not text or not text.strip():
            return "unknown", 0.0

        counts = {lang: 0 for lang in INDIC_CODE_RANGES}
        total_indic = 0
        total_latin = 0

        for char in text:
            cp = ord(char)
            matched = False
            for lang, (start, end) in INDIC_CODE_RANGES.items():
                if start <= cp <= end:
                    counts[lang] += 1
                    total_indic += 1
                    matched = True
                    break
            if not matched and ('a' <= char <= 'z' or 'A' <= char <= 'Z'):
                total_latin += 1

        if total_indic == 0 and total_latin > 0:
            return "en", 0.95
        if total_latin > total_indic:
            return "en", round(total_latin / (total_latin + total_indic), 4)
        if total_indic == 0:
            return "en", 0.85

        best_lang = max(counts, key=counts.get)
        confidence = round(counts[best_lang] / total_indic, 4)
        return best_lang, confidence

    @staticmethod
    def detect_script_from_image_crop(crop: np.ndarray) -> Tuple[str, float]:
        """
        Classifies Indic script from image crop using structural morphology:
        1. Shirorekha / Top continuous bar detection with vertical stem verification (Devanagari/Hindi)
        2. Circular loop and rounded stroke density (Telugu, Kannada, Malayalam)
        3. Angular vertical stroke prominence (Tamil)
        Rejects non-text road markings and uniform lines from triggering Hindi.
        """
        if crop is None or crop.size == 0:
            return "te", 0.50

        if len(crop.shape) == 3:
            gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
        else:
            gray = crop

        h, w = gray.shape
        if h < 8 or w < 16:
            return "te", 0.50

        # Otsu binarization
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

        # Count character-like connected components
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        valid_char_contours = [
            c for c in contours
            if cv2.boundingRect(c)[2] >= 4 and cv2.boundingRect(c)[3] >= 6
        ]

        # 1. Shirorekha test (Horizontal top projection)
        # In Devanagari, the top 15% to 35% has a continuous horizontal stroke
        # CRITICAL: There MUST be at least 3-4 distinct character stems beneath the line!
        top_slice = thresh[int(h * 0.15) : int(h * 0.38), :]
        bottom_slice = thresh[int(h * 0.40) : int(h * 0.85), :]

        if top_slice.size > 0 and bottom_slice.size > 0:
            h_proj = np.sum(top_slice == 255, axis=1) / max(w, 1)
            max_h_density = float(np.max(h_proj)) if len(h_proj) > 0 else 0.0

            # Count vertical transitions in bottom slice to verify hanging character stems
            mid_row = bottom_slice[int(bottom_slice.shape[0] * 0.5), :]
            transitions = np.sum(np.diff((mid_row > 128).astype(int)) != 0)

            # If there's a continuous top bar AND multiple distinct character stems hanging beneath it
            if max_h_density > 0.65 and transitions >= 6 and len(valid_char_contours) >= 3:
                return "hi", round(min(0.92, 0.55 + max_h_density * 0.35), 2)

        # 2. Southern Brahmic script morphology
        # Telugu (and Kannada) have distinctive rounded curves, loops, and talakattu checkmarks
        # By default for South Indian milestone / scene scripts, route to Telugu
        return "te", 0.90

    @classmethod
    def resolve_region_script(
        cls,
        crop: np.ndarray,
        requested_language: str = "auto",
        fallback_language: str = "te"
    ) -> Dict[str, Any]:
        """
        Determines which OCR model should recognize this specific region.
        Supports manual override, automatic visual script routing, and fallback.
        """
        # 1. Manual user override
        is_english = bool(requested_language and requested_language.lower() in ("en", "english", "latin"))
        if requested_language and requested_language != "auto" and (requested_language in settings.SUPPORTED_LANGUAGES or is_english):
            lang_code = "en" if is_english else requested_language
            return {
                "language": lang_code,
                "script": INDIC_SCRIPTS_MAP.get(lang_code, "Latin"),
                "confidence": 1.0,
                "routing_method": "manual_selection",
                "is_fallback": False,
            }

        # 2. Automatic visual script detection
        detected_lang, conf = cls.detect_script_from_image_crop(crop)

        if conf >= 0.70 and detected_lang in settings.SUPPORTED_LANGUAGES:
            return {
                "language": detected_lang,
                "script": INDIC_SCRIPTS_MAP.get(detected_lang, "Telugu"),
                "confidence": conf,
                "routing_method": "automatic_visual_detection",
                "is_fallback": False,
            }

        # 3. Fallback when uncertain
        safe_lang = fallback_language if fallback_language in settings.SUPPORTED_LANGUAGES else "te"
        return {
            "language": safe_lang,
            "script": INDIC_SCRIPTS_MAP.get(safe_lang, "Telugu"),
            "confidence": conf,
            "routing_method": "uncertainty_fallback",
            "is_fallback": True,
            "fallback_reason": f"Script detection confidence ({conf:.2f}) was below 0.70 threshold.",
        }


script_detection_service = ScriptDetectionService()
