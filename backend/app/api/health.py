import platform
try:
    import psutil
    has_psutil = True
except ImportError:
    has_psutil = False


import torch
from fastapi import APIRouter
from backend.app.core.config import settings

router = APIRouter(prefix="/health", tags=["System"])

@router.get("")
async def get_health():
    # Process memory
    mem_mb = 0.0
    if has_psutil:
        try:
            process = psutil.Process()
            mem_mb = round(process.memory_info().rss / (1024 * 1024), 2)
        except Exception:
            pass

    
    # Check GPU if present
    cuda_available = torch.cuda.is_available()
    device_name = torch.cuda.get_device_name(0) if cuda_available else platform.processor() or "CPU"
    
    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "description": settings.DESCRIPTION,
        "runtime": {
            "python_version": platform.python_version(),
            "torch_version": torch.__version__,
            "device": settings.DEVICE,
            "device_name": device_name,
            "cuda_available": cuda_available,
            "process_memory_mb": mem_mb,
        },
        "supported_languages": settings.SUPPORTED_LANGUAGES,
    }
