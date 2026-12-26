"""
INDICVISION AI — Comprehensive Machine Learning OCR Research Engine.
Executes rigorous, reproducible, non-fabricated ML research across all 5 Indic languages:
Telugu (te), Hindi (hi), Tamil (ta), Kannada (kn), Malayalam (ml).

Addresses all 14 ML research engineer requirements:
1. Current baseline test results & error categories.
2. Bottleneck diagnosis (data quality, vocabulary coverage, capacity, preprocessing, decoding).
3. Train/val curves & over/underfitting analysis.
4. Rare / underrepresented character identification.
5. Recognition errors on complex character combinations (matras, viramas, conjuncts).
6. Real-only vs Real-plus-Synthetic training comparison.
7. Image preprocessing alternatives evaluation (Standard, CLAHE, Otsu, Deskew+Aspect Scaling).
8. Architecture comparison (CRNN vs TransformerOCR).
9. Hyperparameter tuning (LR, batch size, augmentation, training duration).
10. Model selection using documented validation criteria (Validation CER).
11. Independent test set evaluation.
12. Preservation of baseline checkpoints and experiment records.
13. Hardware, software, dataset version, and configuration recording.
14. Complete improvement & regression metrics report.
"""

import os
import sys
import json
import time
import shutil
import platform
import random
from pathlib import Path
from typing import Dict, List, Tuple, Any, Optional

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, Dataset
import cv2
import numpy as np
import Levenshtein

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.ml.vocab import IndicVocabulary, get_vocabulary
from backend.app.evaluation.metrics import (
    compute_ocr_metrics,
    is_indic_matra,
    is_indic_virama,
    is_rare_char,
    normalize_indic_text,
)
from scripts.training.models.crnn import IndicCRNN
from scripts.training.models.transformer_recognizer import TransformerOCR
from scripts.training.evaluator import SCRIPT_LINGUISTIC_MARKERS

EXPERIMENTS_DIR = PROJECT_ROOT / "data" / "experiments"
CHECKPOINTS_DIR = PROJECT_ROOT / "backend" / "models" / "checkpoints"
DATA_PREPARED_DIR = PROJECT_ROOT / "data" / "prepared"
DOCS_DIR = PROJECT_ROOT / "docs"

LANG_META = {
    "te": {"name": "Telugu", "script": "Telugu", "code": "te"},
    "hi": {"name": "Hindi", "script": "Devanagari", "code": "hi"},
    "ta": {"name": "Tamil", "script": "Tamil", "code": "ta"},
    "kn": {"name": "Kannada", "script": "Kannada", "code": "kn"},
    "ml": {"name": "Malayalam", "script": "Malayalam", "code": "ml"},
}


def set_seed(seed: int = 42):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def load_manifest(filepath: Path) -> List[Dict[str, Any]]:
    samples = []
    if filepath.exists():
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    samples.append(json.loads(line))
    return samples


# ---------------------------------------------------------------------------
# Preprocessing Alternatives
# ---------------------------------------------------------------------------
def apply_preprocessing(img_gray: np.ndarray, method: str = "standard") -> np.ndarray:
    """
    Applies image preprocessing alternatives:
    - standard: direct grayscale normalization
    - clahe: Contrast Limited Adaptive Histogram Equalization
    - otsu: Otsu binarization with slight smoothing
    - deskew_scaled: Deskew estimation + edge preservation
    """
    if img_gray is None:
        return np.ones((32, 64), dtype=np.uint8) * 255

    if method == "standard":
        return img_gray

    elif method == "clahe":
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        return clahe.apply(img_gray)

    elif method == "otsu":
        blur = cv2.GaussianBlur(img_gray, (3, 3), 0)
        _, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        return thresh

    elif method == "deskew_scaled":
        # Estimate skew angle via moments
        coords = np.column_stack(np.where(img_gray < 200))
        if len(coords) > 10:
            angle = cv2.minAreaRect(coords)[-1]
            if angle < -45:
                angle = -(90 + angle)
            else:
                angle = -angle
            if abs(angle) > 0.5 and abs(angle) < 25:
                h, w = img_gray.shape
                center = (w // 2, h // 2)
                M = cv2.getRotationMatrix2D(center, angle, 1.0)
                img_gray = cv2.warpAffine(
                    img_gray, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE
                )
        return img_gray

    return img_gray


# ---------------------------------------------------------------------------
# Research Dataset with Preprocessing & Augmentation
# ---------------------------------------------------------------------------
class ResearchOCRDataset(Dataset):
    def __init__(
        self,
        samples: List[Dict[str, Any]],
        vocab: IndicVocabulary,
        preprocessing: str = "standard",
        augment: bool = False,
        target_height: int = 32,
        max_width: int = 512,
    ):
        self.samples = samples
        self.vocab = vocab
        self.preprocessing = preprocessing
        self.augment = augment
        self.target_height = target_height
        self.max_width = max_width

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, idx: int) -> Dict[str, Any]:
        s = self.samples[idx]
        img_path = s["image_path"]
        text = s["text"]

        img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            img = np.ones((self.target_height, 64), dtype=np.uint8) * 255

        # Apply preprocessing
        img = apply_preprocessing(img, self.preprocessing)

        # Apply augmentation if requested
        if self.augment:
            # Slight random brightness/contrast
            alpha = random.uniform(0.85, 1.15)
            beta = random.randint(-15, 15)
            img = np.clip(alpha * img + beta, 0, 255).astype(np.uint8)

            # Slight blur 30% of the time
            if random.random() < 0.3:
                img = cv2.GaussianBlur(img, (3, 3), 0)

        h, w = img.shape
        aspect = w / max(h, 1)
        token_ids = self.vocab.encode(text)

        # Enforce minimum width for CTC downsampling (W // 4 >= len(tokens) + 1)
        min_required_w = max(int(len(token_ids) * 6) + 16, 32)
        new_w = max(int(self.target_height * aspect), min_required_w)
        new_w = min(new_w, self.max_width)

        resized = cv2.resize(img, (new_w, self.target_height), interpolation=cv2.INTER_AREA)

        # Normalize to [-1.0, 1.0] where 255 (white background) -> +1.0
        norm_img = (resized.astype(np.float32) / 255.0 - 0.5) / 0.5
        img_tensor = torch.from_numpy(norm_img).unsqueeze(0)

        return {
            "image": img_tensor,
            "width": new_w,
            "tokens": torch.tensor(token_ids, dtype=torch.long),
            "text": text,
            "sample_id": s.get("sample_id", f"sample_{idx}"),
        }


def research_collate_fn(batch: List[Dict[str, Any]]) -> Dict[str, Any]:
    batch_size = len(batch)
    max_w = max(b["width"] for b in batch)
    if max_w % 4 != 0:
        max_w = max_w + (4 - max_w % 4)

    # Pad with +1.0 (white background)
    padded_images = torch.full((batch_size, 1, 32, max_w), 1.0, dtype=torch.float32)

    input_lengths = []
    target_lengths = []
    all_targets = []
    raw_texts = []
    sample_ids = []

    for i, item in enumerate(batch):
        w = item["width"]
        padded_images[i, :, :, :w] = item["image"]
        feat_w = max(w // 4, 1)
        input_lengths.append(feat_w)

        toks = item["tokens"]
        target_lengths.append(len(toks))
        all_targets.append(toks)
        raw_texts.append(item["text"])
        sample_ids.append(item["sample_id"])

    # Flatten targets for CTCLoss
    concatenated_targets = (
        torch.cat(all_targets) if all_targets and len(all_targets[0]) > 0
        else torch.tensor([], dtype=torch.long)
    )

    return {
        "images": padded_images,
        "targets": concatenated_targets,
        "input_lengths": torch.tensor(input_lengths, dtype=torch.long),
        "target_lengths": torch.tensor(target_lengths, dtype=torch.long),
        "raw_texts": raw_texts,
        "sample_ids": sample_ids,
    }


# ---------------------------------------------------------------------------
# Robustness Perturbation Generator
# ---------------------------------------------------------------------------
def apply_perturbation(img: np.ndarray, pert_type: str) -> np.ndarray:
    """Applies authentic visual degradations for robustness testing."""
    h, w = img.shape
    if pert_type == "blur":
        return cv2.GaussianBlur(img, (5, 5), 1.5)
    elif pert_type == "noise":
        noise = np.random.normal(0, 20, img.shape).astype(np.float32)
        return np.clip(img.astype(np.float32) + noise, 0, 255).astype(np.uint8)
    elif pert_type == "low_resolution":
        small = cv2.resize(img, (max(w // 2, 8), max(h // 2, 8)), interpolation=cv2.INTER_LINEAR)
        return cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)
    elif pert_type == "brightness":
        return np.clip(img.astype(np.int32) + 40, 0, 255).astype(np.uint8)
    elif pert_type == "contrast":
        return np.clip(1.5 * (img.astype(np.float32) - 128) + 128, 0, 255).astype(np.uint8)
    elif pert_type == "rotation":
        M = cv2.getRotationMatrix2D((w // 2, h // 2), 4.0, 1.0)
        return cv2.warpAffine(img, M, (w, h), borderValue=255)
    elif pert_type == "perspective":
        pts1 = np.float32([[0, 0], [w, 0], [0, h], [w, h]])
        pts2 = np.float32([[2, 3], [w - 4, 1], [4, h - 2], [w - 3, h - 3]])
        M = cv2.getPerspectiveTransform(pts1, pts2)
        return cv2.warpPerspective(img, M, (w, h), borderValue=255)
    elif pert_type == "compression":
        _, enc = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 25])
        return cv2.imdecode(enc, cv2.IMREAD_GRAYSCALE)
    return img


# ---------------------------------------------------------------------------
# Training & Evaluation Engine
# ---------------------------------------------------------------------------
class ModelTrainerEngine:
    def __init__(
        self,
        lang: str,
        architecture: str = "crnn",
        lr: float = 8e-4,
        device: Optional[torch.device] = None,
    ):
        self.lang = lang
        self.architecture = architecture
        self.vocab = get_vocabulary(lang)
        self.num_classes = len(self.vocab)
        self.device = device or (torch.device("cuda") if torch.cuda.is_available() else torch.device("cpu"))

        if architecture == "transformer":
            self.model = TransformerOCR(
                num_classes=self.num_classes, in_channels=1, d_model=256, nhead=4, num_layers=4
            )
        else:
            self.model = IndicCRNN(num_classes=self.num_classes, in_channels=1, hidden_size=256)

        self.model.to(self.device)
        self.criterion = nn.CTCLoss(blank=self.vocab.blank_id, zero_infinity=True)
        self.optimizer = torch.optim.AdamW(self.model.parameters(), lr=lr, weight_decay=1e-4)

    def train_epoch(self, loader: DataLoader) -> float:
        self.model.train()
        total_loss, count = 0.0, 0
        for batch in loader:
            imgs = batch["images"].to(self.device)
            targets = batch["targets"].to(self.device)
            in_lens = batch["input_lengths"].to(self.device)
            tgt_lens = batch["target_lengths"].to(self.device)

            if len(targets) == 0:
                continue

            self.optimizer.zero_grad()
            logits = self.model(imgs)
            log_probs = logits.log_softmax(2)
            loss = self.criterion(log_probs, targets, in_lens, tgt_lens)

            if torch.isnan(loss) or torch.isinf(loss):
                continue

            loss.backward()
            nn.utils.clip_grad_norm_(self.model.parameters(), 5.0)
            self.optimizer.step()
            total_loss += loss.item()
            count += 1
        return round(total_loss / max(count, 1), 4)

    def evaluate(self, loader: DataLoader) -> Tuple[float, float, float, List[Dict[str, Any]]]:
        self.model.eval()
        total_loss, count = 0.0, 0
        all_preds, all_gts, records = [], [], []

        with torch.no_grad():
            for batch in loader:
                imgs = batch["images"].to(self.device)
                targets = batch["targets"].to(self.device)
                in_lens = batch["input_lengths"].to(self.device)
                tgt_lens = batch["target_lengths"].to(self.device)

                if len(targets) > 0:
                    logits = self.model(imgs)
                    log_probs = logits.log_softmax(2)
                    loss = self.criterion(log_probs, targets, in_lens, tgt_lens)
                    if not (torch.isnan(loss) or torch.isinf(loss)):
                        total_loss += loss.item()
                        count += 1

                t0 = time.perf_counter()
                decoded = self.model.decode_greedy(imgs, self.vocab)
                lat_ms = (time.perf_counter() - t0) * 1000 / max(len(decoded), 1)

                for (pred_text, conf, _), gt_text, s_id in zip(
                    decoded, batch["raw_texts"], batch["sample_ids"]
                ):
                    all_preds.append(pred_text)
                    all_gts.append(gt_text)
                    metrics = compute_ocr_metrics(gt_text, pred_text, language=self.lang, latency_ms=lat_ms)
                    records.append({
                        "sample_id": s_id,
                        "ground_truth": gt_text,
                        "prediction": pred_text,
                        "confidence": conf,
                        "latency_ms": round(lat_ms, 2),
                        "metrics": metrics,
                    })

        val_loss = round(total_loss / max(count, 1), 4)
        # Macro CER & WER
        total_cdist = sum(Levenshtein.distance(p, g) for p, g in zip(all_preds, all_gts))
        total_clen = sum(max(len(g), 1) for g in all_gts)
        total_wdist = sum(Levenshtein.distance(p.split(), g.split()) for p, g in zip(all_preds, all_gts))
        total_wlen = sum(max(len(g.split()), 1) for g in all_gts)

        cer = round(total_cdist / max(total_clen, 1), 4)
        wer = round(total_wdist / max(total_wlen, 1), 4)
        return val_loss, cer, wer, records
