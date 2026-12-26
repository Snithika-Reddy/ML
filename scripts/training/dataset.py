"""
INDICVISION AI — Telugu PyTorch Dataset & Collate Function.
Loads variable-width Indic word and line crops, performs aspect-preserving
resizing to 32px height, and creates padded tensor batches with CTC targets.
"""

import json
from pathlib import Path
from typing import Dict, List, Tuple, Any, Optional
import torch
from torch.utils.data import Dataset
import cv2
import numpy as np

from backend.app.ml.vocab import IndicVocabulary, get_vocabulary


class IndicOCRDataset(Dataset):
    """PyTorch Dataset for multilingual Indic text line and word recognition."""

    def __init__(
        self,
        samples: List[Dict[str, Any]],
        vocab: IndicVocabulary,
        target_height: int = 32,
        max_width: int = 512,
    ):
        self.samples = samples
        self.vocab = vocab
        self.target_height = target_height
        self.max_width = max_width

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, idx: int) -> Dict[str, Any]:
        sample = self.samples[idx]
        img_path = sample["image_path"]
        text = sample["text"]

        # Load grayscale
        img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            # Fallback blank image
            img = np.ones((self.target_height, 64), dtype=np.uint8) * 255

        h, w = img.shape
        # Aspect-preserving resize to target height
        aspect = w / max(h, 1)
        new_w = max(int(self.target_height * aspect), 32)
        token_ids = self.vocab.encode(text)

        # Enforce minimum width for CTC downsampling (W // 4 >= len(tokens) + 1)
        min_required_w = max(int(len(token_ids) * 6) + 16, 32)
        new_w = max(new_w, min_required_w)
        new_w = min(new_w, self.max_width)

        resized = cv2.resize(img, (new_w, self.target_height), interpolation=cv2.INTER_AREA)

        # Normalize to [-1.0, 1.0]: 255 (white) -> +1.0, 0 (black) -> -1.0
        norm_img = (resized.astype(np.float32) / 255.0 - 0.5) / 0.5
        img_tensor = torch.from_numpy(norm_img).unsqueeze(0)  # (1, 32, W)

        return {
            "image": img_tensor,
            "width": new_w,
            "tokens": torch.tensor(token_ids, dtype=torch.long),
            "text": text,
            "sample_id": sample.get("sample_id", f"sample_{idx}"),
        }


# Backward-compatibility alias
TeluguOCRDataset = IndicOCRDataset


def pad_collate_fn(batch: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Collate function for CTC loss:
    Pads image tensors along the width dimension to the maximum width in the batch.
    Computes input_lengths (W // 4) and target_lengths.
    """
    batch_size = len(batch)
    max_w = max(b["width"] for b in batch)
    # Ensure max_w is divisible by 4 for CNN pooling
    if max_w % 4 != 0:
        max_w = max_w + (4 - max_w % 4)

    # Initialize padded images tensor: (B, 1, 32, max_w)
    # Pad with +1.0 (corresponds to white background in normalized space)
    padded_images = torch.full((batch_size, 1, 32, max_w), 1.0, dtype=torch.float32)

    input_lengths = []
    target_lengths = []
    all_targets = []
    raw_texts = []
    sample_ids = []

    for i, item in enumerate(batch):
        w = item["width"]
        padded_images[i, :, :, :w] = item["image"]
        # Feature downsampling factor in CNN is 4
        feat_w = max(w // 4, 1)
        input_lengths.append(feat_w)

        toks = item["tokens"]
        target_lengths.append(len(toks))
        all_targets.append(toks)
        raw_texts.append(item["text"])
        sample_ids.append(item["sample_id"])

    # Concatenate targets for PyTorch CTCLoss
    concatenated_targets = torch.cat(all_targets) if all_targets else torch.empty(0, dtype=torch.long)

    return {
        "images": padded_images,
        "input_lengths": torch.tensor(input_lengths, dtype=torch.long),
        "targets": concatenated_targets,
        "target_lengths": torch.tensor(target_lengths, dtype=torch.long),
        "raw_texts": raw_texts,
        "sample_ids": sample_ids,
    }
