from typing import Dict, Any, Optional
from backend.app.nlp.translator import translate_indic, compute_translation_metrics
from backend.app.nlp.transliterator import transliterate_indic

class TranslationService:
    @staticmethod
    def translate(
        text: str,
        source_lang: str,
        target_lang: str,
        pivot_strategy: str = "en_pivot"
    ) -> Dict[str, Any]:
        """
        Translates text between Indic languages or between Indic and English.
        Strictly preserves semantic meaning.
        Never silently substitutes transliteration for translation.
        """
        return translate_indic(
            text=text,
            source_lang=source_lang,
            target_lang=target_lang,
            pivot_strategy=pivot_strategy
        )

    @staticmethod
    def transliterate(
        text: str,
        source_script: str,
        target_script: str
    ) -> Dict[str, Any]:
        """
        Transliterates text between Indic scripts or Latin schemes.
        Preserves sound / pronunciation rather than semantic meaning.
        """
        return transliterate_indic(
            text=text,
            source_script=source_script,
            target_script=target_script
        )

    @staticmethod
    def evaluate_translation(
        hypothesis: str,
        reference: str,
        source_lang: str,
        target_lang: str
    ) -> Dict[str, Any]:
        """
        Computes dedicated reference-based Machine Translation evaluation metrics (BLEU, chrF).
        Independent of OCR character accuracy.
        """
        metrics = compute_translation_metrics(hypothesis, reference)
        return {
            "source_lang": source_lang,
            "target_lang": target_lang,
            "hypothesis": hypothesis,
            "reference": reference,
            **metrics
        }

translation_service = TranslationService()
