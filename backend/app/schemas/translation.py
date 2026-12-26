from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

class TranslationRequestSchema(BaseModel):
    text: str = Field(..., min_length=1, description="Input text to translate")
    source_lang: str = Field("auto", description="Source language code: auto, te, hi, ta, kn, ml, en")
    target_lang: str = Field("en", description="Target language code: te, hi, ta, kn, ml, en")
    pivot_strategy: Optional[str] = Field("en_pivot", description="Pivot translation strategy")

class TranslationResponseSchema(BaseModel):
    source_text: str
    translated_text: str
    source_lang: str
    target_lang: str
    engine: str
    is_pivot: bool = False
    pivot_language: Optional[str] = None
    model_family: Optional[str] = "AI4Bharat IndicTrans2"
    license: Optional[str] = "MIT"
    direct_pair_supported: Optional[bool] = True
    detected_language: Optional[str] = None

class TransliterateRequestSchema(BaseModel):
    text: str = Field(..., min_length=1, description="Input text to transliterate")
    source_script: str = Field("auto", description="Source script/language code: auto, te, hi, ta, kn, ml, iast, itrans")
    target_script: str = Field("hi", description="Target script/language code")

class TransliterateResponseSchema(BaseModel):
    source_text: str
    transliterated_text: str
    source_script: str
    target_script: str
    engine: Optional[str] = "indic-transliteration (sanscript)"
    license: Optional[str] = "MIT"
    phonetic_preservation: Optional[str] = None
    handling_rules: Optional[Dict[str, str]] = None
    detected_script: Optional[str] = None

class TranslationEvaluationRequestSchema(BaseModel):
    hypothesis_translation: str = Field(..., min_length=1, description="Machine translation hypothesis")
    reference_translation: str = Field(..., min_length=1, description="Reference human translation")
    source_lang: str = Field("auto", description="Source language code")
    target_lang: str = Field("en", description="Target language code")

class TranslationEvaluationResponseSchema(BaseModel):
    source_lang: str
    target_lang: str
    hypothesis: str
    reference: str
    bleu_1: float
    bleu_2: float
    chrf: float
    token_precision: float
    token_recall: float
    exact_match: bool
    brevity_penalty: float
    char_accuracy: Optional[float] = None
    word_accuracy: Optional[float] = None
