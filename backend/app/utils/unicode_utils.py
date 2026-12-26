import unicodedata
import re
from typing import Dict, Tuple

INDIC_CODE_RANGES: Dict[str, Tuple[int, int]] = {
    "te": (0x0C00, 0x0C7F),  # Telugu
    "hi": (0x0900, 0x097F),  # Devanagari (Hindi)
    "ta": (0x0B80, 0x0BFF),  # Tamil
    "kn": (0x0C80, 0x0CFF),  # Kannada
    "ml": (0x0D00, 0x0D7F),  # Malayalam
}

def normalize_text(text: str, mode: str = "nfc_strict") -> str:
    """
    Normalizes string according to NFC / relaxed mode.
    """
    if not text or mode == "raw":
        return text or ""

    normalized = unicodedata.normalize("NFC", text)
    # Standardize all whitespaces
    normalized = re.sub(r"[\s\u00A0\u200B]+", " ", normalized).strip()

    if mode == "nfc_relaxed":
        # Remove punctuation while preserving Indic letters, matras, viramas, and digits
        normalized = re.sub(r"[।॥.,!?;:\"'’‘“”()[\]{}<>\-_/\\|`~@#$%^&*+=]", "", normalized)
        normalized = re.sub(r"\s+", " ", normalized).strip()

    return normalized

def detect_script_from_text(text: str) -> str:
    """
    Detects the dominant script in the input text by counting characters in Unicode blocks.
    Returns language code ('te', 'hi', 'ta', 'kn', 'ml', 'en') or 'unknown'.
    """
    if not text:
        return "unknown"

    counts = {lang: 0 for lang in INDIC_CODE_RANGES}
    latin_count = 0
    for char in text:
        cp = ord(char)
        matched = False
        for lang, (start, end) in INDIC_CODE_RANGES.items():
            if start <= cp <= end:
                counts[lang] += 1
                matched = True
                break
        if not matched and ('a' <= char <= 'z' or 'A' <= char <= 'Z'):
            latin_count += 1

    best_lang, max_count = max(counts.items(), key=lambda item: item[1])
    if max_count > 0 and max_count >= latin_count:
        return best_lang
    if latin_count > 0:
        return "en"
    return "unknown"
