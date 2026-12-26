"""
Unicode Normalization Suite for Indic Scripts.
Implements NFC (Normalization Form C), Zero-Width Joiner (ZWJ/ZWNJ) handling,
and script-aware whitespace/punctuation normalization.
"""

import unicodedata
import re

def normalize_indic_text(text: str, mode: str = "nfc_strict") -> str:
    """
    Normalizes Indic script text according to specified rigor level.
    Modes:
      - 'raw': Untouched string.
      - 'nfc_strict': Unicode NFC normalization, collapses multiple whitespaces.
      - 'nfc_relaxed': NFC + strips punctuation and non-script symbols for relaxed evaluation.
    """
    if mode == "raw":
        return text

    # Canonical Decomposition followed by Canonical Composition (NFC)
    normalized = unicodedata.normalize("NFC", text)

    # Standardize whitespace (tabs, newlines, non-breaking space to standard space)
    normalized = re.sub(r"[\s\u00A0\u200B]+", " ", normalized).strip()

    if mode == "nfc_relaxed":
        # Remove standard ASCII and Indic punctuation (danda U+0964, double danda U+0965)
        # while keeping script letters, matras, viramas, and digits
        normalized = re.sub(r"[।॥.,!?;:\"'’‘“”()[\]{}<>\-_/\\|`~@#$%^&*+=]", "", normalized)
        normalized = re.sub(r"\s+", " ", normalized).strip()

    return normalized
