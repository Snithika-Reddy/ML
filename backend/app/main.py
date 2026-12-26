import os
import sys
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"


import torch
torch.set_num_threads(1)
import time
import uuid
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError

from backend.app.core.config import settings, PROJECT_ROOT
from backend.app.core.logging import logger, request_id_ctx
from backend.app.database.db import init_db
from backend.app.services.model_registry import model_registry_service

# Routers
from backend.app.api.routes.health import router as health_router
from backend.app.api.routes.languages import router as languages_router
from backend.app.api.routes.models import router as models_router
from backend.app.api.routes.ocr import router as ocr_router
from backend.app.api.routes.evaluation import router as evaluation_router
from backend.app.api.routes.translation import router as translation_router
from backend.app.api.routes.datasets import router as datasets_router
from backend.app.api.routes.training import router as training_router
from backend.app.api.routes.robustness import router as robustness_router
from backend.app.api.routes.analytics import router as analytics_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: initialize database tables and model metadata
    logger.info("Initializing IndicVision AI Database...")
    init_db()
    logger.info("Discovering model checkpoints on disk...")
    try:
        model_registry_service.list_models()
    except Exception as e:
        logger.warning(f"Initial model discovery warning: {e}")
    logger.info("IndicVision AI Backend ready to serve.")
    yield
    # Shutdown
    logger.info("Shutting down IndicVision AI Backend.")

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Production Multilingual Indic Text Intelligence Platform (Telugu, Hindi, Tamil, Kannada, Malayalam)",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# 1. CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. Structured Request ID & Timing Middleware
@app.middleware("http")
async def request_id_logging_middleware(request: Request, call_next):
    req_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:12]
    token = request_id_ctx.set(req_id)
    t0 = time.perf_counter()

    try:
        response = await call_next(request)
        latency_ms = round((time.perf_counter() - t0) * 1000, 2)
        response.headers["X-Request-ID"] = req_id
        response.headers["X-Response-Time"] = f"{latency_ms}ms"
        logger.info(f"{request.method} {request.url.path} -> {response.status_code} ({latency_ms}ms)")
        return response
    except Exception as exc:
        latency_ms = round((time.perf_counter() - t0) * 1000, 2)
        logger.error(f"{request.method} {request.url.path} uncaught exception: {exc} ({latency_ms}ms)")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Internal server error", "request_id": req_id},
            headers={"X-Request-ID": req_id},
        )
    finally:
        request_id_ctx.reset(token)

# 3. Validation Exception Handler
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    req_id = request_id_ctx.get() or "-"
    logger.warning(f"Validation error on {request.url.path}: {exc.errors()}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": "Validation error in request parameters", "errors": exc.errors(), "request_id": req_id},
        headers={"X-Request-ID": req_id},
    )

# 4. Mount API Routers
app.include_router(health_router, prefix=settings.API_PREFIX)
app.include_router(languages_router, prefix=settings.API_PREFIX)
app.include_router(models_router, prefix=settings.API_PREFIX)
app.include_router(ocr_router, prefix=settings.API_PREFIX)
app.include_router(evaluation_router, prefix=settings.API_PREFIX)
app.include_router(translation_router, prefix=settings.API_PREFIX)
app.include_router(datasets_router, prefix=settings.API_PREFIX)
app.include_router(training_router, prefix=settings.API_PREFIX)
app.include_router(robustness_router, prefix=settings.API_PREFIX)
app.include_router(analytics_router, prefix=settings.API_PREFIX)

# 5. Serve Integrated Single-URL Frontend
dist_dir = PROJECT_ROOT / "frontend" / "dist"
if dist_dir.exists():
    assets_dir = dist_dir / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")
    samples_dir = dist_dir / "samples"
    if samples_dir.exists():
        app.mount("/samples", StaticFiles(directory=str(samples_dir)), name="samples")

    @app.get("/favicon.svg", include_in_schema=False)
    async def favicon():
        fav = dist_dir / "favicon.svg"
        if fav.exists():
            return FileResponse(str(fav))
        return JSONResponse(status_code=404, content={"detail": "Not found"})

    @app.get("/icons.svg", include_in_schema=False)
    async def icons():
        ic = dist_dir / "icons.svg"
        if ic.exists():
            return FileResponse(str(ic))
        return JSONResponse(status_code=404, content={"detail": "Not found"})

    @app.get("/{full_path:path}", include_in_schema=False)
    async def serve_spa_frontend(full_path: str):
        if full_path in ("docs", "redoc", "openapi.json") or full_path.startswith("api/") or full_path == "api":
            return JSONResponse(status_code=404, content={"detail": "API endpoint or document not found"})
        index_html = dist_dir / "index.html"
        if index_html.exists():
            return FileResponse(str(index_html))
        return JSONResponse(status_code=404, content={"detail": "Frontend index.html not found"})
else:
    @app.get("/")
    async def root():
        return {
            "platform": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "status": "operational",
            "api_documentation": "/docs",
            "supported_languages": list(settings.SUPPORTED_LANGUAGES.keys()),
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app.main:app", host="127.0.0.1", port=8000, reload=True)
