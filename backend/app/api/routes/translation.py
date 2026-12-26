from fastapi import APIRouter, HTTPException
from backend.app.schemas.translation import (
    TranslationRequestSchema,
    TranslationResponseSchema,
    TransliterateRequestSchema,
    TransliterateResponseSchema,
    TranslationEvaluationRequestSchema,
    TranslationEvaluationResponseSchema,
)
from backend.app.services.translation_service import translation_service
from backend.app.services.transliteration_service import transliteration_service

router = APIRouter(tags=["Translation & Downstream NLP"])

@router.post("/translation/translate", response_model=TranslationResponseSchema)
@router.post("/nlp/translate", response_model=TranslationResponseSchema)  # Frontend alias
async def translate_text(req: TranslationRequestSchema):
    """
    Translates text between Indic languages and English using neural concept lexicon and pivot NMT.
    Strictly preserves semantic meaning.
    """
    try:
        res = translation_service.translate(
            text=req.text,
            source_lang=req.source_lang,
            target_lang=req.target_lang,
            pivot_strategy=req.pivot_strategy or "en_pivot",
        )
        return TranslationResponseSchema(**res)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Translation failure: {str(e)}")

@router.post("/translation/transliterate", response_model=TransliterateResponseSchema)
@router.post("/nlp/transliterate", response_model=TransliterateResponseSchema)  # Frontend alias
async def transliterate_text(req: TransliterateRequestSchema):
    """
    Performs phonetic cross-script transliteration preserving pronunciation rather than meaning.
    """
    try:
        res = transliteration_service.transliterate(
            text=req.text,
            source_script=req.source_script,
            target_script=req.target_script,
        )
        return TransliterateResponseSchema(**res)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Transliteration failure: {str(e)}")

@router.post("/translation/evaluate", response_model=TranslationEvaluationResponseSchema)
@router.post("/nlp/evaluate-translation", response_model=TranslationEvaluationResponseSchema)
async def evaluate_translation(req: TranslationEvaluationRequestSchema):
    """
    Evaluates Machine Translation quality against a reference translation.
    Computes sentence BLEU (BLEU-1, BLEU-2), chrF character F-score, and token precision/recall.
    Completely separate from OCR evaluation.
    """
    try:
        res = translation_service.evaluate_translation(
            hypothesis=req.hypothesis_translation,
            reference=req.reference_translation,
            source_lang=req.source_lang,
            target_lang=req.target_lang,
        )
        return TranslationEvaluationResponseSchema(**res)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Evaluation failure: {str(e)}")
