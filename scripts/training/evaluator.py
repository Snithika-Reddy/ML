"""
INDICVISION AI — Independent Test-Set Evaluator & Error Analysis Engine.
Computes CER, WER, Character Accuracy, Word Accuracy, Difficult-Character Performance,
Inference Latency, and classifies recognition errors:
- Vowel sign (matra) errors
- Conjunct / virama (వత్తులు) errors
- Character substitutions, insertions, deletions
"""

import time
import unicodedata
from pathlib import Path
from typing import Dict, List, Tuple, Any
import torch
import cv2
import numpy as np
import Levenshtein

from backend.app.ml.vocab import IndicVocabulary
from scripts.datasets.preparation.unicode_normalizer import UnicodeNormalizer

# Multilingual linguistic marker sets
SCRIPT_LINGUISTIC_MARKERS: Dict[str, Dict[str, set]] = {
    "te": {
        "vowel_signs": {chr(cp) for cp in range(0x0C3E, 0x0C4D)},
        "virama": {"\u0C4D"},
        "modifiers": {"\u0C02", "\u0C03"},
    },
    "hi": {
        "vowel_signs": {chr(cp) for cp in range(0x093E, 0x094D)}.union({"\u0962", "\u0963"}),
        "virama": {"\u094D"},
        "modifiers": {"\u0901", "\u0902", "\u0903", "\u093C"},
    },
    "ta": {
        "vowel_signs": {chr(cp) for cp in range(0x0BBE, 0x0BCD)},
        "virama": {"\u0BCD"},
        "modifiers": {"\u0B82"},
    },
    "kn": {
        "vowel_signs": {chr(cp) for cp in range(0x0CBE, 0x0CCD)},
        "virama": {"\u0CCD"},
        "modifiers": {"\u0C82", "\u0C83"},
    },
    "ml": {
        "vowel_signs": {chr(cp) for cp in range(0x0D3E, 0x0D4D)}.union({"\u0D57"}),
        "virama": {"\u0D4D"},
        "modifiers": {"\u0D02", "\u0D03"},
        "chillu": {chr(cp) for cp in range(0x0D7A, 0x0D80)},
    },
}

# Backward compatibility aliases
TELUGU_VOWEL_SIGNS = SCRIPT_LINGUISTIC_MARKERS["te"]["vowel_signs"]
TELUGU_VIRAMA = SCRIPT_LINGUISTIC_MARKERS["te"]["virama"]
TELUGU_MODIFIERS = SCRIPT_LINGUISTIC_MARKERS["te"]["modifiers"]


def align_characters_and_classify_errors(gt: str, pred: str, lang: str = "te") -> Dict[str, Any]:
    """
    Performs character-level alignment via Levenshtein edit operations and
    classifies errors into matras, conjuncts, substitutions, insertions, and deletions
    using language-specific Unicode linguistic rules.
    """
    markers = SCRIPT_LINGUISTIC_MARKERS.get(lang, SCRIPT_LINGUISTIC_MARKERS["te"])
    vowel_signs = markers.get("vowel_signs", set())
    virama = markers.get("virama", set())

    ops = Levenshtein.editops(gt, pred)
    vowel_sign_errors = []
    conjunct_errors = []
    substitutions = []
    insertions = []
    deletions = []

    for op, i, j in ops:
        if op == "replace":
            gt_ch = gt[i]
            pred_ch = pred[j]
            substitutions.append((gt_ch, pred_ch))
            if gt_ch in vowel_signs or pred_ch in vowel_signs:
                vowel_sign_errors.append((gt_ch, pred_ch))
            if gt_ch in virama or pred_ch in virama:
                conjunct_errors.append((gt_ch, pred_ch))
        elif op == "delete":
            gt_ch = gt[i]
            deletions.append(gt_ch)
            if gt_ch in vowel_signs:
                vowel_sign_errors.append((gt_ch, "<DELETED>"))
            if gt_ch in virama:
                conjunct_errors.append((gt_ch, "<DELETED>"))
        elif op == "insert":
            pred_ch = pred[j]
            insertions.append(pred_ch)

    return {
        "substitutions": substitutions,
        "insertions": insertions,
        "deletions": deletions,
        "vowel_sign_errors": vowel_sign_errors,
        "conjunct_errors": conjunct_errors,
        "total_edits": len(ops),
    }


def evaluate_independent_test_set(
    model: torch.nn.Module,
    test_samples: List[Dict[str, Any]],
    vocab: IndicVocabulary,
    device: torch.device,
    lang: str = "te",
) -> Dict[str, Any]:
    """
    Evaluates the trained model on the independent test set.
    """
    model.eval()
    total_char_dist = 0
    total_char_len = 0
    total_words = 0
    exact_match_words = 0
    exact_match_lines = 0

    difficult_gt_count = {"vowel_signs": 0, "virama_conjuncts": 0}
    difficult_correct_count = {"vowel_signs": 0, "virama_conjuncts": 0}

    all_error_analysis: List[Dict[str, Any]] = []
    latencies: List[float] = []

    for sample in test_samples:
        img_path = sample["image_path"]
        gt_text = UnicodeNormalizer.normalize_text(sample["text"])

        # Load & prepare image
        img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            continue

        h, w = img.shape
        aspect = w / max(h, 1)
        target_h = 32
        target_w = max(int(target_h * aspect), 32)
        if target_w % 4 != 0:
            target_w += (4 - target_w % 4)

        resized = cv2.resize(img, (target_w, target_h), interpolation=cv2.INTER_AREA)
        norm_img = (resized.astype(np.float32) / 255.0 - 0.5) / 0.5
        x_tensor = torch.from_numpy(norm_img).unsqueeze(0).unsqueeze(0).to(device)

        # Measure latency
        t0 = time.perf_counter()
        with torch.no_grad():
            decoded_list = model.decode_greedy(x_tensor, vocab)
        t_infer = (time.perf_counter() - t0) * 1000.0  # ms
        latencies.append(t_infer)

        pred_text = UnicodeNormalizer.normalize_text(decoded_list[0][0])
        conf = decoded_list[0][1]

        # Edit distance
        dist = Levenshtein.distance(pred_text, gt_text)
        total_char_dist += dist
        total_char_len += max(len(gt_text), 1)

        # Word accuracy
        pred_words = pred_text.split()
        gt_words = gt_text.split()
        total_words += len(gt_words)
        for pw, gw in zip(pred_words, gt_words):
            if pw == gw:
                exact_match_words += 1

        if pred_text == gt_text:
            exact_match_lines += 1

        # Difficult character tracking
        lang_markers = SCRIPT_LINGUISTIC_MARKERS.get(lang, SCRIPT_LINGUISTIC_MARKERS["te"])
        for ch in gt_text:
            if ch in lang_markers.get("vowel_signs", set()):
                difficult_gt_count["vowel_signs"] += 1
            elif ch in lang_markers.get("virama", set()):
                difficult_gt_count["virama_conjuncts"] += 1

        # Detailed error alignment
        err_info = align_characters_and_classify_errors(gt_text, pred_text, lang=lang)
        all_error_analysis.append({
            "sample_id": sample.get("sample_id"),
            "ground_truth": gt_text,
            "prediction": pred_text,
            "confidence": conf,
            "latency_ms": round(t_infer, 2),
            "errors": err_info,
        })

    # Overall metrics
    cer = round(total_char_dist / max(total_char_len, 1), 4)
    char_accuracy = round(max(0.0, 1.0 - cer), 4)
    word_accuracy = round(exact_match_words / max(total_words, 1), 4) if total_words > 0 else 0.0
    line_accuracy = round(exact_match_lines / max(len(test_samples), 1), 4)

    # Difficult character recovery rates
    total_matras = difficult_gt_count["vowel_signs"]
    total_viramas = difficult_gt_count["virama_conjuncts"]
    matra_errors = sum(len(e["errors"]["vowel_sign_errors"]) for e in all_error_analysis)
    virama_errors = sum(len(e["errors"]["conjunct_errors"]) for e in all_error_analysis)

    matra_acc = round(max(0.0, (total_matras - matra_errors) / max(total_matras, 1)), 4)
    virama_acc = round(max(0.0, (total_viramas - virama_errors) / max(total_viramas, 1)), 4)

    # Model size and parameters
    param_count = sum(p.numel() for p in model.parameters())
    model_size_mb = round(param_count * 4 / (1024 * 1024), 2)  # fp32 weights
    mean_latency = round(float(np.mean(latencies)), 2) if latencies else 0.0

    return {
        "status": "evaluated",
        "cer": cer,
        "wer": round(1.0 - word_accuracy, 4),
        "char_accuracy": char_accuracy,
        "word_accuracy": word_accuracy,
        "line_accuracy": line_accuracy,
        "difficult_character_metrics": {
            "vowel_sign_accuracy": matra_acc,
            "virama_conjunct_accuracy": virama_acc,
            "total_vowel_signs_tested": total_matras,
            "total_virama_tested": total_viramas,
        },
        "performance_profile": {
            "mean_inference_time_ms": mean_latency,
            "total_parameters": param_count,
            "model_size_mb": model_size_mb,
        },
        "sample_evaluations": all_error_analysis,
    }
