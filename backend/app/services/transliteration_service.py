from typing import Dict, Any
from backend.app.nlp.transliterator import transliterate_indic

class TransliterationService:
    @staticmethod
    def transliterate(text: str, source_script: str, target_script: str) -> Dict[str, Any]:
        return transliterate_indic(text, source_script, target_script)

transliteration_service = TransliterationService()
