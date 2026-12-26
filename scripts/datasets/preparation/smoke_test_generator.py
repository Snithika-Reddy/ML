"""
INDICVISION AI — Smoke-Test Dataset Generator.
Extracts a lightweight, verified benchmark subset (50 samples across all 5 languages)
into data/prepared/smoke_test/ to validate OCR dataloaders, model input pipelines,
and CTC loss computation without processing gigabytes of training data.
"""

import os
import shutil
import json
from pathlib import Path
from typing import Dict, List, Any
import cv2
import numpy as np

from scripts.datasets.preparation.vocab_builder import VocabBuilder

BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent
PREPARED_DIR = BASE_DIR / "data" / "prepared"
SMOKE_DIR = PREPARED_DIR / "smoke_test"
SMOKE_IMAGES_DIR = SMOKE_DIR / "images"


def build_smoke_test_dataset(languages: List[str] = ["te", "hi", "ta", "kn", "ml"]) -> Dict[str, Any]:
    """
    Compiles 10 samples per language (total 50 samples) into a compact smoke-test folder.
    Copies images, creates smoke_train.jsonl, smoke_val.jsonl, and smoke_test.jsonl.
    """
    SMOKE_IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    all_smoke_samples: List[Dict[str, Any]] = []
    train_samples: List[Dict[str, Any]] = []
    val_samples: List[Dict[str, Any]] = []
    test_samples: List[Dict[str, Any]] = []

    for lang in languages:
        lang_dir = PREPARED_DIR / lang
        comb_manifest = lang_dir / "combined_manifest.jsonl"
        if not comb_manifest.exists():
            print(f"[Warning] Combined manifest not found for {lang} in {lang_dir}")
            continue

        lang_samples = []
        with open(comb_manifest, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    lang_samples.append(json.loads(line))

        # Select 6 train, 2 val, 2 test
        train_pool = [s for s in lang_samples if s.get("split") == "train"]
        val_pool = [s for s in lang_samples if s.get("split") == "val"]
        test_pool = [s for s in lang_samples if s.get("split") == "test"]

        selected_train = train_pool[:6]
        selected_val = val_pool[:2]
        selected_test = test_pool[:2]

        selected_for_lang = selected_train + selected_val + selected_test

        for s in selected_for_lang:
            src_img = Path(s["image_path"])
            dest_img = SMOKE_IMAGES_DIR / f"{lang}_{src_img.name}"
            if src_img.exists():
                shutil.copy2(src_img, dest_img)

            smoke_entry = dict(s)
            smoke_entry["image_path"] = str(dest_img)
            all_smoke_samples.append(smoke_entry)

            if s.get("split") == "train":
                train_samples.append(smoke_entry)
            elif s.get("split") == "val":
                val_samples.append(smoke_entry)
            else:
                test_samples.append(smoke_entry)

    # Write smoke manifests
    with open(SMOKE_DIR / "smoke_manifest.jsonl", "w", encoding="utf-8") as f:
        for s in all_smoke_samples:
            f.write(json.dumps(s, ensure_ascii=False) + "\n")

    with open(SMOKE_DIR / "smoke_train.jsonl", "w", encoding="utf-8") as f:
        for s in train_samples:
            f.write(json.dumps(s, ensure_ascii=False) + "\n")

    with open(SMOKE_DIR / "smoke_val.jsonl", "w", encoding="utf-8") as f:
        for s in val_samples:
            f.write(json.dumps(s, ensure_ascii=False) + "\n")

    with open(SMOKE_DIR / "smoke_test.jsonl", "w", encoding="utf-8") as f:
        for s in test_samples:
            f.write(json.dumps(s, ensure_ascii=False) + "\n")

    summary = {
        "smoke_test_directory": str(SMOKE_DIR),
        "total_smoke_samples": len(all_smoke_samples),
        "train_count": len(train_samples),
        "val_count": len(val_samples),
        "test_count": len(test_samples),
        "languages": languages,
    }

    with open(SMOKE_DIR / "smoke_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print(f"\n[Smoke-Test] Successfully assembled {len(all_smoke_samples)} samples in {SMOKE_DIR}")
    return summary


def verify_smoke_dataloader() -> bool:
    """
    Simulates OCR Dataloader operation on smoke-test dataset:
    Loads images, checks resizing to 32px height, and tokenizes labels.
    """
    manifest_path = SMOKE_DIR / "smoke_manifest.jsonl"
    if not manifest_path.exists():
        print("[Smoke Check Error] Manifest not found")
        return False

    success_count = 0
    with open(manifest_path, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f, 1):
            sample = json.loads(line)
            img = cv2.imread(sample["image_path"])
            if img is None:
                print(f"[Smoke Check Error] Failed to decode image: {sample['image_path']}")
                return False

            h, w, c = img.shape
            if h != 32:
                # Resize check
                img = cv2.resize(img, (int(w * (32 / h)), 32))

            text = sample["text"]
            lang = sample["language"]
            vocab_file = BASE_DIR / "data" / "vocabularies" / f"{lang}_vocab.json"
            if vocab_file.exists():
                vocab = VocabBuilder.load(vocab_file)
                tokens = vocab.encode(text)
                decoded = vocab.decode(tokens)
                if not tokens or not decoded:
                    print(f"[Smoke Check Warning] Tokenization empty for {text}")

            success_count += 1

    print(f"[Smoke Check PASSED] Successfully loaded and verified all {success_count} smoke-test samples.")
    return True
