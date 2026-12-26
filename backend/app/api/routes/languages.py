from fastapi import APIRouter
from typing import Dict, List
from backend.app.core.config import settings
from backend.app.schemas.common import LanguageInfo

router = APIRouter(tags=["Languages"])

@router.get("/languages", response_model=Dict[str, LanguageInfo])
async def list_languages():
    """Returns the 5 supported Indic languages with script information and Unicode blocks."""
    return {
        k: LanguageInfo(
            name=v["name"],
            script=v["script"],
            code_range=v["code_range"],
            native_name=v.get("native_name"),
            iso_639_1=v.get("iso_639_1"),
        )
        for k, v in settings.SUPPORTED_LANGUAGES.items()
    }
