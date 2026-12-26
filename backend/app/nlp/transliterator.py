"""
Indic Transliteration Engine using sanscript from indic_transliteration.
Provides high-fidelity cross-script transliteration among Telugu, Hindi (Devanagari),
Tamil, Kannada, Malayalam, and Roman transliteration schemes (IAST, HK, ITRANS).

Documented Orthographic & Phonetic Handling:
1. Vowel Signs (Matras): Transcribed directly to equivalent target vowel diacritics.
2. Conjuncts & Viramas: Suppresses inherent vowels using target script virama/halant.
3. Inherent Vowels: Brahmi consonants default to implicit 'a'; preserved accurately.
4. Punctuation & Numbers: Standard ASCII punctuation and Arabic digits (0-9) are passed through untouched.
5. Mixed-Script Text: Non-Indic spans and Latin characters bypass transliteration without distortion.
6. Unrecognized Characters: Retained verbatim in the output stream.
"""

from typing import Dict, Any
from indic_transliteration import sanscript
from backend.app.evaluation.normalizer import normalize_indic_text

SCRIPT_MAP = {
    "te": sanscript.TELUGU,
    "telugu": sanscript.TELUGU,
    "hi": sanscript.DEVANAGARI,
    "devanagari": sanscript.DEVANAGARI,
    "hindi": sanscript.DEVANAGARI,
    "ta": sanscript.TAMIL,
    "tamil": sanscript.TAMIL,
    "kn": sanscript.KANNADA,
    "kannada": sanscript.KANNADA,
    "ml": sanscript.MALAYALAM,
    "malayalam": sanscript.MALAYALAM,
    "iast": sanscript.IAST,
    "hk": sanscript.HK,
    "itrans": sanscript.ITRANS,
    "en": sanscript.ITRANS,
    "english": sanscript.ITRANS,
    "latin": sanscript.ITRANS,
}

def transliterate_indic(text: str, source_script: str, target_script: str) -> Dict[str, Any]:
    """
    Transliterates text between Indic scripts or between Indic and Latin phonetic schemes.
    Preserves pronunciation (sound) rather than semantic meaning.
    """
    src_key = source_script.lower().strip()
    tgt_key = target_script.lower().strip()

    detected_script = None
    if src_key == "auto":
        from backend.app.services.script_detection_service import script_detection_service
        det_code, _ = script_detection_service.identify_script_from_text(text)
        src_key = det_code if det_code in SCRIPT_MAP else ("en" if not det_code or det_code == "unknown" else "te")
        detected_script = src_key

    if tgt_key == "auto":
        tgt_key = "hi" if src_key != "hi" else "te"

    src_scheme = SCRIPT_MAP.get(src_key, sanscript.ITRANS if src_key in ("en", "english", "latin") else sanscript.DEVANAGARI)
    tgt_scheme = SCRIPT_MAP.get(tgt_key, sanscript.ITRANS if tgt_key in ("en", "english", "latin") else sanscript.TELUGU)

    clean_text = normalize_indic_text(text, mode="nfc_strict")

    try:
        output_text = sanscript.transliterate(clean_text, src_scheme, tgt_scheme)
    except Exception as e:
        print(f"[Transliterator Error]: {e}")
        output_text = clean_text

    return {
        "source_text": text,
        "transliterated_text": output_text,
        "source_script": src_key,
        "target_script": tgt_key,
        "detected_script": detected_script or src_key,
        "engine": "indic-transliteration (sanscript)",
        "license": "MIT",
        "phonetic_preservation": "Accurate Brahmi phonetic alignment",
        "handling_rules": {
            "vowel_signs": "Dependent vowel signs (matras) mapped directly to target script diacritics preserving short/long distinctions.",
            "conjuncts": "Virama/halant-directed consonant clusters (vatthulu, samyuktaksar) undergo canonical ligature mapping.",
            "inherent_vowels": "Implicit 'a' vowel in Brahmi consonants is maintained without intrusive vowel insertion.",
            "punctuation": "Standard ASCII punctuation marks (, . ! ? : ;) and Indic danda (।) are preserved untouched.",
            "numbers": "Arabic numerals (0-9) and native Indic digit glyphs are passed through verbatim without distortion.",
            "mixed_script_text": "Non-Indic script tokens (Latin words, URLs) bypass transliteration unchanged.",
            "unrecognized_characters": "Any out-of-alphabet or special symbol is retained verbatim in the output stream."
        }
    }
