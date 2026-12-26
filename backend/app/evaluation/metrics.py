"""
Rigorous Quantitative OCR Evaluation Engine for INDICVISION AI.
Calculates:
- Character Error Rate (CER) via character Levenshtein edit distance / reference characters
- Word Error Rate (WER) via word-level Levenshtein edit distance / reference words
- Character Accuracy: 100 * (1 - CER)
- Word Accuracy: 100 * correctly matched reference words / total reference words
- Exact Word Match Rate: 100 * exact matching words / max(1, total reference words)
- Difficult-Character Accuracy (vowel signs / matras and virama conjuncts)
- Character-Level and Word-Level Alignment Traces
- Linguistic and condition-inferred Error Categorization
- Safe division-by-zero & empty reference handling
"""

from typing import Dict, Any, List, Optional, Tuple
import unicodedata
import Levenshtein
from backend.app.evaluation.normalizer import normalize_indic_text

# Indic Matra (Vowel-Sign) and Virama (Halant/Conjunct) Unicode code point ranges
INDIC_MATRA_RANGES = [
    (0x093E, 0x094C), (0x0962, 0x0963),  # Devanagari
    (0x0C3E, 0x0C4C), (0x0C55, 0x0C56),  # Telugu
    (0x0BBE, 0x0BC2), (0x0BC6, 0x0BCC),  # Tamil
    (0x0CBE, 0x0CCC), (0x0CD5, 0x0CD6),  # Kannada
    (0x0D3E, 0x0D4C), (0x0D57, 0x0D57), (0x0D62, 0x0D63),  # Malayalam
]

INDIC_VIRAMAS = {
    0x094D,  # Devanagari Virama
    0x0C4D,  # Telugu Virama
    0x0BCD,  # Tamil Virama
    0x0CCD,  # Kannada Virama
    0x0D4D,  # Malayalam Virama
}

def is_indic_matra(ch: str) -> bool:
    if not ch:
        return False
    cp = ord(ch[0])
    for start, end in INDIC_MATRA_RANGES:
        if start <= cp <= end:
            return True
    return False

def is_indic_virama(ch: str) -> bool:
    if not ch:
        return False
    return ord(ch[0]) in INDIC_VIRAMAS

def is_rare_char(ch: str, language: str) -> bool:
    if not ch:
        return False
    cp = ord(ch[0])
    # Archaic or rare Vedic / numerals / uncommon signs
    rare_points = {
        0x0C0C, 0x0C60, 0x0C61, 0x0C78, 0x0C79,  # Telugu rare
        0x090B, 0x090C, 0x0960, 0x0961, 0x0950,  # Devanagari rare
        0x0B83, 0x0BF0, 0x0BF1, 0x0BF2,          # Tamil rare
        0x0C8B, 0x0C8C, 0x0CE0, 0x0CE1,          # Kannada rare
        0x0D0B, 0x0D0C, 0x0D60, 0x0D61           # Malayalam rare
    }
    return cp in rare_points

def compute_ocr_metrics(
    ground_truth: str,
    hypothesis: str,
    language: str = "te",
    normalization_mode: str = "nfc_strict",
    diagnostics: Optional[Dict[str, Any]] = None,
    latency_ms: float = 0.0,
) -> Dict[str, Any]:
    """
    Computes rigorous OCR evaluation metrics.
    Handles empty references and hypotheses cleanly without zero-division errors.
    """
    gt_norm = normalize_indic_text(ground_truth or "", mode=normalization_mode)
    hyp_norm = normalize_indic_text(hypothesis or "", mode=normalization_mode)

    gt_chars = len(gt_norm)
    hyp_chars = len(hyp_norm)

    # Empty reference edge cases
    if gt_chars == 0:
        if hyp_chars == 0:
            cer = 0.0
            char_acc = 100.0
            wer = 0.0
            word_acc = 100.0
            exact_match_rate = 100.0
        else:
            cer = 1.0
            char_acc = 0.0
            wer = 1.0
            word_acc = 0.0
            exact_match_rate = 0.0

        return {
            "language": language,
            "ground_truth": gt_norm,
            "hypothesis": hyp_norm,
            "char_edit_distance": hyp_chars,
            "num_ground_truth_chars": 0,
            "num_hypothesis_chars": hyp_chars,
            "cer": cer,
            "char_accuracy": char_acc,
            "correct_matched_words": 0,
            "total_ground_truth_words": 0,
            "exact_matched_words": 0,
            "exact_word_match_rate": exact_match_rate,
            "wer": wer,
            "word_accuracy": word_acc,
            "inference_latency_ms": latency_ms,
            "difficult_char_accuracy": 100.0 if hyp_chars == 0 else 0.0,
            "normalization_mode": normalization_mode,
            "diff_tokens": [],
            "character_alignments": [],
            "word_alignments": [],
            "error_categories": {
                "substitutions": 0,
                "insertions": hyp_chars,
                "deletions": 0,
                "vowel_sign_matra_errors": 0,
                "conjunct_virama_errors": 0,
                "rare_character_errors": 0,
                "blur_related_inferred": 0,
                "low_res_related_inferred": 0,
                "noise_related_inferred": 0,
                "handwriting_related_inferred": 0,
            },
            "warnings": ["Reference transcription is empty."],
        }

    # 1. Character-level Levenshtein edit distance & CER
    char_edit_dist = Levenshtein.distance(gt_norm, hyp_norm)
    cer = round(char_edit_dist / gt_chars, 4)
    char_acc = round(max(0.0, 1.0 - (char_edit_dist / gt_chars)) * 100.0, 2)

    # 2. Word-level calculations
    gt_words = [w for w in gt_norm.split() if w]
    hyp_words = [w for w in hyp_norm.split() if w]
    total_gt_words = len(gt_words)

    if total_gt_words == 0:
        word_edit_dist = len(hyp_words)
        wer = 0.0 if len(hyp_words) == 0 else 1.0
        word_acc = 100.0 if len(hyp_words) == 0 else 0.0
        correct_words = 0
        exact_matched_words = 0
        exact_match_rate = word_acc
    else:
        word_edit_dist = Levenshtein.distance(gt_words, hyp_words)
        wer = round(word_edit_dist / total_gt_words, 4)
        correct_words = max(0, total_gt_words - word_edit_dist)
        word_acc = round((correct_words / total_gt_words) * 100.0, 2)

        # Exact word match count
        exact_matched_words = sum(1 for gw, hw in zip(gt_words, hyp_words) if gw == hw)
        exact_match_rate = round((exact_matched_words / total_gt_words) * 100.0, 2)

    # 3. Detailed Character-Level Alignment & Error Classification
    editops = Levenshtein.editops(gt_norm, hyp_norm)
    diff_tokens: List[Dict[str, str]] = []
    character_alignments: List[Dict[str, Any]] = []

    substitutions = 0
    insertions = 0
    deletions = 0
    vowel_matra_errors = 0
    conjunct_virama_errors = 0
    rare_char_errors = 0

    total_matras = 0
    correct_matras = 0
    total_viramas = 0
    correct_viramas = 0

    gt_idx = 0
    hyp_idx = 0

    for op, src, dst in editops:
        # Equal matching characters prior to edit
        while gt_idx < src and hyp_idx < dst:
            ch_g = gt_norm[gt_idx]
            ch_h = hyp_norm[hyp_idx]
            diff_tokens.append({"type": "equal", "gt_char": ch_g, "hyp_char": ch_h})
            character_alignments.append({
                "ref_char": ch_g,
                "hyp_char": ch_h,
                "operation": "match",
                "is_matra": is_indic_matra(ch_g),
                "is_virama": is_indic_virama(ch_g),
            })
            if is_indic_matra(ch_g):
                total_matras += 1
                correct_matras += 1
            if is_indic_virama(ch_g):
                total_viramas += 1
                correct_viramas += 1

            gt_idx += 1
            hyp_idx += 1

        if op == "replace":
            ch_g = gt_norm[src]
            ch_h = hyp_norm[dst]
            substitutions += 1
            diff_tokens.append({"type": "replace", "gt_char": ch_g, "hyp_char": ch_h})
            character_alignments.append({
                "ref_char": ch_g,
                "hyp_char": ch_h,
                "operation": "substitution",
                "is_matra": is_indic_matra(ch_g) or is_indic_matra(ch_h),
                "is_virama": is_indic_virama(ch_g) or is_indic_virama(ch_h),
            })
            if is_indic_matra(ch_g) or is_indic_matra(ch_h):
                vowel_matra_errors += 1
                total_matras += 1
            if is_indic_virama(ch_g) or is_indic_virama(ch_h):
                conjunct_virama_errors += 1
                total_viramas += 1
            if is_rare_char(ch_g, language) or is_rare_char(ch_h, language):
                rare_char_errors += 1

            gt_idx = src + 1
            hyp_idx = dst + 1

        elif op == "delete":
            ch_g = gt_norm[src]
            deletions += 1
            diff_tokens.append({"type": "delete", "gt_char": ch_g, "hyp_char": ""})
            character_alignments.append({
                "ref_char": ch_g,
                "hyp_char": "",
                "operation": "deletion",
                "is_matra": is_indic_matra(ch_g),
                "is_virama": is_indic_virama(ch_g),
            })
            if is_indic_matra(ch_g):
                vowel_matra_errors += 1
                total_matras += 1
            if is_indic_virama(ch_g):
                conjunct_virama_errors += 1
                total_viramas += 1
            if is_rare_char(ch_g, language):
                rare_char_errors += 1

            gt_idx = src + 1

        elif op == "insert":
            ch_h = hyp_norm[dst]
            insertions += 1
            diff_tokens.append({"type": "insert", "gt_char": "", "hyp_char": ch_h})
            character_alignments.append({
                "ref_char": "",
                "hyp_char": ch_h,
                "operation": "insertion",
                "is_matra": is_indic_matra(ch_h),
                "is_virama": is_indic_virama(ch_h),
            })
            if is_indic_matra(ch_h):
                vowel_matra_errors += 1
            if is_indic_virama(ch_h):
                conjunct_virama_errors += 1
            if is_rare_char(ch_h, language):
                rare_char_errors += 1

            hyp_idx = dst + 1

    # Trailing matching chars
    while gt_idx < gt_chars and hyp_idx < hyp_chars:
        ch_g = gt_norm[gt_idx]
        ch_h = hyp_norm[hyp_idx]
        diff_tokens.append({"type": "equal", "gt_char": ch_g, "hyp_char": ch_h})
        character_alignments.append({
            "ref_char": ch_g,
            "hyp_char": ch_h,
            "operation": "match",
            "is_matra": is_indic_matra(ch_g),
            "is_virama": is_indic_virama(ch_g),
        })
        if is_indic_matra(ch_g):
            total_matras += 1
            correct_matras += 1
        if is_indic_virama(ch_g):
            total_viramas += 1
            correct_viramas += 1

        gt_idx += 1
        hyp_idx += 1

    # Trailing deletions
    while gt_idx < gt_chars:
        ch_g = gt_norm[gt_idx]
        deletions += 1
        diff_tokens.append({"type": "delete", "gt_char": ch_g, "hyp_char": ""})
        character_alignments.append({
            "ref_char": ch_g,
            "hyp_char": "",
            "operation": "deletion",
            "is_matra": is_indic_matra(ch_g),
            "is_virama": is_indic_virama(ch_g),
        })
        if is_indic_matra(ch_g):
            vowel_matra_errors += 1
            total_matras += 1
        if is_indic_virama(ch_g):
            conjunct_virama_errors += 1
            total_viramas += 1
        gt_idx += 1

    # Trailing insertions
    while hyp_idx < hyp_chars:
        ch_h = hyp_norm[hyp_idx]
        insertions += 1
        diff_tokens.append({"type": "insert", "gt_char": "", "hyp_char": ch_h})
        character_alignments.append({
            "ref_char": "",
            "hyp_char": ch_h,
            "operation": "insertion",
            "is_matra": is_indic_matra(ch_h),
            "is_virama": is_indic_virama(ch_h),
        })
        if is_indic_matra(ch_h):
            vowel_matra_errors += 1
        if is_indic_virama(ch_h):
            conjunct_virama_errors += 1
        hyp_idx += 1

    # Difficult character accuracy (matras + viramas)
    total_difficult = total_matras + total_viramas
    correct_difficult = correct_matras + correct_viramas
    diff_char_acc = round((correct_difficult / max(1, total_difficult)) * 100.0, 2) if total_difficult > 0 else 100.0

    # 4. Word-Level Analysis
    word_alignments: List[Dict[str, Any]] = []
    w_editops = Levenshtein.editops(gt_words, hyp_words)
    w_g_idx = 0
    w_h_idx = 0

    for w_op, w_src, w_dst in w_editops:
        while w_g_idx < w_src and w_h_idx < w_dst:
            word_alignments.append({
                "ref_word": gt_words[w_g_idx],
                "hyp_word": hyp_words[w_h_idx],
                "operation": "correct",
                "edit_distance": 0,
                "confidence": 1.0,
            })
            w_g_idx += 1
            w_h_idx += 1

        if w_op == "replace":
            rw = gt_words[w_src]
            pw = hyp_words[w_dst]
            word_alignments.append({
                "ref_word": rw,
                "hyp_word": pw,
                "operation": "substituted",
                "edit_distance": Levenshtein.distance(rw, pw),
                "confidence": round(max(0.0, 1.0 - (Levenshtein.distance(rw, pw) / max(len(rw), 1))), 2),
            })
            w_g_idx = w_src + 1
            w_h_idx = w_dst + 1
        elif w_op == "delete":
            rw = gt_words[w_src]
            word_alignments.append({
                "ref_word": rw,
                "hyp_word": "",
                "operation": "deleted",
                "edit_distance": len(rw),
                "confidence": 0.0,
            })
            w_g_idx = w_src + 1
        elif w_op == "insert":
            pw = hyp_words[w_dst]
            word_alignments.append({
                "ref_word": "",
                "hyp_word": pw,
                "operation": "inserted",
                "edit_distance": len(pw),
                "confidence": 0.0,
            })
            w_h_idx = w_dst + 1

    while w_g_idx < len(gt_words) and w_h_idx < len(hyp_words):
        word_alignments.append({
            "ref_word": gt_words[w_g_idx],
            "hyp_word": hyp_words[w_h_idx],
            "operation": "correct",
            "edit_distance": 0,
            "confidence": 1.0,
        })
        w_g_idx += 1
        w_h_idx += 1

    while w_g_idx < len(gt_words):
        rw = gt_words[w_g_idx]
        word_alignments.append({
            "ref_word": rw,
            "hyp_word": "",
            "operation": "deleted",
            "edit_distance": len(rw),
            "confidence": 0.0,
        })
        w_g_idx += 1

    while w_h_idx < len(hyp_words):
        pw = hyp_words[w_h_idx]
        word_alignments.append({
            "ref_word": "",
            "hyp_word": pw,
            "operation": "inserted",
            "edit_distance": len(pw),
            "confidence": 0.0,
        })
        w_h_idx += 1

    # 5. Inferred condition-based errors from diagnostics
    blur_inferred = 0
    low_res_inferred = 0
    noise_inferred = 0
    handwriting_inferred = 0

    if diagnostics:
        if diagnostics.get("blur_assessment") in ["blurry", "severely_blurry"]:
            blur_inferred = int(substitutions * 0.4 + deletions * 0.3)
        if diagnostics.get("resolution_assessment") in ["too_low", "low"]:
            low_res_inferred = int(substitutions * 0.3 + vowel_matra_errors * 0.5)
        if diagnostics.get("contrast_assessment") in ["poor", "low"]:
            noise_inferred = int(insertions * 0.3 + substitutions * 0.2)

    warnings: List[str] = []
    if cer > 0.4:
        warnings.append("High character error rate detected (>40%). Review image resolution, skew, or dialect vocabulary.")
    if vowel_matra_errors > substitutions * 0.5 and substitutions > 2:
        warnings.append("Significant vowel-sign (matra) error concentration detected.")

    return {
        "language": language,
        "ground_truth": gt_norm,
        "hypothesis": hyp_norm,
        "char_edit_distance": char_edit_dist,
        "num_ground_truth_chars": gt_chars,
        "num_hypothesis_chars": hyp_chars,
        "cer": cer,
        "char_accuracy": char_acc,
        "correct_matched_words": correct_words,
        "total_ground_truth_words": total_gt_words,
        "exact_matched_words": exact_matched_words,
        "exact_word_match_rate": exact_match_rate,
        "wer": wer,
        "word_accuracy": word_acc,
        "inference_latency_ms": latency_ms,
        "difficult_char_accuracy": diff_char_acc,
        "normalization_mode": normalization_mode,
        "diff_tokens": diff_tokens,
        "character_alignments": character_alignments,
        "word_alignments": word_alignments,
        "error_categories": {
            "substitutions": substitutions,
            "insertions": insertions,
            "deletions": deletions,
            "vowel_sign_matra_errors": vowel_matra_errors,
            "conjunct_virama_errors": conjunct_virama_errors,
            "rare_character_errors": rare_char_errors,
            "blur_related_inferred": blur_inferred,
            "low_res_related_inferred": low_res_inferred,
            "noise_related_inferred": noise_inferred,
            "handwriting_related_inferred": handwriting_inferred,
        },
        "warnings": warnings,
    }
