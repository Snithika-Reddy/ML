from fastapi import APIRouter, HTTPException, Query, Response
from typing import List, Dict, Any, Optional
from pathlib import Path
from backend.app.core.config import settings
from backend.app.schemas.dataset import DatasetsResponseSchema, SampleManifestEntrySchema
from backend.app.services.dataset_service import dataset_service

router = APIRouter(prefix="/datasets", tags=["Dataset Explorer"])

@router.get("", response_model=DatasetsResponseSchema)
@router.get("/status", response_model=DatasetsResponseSchema)  # Frontend alias
async def get_datasets_status():
    """Returns dataset inventory, split ratios, and sample manifests from disk."""
    res = dataset_service.get_dataset_stats()
    return DatasetsResponseSchema(**res)

@router.get("/samples/{language}")
async def get_language_samples(language: str, limit: int = 15):
    """Retrieves verified ground truth samples for safe inspection."""
    lang = language.lower().strip()
    if lang not in settings.SUPPORTED_LANGUAGES:
        raise HTTPException(
            status_code=404,
            detail=f"Language '{language}' not recognized. Supported: {', '.join(settings.SUPPORTED_LANGUAGES.keys())}"
        )
    samples = dataset_service.get_language_samples(lang, limit=limit)
    return {
        "language": lang,
        "count": len(samples),
        "samples": samples
    }

@router.get("/inventory")
async def get_dataset_inventory():
    """Returns the compiled comprehensive dataset inventory and strategy matrix."""
    inventory_file = settings.DATA_DIR / "dataset_inventory.json"
    if inventory_file.exists():
        import json
        with open(inventory_file, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"message": "Inventory file not yet compiled. Run scripts/datasets/build_inventory.py"}

@router.get("/registry")
async def get_cataloged_registry():
    """Returns all cataloged datasets from the registry."""
    master_file = settings.DATA_DIR / "registry" / "master_catalog.json"
    if master_file.exists():
        import json
        with open(master_file, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"message": "Master catalog not found."}

@router.get("/summary")
async def get_prepared_summary():
    """Returns the comprehensive dataset preparation summary, splits, and quality scores."""
    summary_file = settings.DATA_DIR / "prepared" / "dataset_summary.json"
    if summary_file.exists():
        import json
        with open(summary_file, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"message": "Prepared summary not yet compiled. Run scripts/datasets/prepare_datasets.py"}

@router.get("/smoke-test")
async def get_smoke_test_summary():
    """Returns the 50-sample smoke-test status and dataloader verification state."""
    smoke_file = settings.DATA_DIR / "prepared" / "smoke_test" / "smoke_summary.json"
    if smoke_file.exists():
        import json
        with open(smoke_file, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"message": "Smoke test dataset not found."}


@router.get("/export/csv")
async def export_dataset_csv(language: Optional[str] = Query(None, description="Optional language: te, hi, ta, kn, ml, or all")):
    """
    Export verified dataset manifests as a downloadable CSV file.
    Supports individual language or all languages combined.
    """
    csv_dir = settings.DATA_DIR / "csv"
    if language and language.lower().strip() in settings.SUPPORTED_LANGUAGES:
        target_file = csv_dir / f"{language.lower().strip()}_dataset.csv"
        filename = f"indicvision_{language.lower().strip()}_dataset.csv"
    else:
        target_file = csv_dir / "all_languages_dataset.csv"
        filename = "indicvision_all_languages_dataset.csv"

    if not target_file.exists():
        raise HTTPException(status_code=404, detail="Dataset CSV not found on server.")

    with open(target_file, "r", encoding="utf-8-sig") as f:
        content = f.read()

    return Response(
        content=content,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


