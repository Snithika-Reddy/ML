"""
INDICVISION AI — Handwriting Recognition & Fine-Tuning Pipeline Investigation.
Audits the feasibility of handwritten Indic text recognition for:
- Telugu (te)
- Hindi (hi)
- Tamil (ta)
- Kannada (kn)
- Malayalam (ml)

Enforces strict separation between printed OCR and handwritten recognition models.
Defines fine-tuning architecture, augmentation pipeline, and data requirements.
"""

import json
from pathlib import Path
from typing import Dict, Any, List

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
REGISTRY_DIR = PROJECT_ROOT / "data" / "registry"


def audit_handwriting_feasibility() -> Dict[str, Any]:
    """
    Audits the current local dataset availability and feasibility for handwriting
    recognition across all five Indic languages.
    """
    print("\n" + "=" * 75)
    print("HANDWRITING RECOGNITION AUDIT & FEASIBILITY ANALYSIS")
    print("=" * 75)

    catalog_path = REGISTRY_DIR / "iiit_indic_hw_words.json"
    catalog_exists = catalog_path.exists()
    catalog_meta = {}
    if catalog_exists:
        with open(catalog_path, "r", encoding="utf-8") as f:
            catalog_meta = json.load(f)

    languages = ["te", "hi", "ta", "kn", "ml"]
    lang_names = {
        "te": "Telugu",
        "hi": "Hindi",
        "ta": "Tamil",
        "kn": "Kannada",
        "ml": "Malayalam",
    }

    report: Dict[str, Any] = {
        "dataset_catalog_found": catalog_exists,
        "official_source": catalog_meta.get("name", "IIIT-Indic-HW-Words"),
        "languages": {},
        "overall_summary": "",
    }

    for lang in languages:
        name = lang_names[lang]
        # Check if local handwriting data exists
        hw_dir = PROJECT_ROOT / "data" / "raw" / "iiit_indic_hw_words" / lang
        local_sample_count = len(list(hw_dir.glob("*.png"))) if hw_dir.exists() else 0

        if local_sample_count >= 500:
            status = "AVAILABLE"
            recommendation = "Ready for handwriting fine-tuning branch"
        elif local_sample_count > 0:
            status = "EXPERIMENTAL"
            recommendation = f"Limited local samples ({local_sample_count}); fine-tuning prone to overfitting"
        else:
            status = "UNAVAILABLE"
            recommendation = "Local raw handwriting samples not downloaded (5GB+ dataset requires external download)"

        lang_assessment = {
            "language": lang,
            "language_name": name,
            "status": status,
            "local_samples": local_sample_count,
            "required_minimum_samples": 2500,
            "augmentation_strategy": [
                "Random affine shear (-15 deg to +15 deg)",
                "Elastic displacement for stroke variability",
                "Morphological dilation/erosion for stroke width simulation",
                "Photometric noise and illumination gradients",
            ],
            "fine_tuning_strategy": {
                "base_model": f"backend/models/checkpoints/{lang}/model.pt",
                "learning_rate": 1e-4,
                "freeze_cnn_epochs": 2,
                "unfreeze_all_epochs": 8,
                "loss": "CTCLoss(blank=0, zero_infinity=True)",
            },
            "recommendation": recommendation,
        }

        report["languages"][lang] = lang_assessment
        print(f"  [{status:12}] {name:10} ({lang}): {local_sample_count} local samples. {recommendation}")

    report["overall_summary"] = (
        "Handwriting recognition across all 5 languages is currently marked EXPERIMENTAL / UNAVAILABLE "
        "because the 5GB IIIT-Indic-HW-Words unconstrained offline handwriting dataset has not been downloaded "
        "locally. Printed OCR models MUST NOT be claimed as handwritten-capable without dedicated offline evaluation."
    )

    print("\n[CONCLUSION] " + report["overall_summary"])
    print("=" * 75 + "\n")
    return report


if __name__ == "__main__":
    audit = audit_handwriting_feasibility()
    out_file = PROJECT_ROOT / "docs" / "handwriting_feasibility_report.json"
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(audit, f, indent=2)
    print(f"Report saved to {out_file}")
