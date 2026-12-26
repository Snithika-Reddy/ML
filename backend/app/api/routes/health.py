import platform
from fastapi import APIRouter
from backend.app.core.config import settings
from backend.app.schemas.common import HealthResponse, RuntimeInfo, LanguageInfo

router = APIRouter(tags=["System Health"])

@router.get("/health", response_model=HealthResponse)
async def get_health():
    """System health check and runtime hardware acceleration status."""
    import torch
    cuda_available = torch.cuda.is_available()
    device_name = torch.cuda.get_device_name(0) if cuda_available else platform.processor() or "CPU Engine"

    supported_langs = {
        k: LanguageInfo(
            name=v["name"],
            script=v["script"],
            code_range=v["code_range"],
            native_name=v.get("native_name"),
            iso_639_1=v.get("iso_639_1"),
        )
        for k, v in settings.SUPPORTED_LANGUAGES.items()
    }

    return HealthResponse(
        status="healthy",
        app_name=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="Multilingual Indic Text Intelligence Platform (Telugu, Hindi, Tamil, Kannada, Malayalam)",
        runtime=RuntimeInfo(
            python_version=platform.python_version(),
            torch_version=torch.__version__,
            device=settings.DEVICE,
            device_name=device_name,
            cuda_available=cuda_available,
            process_memory_mb=0.0,
        ),
        supported_languages=supported_langs,
    )
