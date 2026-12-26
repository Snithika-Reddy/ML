"""
Downstream NLP Router: Indic Transliteration and Translation.
"""

from fastapi import APIRouter
from pydantic import BaseModel
from backend.app.nlp.transliterator import transliterate_indic
from backend.app.nlp.translator import translate_indic

router = APIRouter(prefix="/nlp", tags=["Downstream NLP"])

class TransliterateRequest(BaseModel):
    text: str
    source_script: str
    target_script: str

class TranslateRequest(BaseModel):
    text: str
    source_lang: str
    target_lang: str

@router.post("/transliterate")
async def transliterate_text(req: TransliterateRequest):
    """Transliterates text between Indic scripts or Roman schemes."""
    return transliterate_indic(
        text=req.text,
        source_script=req.source_script,
        target_script=req.target_script,
    )

@router.post("/translate")
async def translate_text(req: TranslateRequest):
    """Translates text between Indic languages and English."""
    return translate_indic(
        text=req.text,
        source_lang=req.source_lang,
        target_lang=req.target_lang,
    )
