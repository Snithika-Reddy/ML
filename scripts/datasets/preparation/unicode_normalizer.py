"""
INDICVISION AI — Unicode Normalizer & Script Processor.
Handles Unicode NFC normalization, matra/vowel sign preservation,
conjunct/halant retention, and script boundary verification across Indic scripts:
Telugu, Hindi (Devanagari), Tamil, Kannada, and Malayalam.
"""

import unicodedata
import re
from typing import Dict, Tuple, List, Set

# Script Unicode boundaries (Hexadecimal code point ranges)
SCRIPT_RANGES: Dict[str, Tuple[int, int, str]] = {
    "te": (0x0C00, 0x0C7F, "Telugu"),
    "hi": (0x0900, 0x097F, "Devanagari"),
    "ta": (0x0B80, 0x0BFF, "Tamil"),
    "kn": (0x0C80, 0x0CFF, "Kannada"),
    "ml": (0x0D00, 0x0D7F, "Malayalam"),
}

# Indic punctuation and digits
INDIC_PUNCTUATION = {"\u0964", "\u0965", ".", ",", "?", "!", "-", ":", ";", "(", ")", '"', "'"}

# Critical combining signs that MUST be preserved for grammatical accuracy
SCRIPT_SIGNS: Dict[str, Dict[str, Set[str]]] = {
    "te": {
        "virama": {"\u0C4D"},
        "anusvara": {"\u0C02"},
        "visarga": {"\u0C03"},
        "vowel_signs": {chr(c) for c in range(0x0C3E, 0x0C4D)},
    },
    "hi": {
        "virama": {"\u094D"},
        "anusvara": {"\u0902"},
        "visarga": {"\u0903"},
        "nukta": {"\u093C"},
        "vowel_signs": {chr(c) for c in range(0x093E, 0x094D)},
    },
    "ta": {
        "virama": {"\u0BCD"},
        "aytham": {"\u0B82"},
        "vowel_signs": {chr(c) for c in range(0x0BBE, 0x0BCD)},
    },
    "kn": {
        "virama": {"\u0CCD"},
        "anusvara": {"\u0C82"},
        "visarga": {"\u0C83"},
        "vowel_signs": {chr(c) for c in range(0x0CBE, 0x0CCD)},
    },
    "ml": {
        "virama": {"\u0D4D"},
        "anusvara": {"\u0D02"},
        "visarga": {"\u0D03"},
        "vowel_signs": {chr(c) for c in range(0x0D3E, 0x0D4D)},
        "chillu": {chr(c) for c in range(0x0D7A, 0x0D80)},
    },
}


class UnicodeNormalizer:
    """Production-grade Unicode processor for Indic OCR text."""

    @staticmethod
    def normalize_text(text: str) -> str:
        """
        Applies Unicode NFC normalization, collapses multiple whitespace characters,
        strips non-printable control characters, while strictly preserving all
        vowel signs, viramas, anusvaras, and combining marks.
        """
        if not text:
            return ""

        # 1. Unicode NFC canonical decomposition followed by canonical composition
        text = unicodedata.normalize("NFC", text)

        # 2. Remove non-printable control characters (except space)
        # Keep ZWNJ (\u200C) and ZWJ (\u200D) if part of conjuncts
        cleaned_chars = []
        for ch in text:
            cat = unicodedata.category(ch)
            if cat.startswith("C") and ch not in ("\u200C", "\u200D"):
                continue
            cleaned_chars.append(ch)
        text = "".join(cleaned_chars)

        # 3. Collapse multiple whitespace and strip
        text = re.sub(r"\s+", " ", text).strip()

        return text

    @staticmethod
    def validate_script_consistency(text: str, expected_lang: str) -> Tuple[bool, float, List[str]]:
        """
        Verifies that text characters belong to the expected Indic script block.
        Allows spaces, ASCII punctuation, and common digits.
        Returns:
            (is_consistent, script_char_ratio, invalid_chars)
        """
        if expected_lang not in SCRIPT_RANGES:
            raise ValueError(f"Unsupported language code: {expected_lang}")

        start_cp, end_cp, script_name = SCRIPT_RANGES[expected_lang]
        clean = UnicodeNormalizer.normalize_text(text)
        if not clean:
            return False, 0.0, ["<EMPTY>"]

        script_chars = 0
        total_eval_chars = 0
        invalid_chars = []

        for ch in clean:
            cp = ord(ch)
            # Ignore whitespace and standard punctuation
            if ch.isspace() or ch in INDIC_PUNCTUATION or ch in "0123456789":
                continue

            total_eval_chars += 1
            if start_cp <= cp <= end_cp:
                script_chars += 1
            else:
                invalid_chars.append(f"{ch} (U+{cp:04X})")

        if total_eval_chars == 0:
            return False, 0.0, ["<NO_SCRIPT_CHARS>"]

        ratio = script_chars / total_eval_chars
        # Consistent if at least 90% of lexical characters belong to target script
        is_consistent = ratio >= 0.90
        return is_consistent, ratio, invalid_chars

    @staticmethod
    def get_normalization_rules_doc() -> str:
        """Returns comprehensive documentation of all active Indic normalization rules."""
        return """# IndicVision AI — Unicode Normalization Rules

1. **Canonical Form (NFC):** All text strings undergo Unicode Normalization Form C (`unicodedata.normalize('NFC', text)`). This standardizes precomposed and combining representations (e.g., base consonant + matra) into canonical code points.
2. **Preservation of Dependent Vowel Signs (Matras):** Matras are never stripped, converted to independent vowels, or replaced. Each script's distinct vowel sign range is fully retained.
3. **Preservation of Virama / Halant:** Crucial for consonant clusters and conjunct formation (`\u0C4D` Telugu, `\u094D` Hindi, `\u0BCD` Tamil, `\u0CCD` Kannada, `\u0D4D` Malayalam). Retained verbatim.
4. **Preservation of Modifier Marks:** Anusvara, Visarga, Nukta (`\u093C`), and Aytham (`\u0B82`) are preserved without transliteration or simplification.
5. **Malayalam Chillu Characters:** Traditional and atomic chillu characters (`\u0D7A` through `\u0D7F`) are preserved.
6. **Zero-Width Joiners (ZWJ / ZWNJ):** Zero-Width Non-Joiner (`\u200C`) and Zero-Width Joiner (`\u200D`) are preserved when used to control conjunct ligature presentation.
7. **Whitespace & Control Characters:** Invisible control characters (`\\x00` through `\\x1F` except spaces) are removed. Consecutive spaces are collapsed into single spaces (`\\s+` -> `' '`).
"""
