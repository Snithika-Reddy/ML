# IndicVision AI — OCR Dataset Preparation & Validation Report

> [!IMPORTANT]
> **Leakage Prevention & Real Test Protection Guarantee:** Official real-world evaluation benchmarks are strictly allocated to the **`test`** split. Synthetic data is partitioned exclusively into **`train`** (88%) and **`val`** (12%) splits with zero synthetic leakage into the final evaluation benchmark.

## 1. Executive Summary & Aggregate Counts

- **Total Prepared Samples:** **609**
- **Training Split Count:** **524**
- **Validation Split Count:** **75**
- **Real Test Split Count:** **10**
- **Smoke-Test Verification:** **50 samples** (VERIFIED_READY)

| Language | Script | Real Samples | Synthetic Samples | Total Prepared | Train | Val | Test | Quality Score | Vocab Size |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Telugu** (`te`) | Telugu | 2 | 120 | **122** | 105 | 15 | 2 | **99.2%** | 55 tokens |
| **Devanagari** (`hi`) | Devanagari | 2 | 120 | **122** | 105 | 15 | 2 | **99.2%** | 58 tokens |
| **Tamil** (`ta`) | Tamil | 2 | 119 | **121** | 104 | 15 | 2 | **98.4%** | 44 tokens |
| **Kannada** (`kn`) | Kannada | 2 | 120 | **122** | 105 | 15 | 2 | **99.2%** | 55 tokens |
| **Malayalam** (`ml`) | Malayalam | 2 | 120 | **122** | 105 | 15 | 2 | **99.2%** | 60 tokens |

---

## 2. Unicode Normalization & Script Processing Rules

# IndicVision AI — Unicode Normalization Rules

1. **Canonical Form (NFC):** All text strings undergo Unicode Normalization Form C (`unicodedata.normalize('NFC', text)`). This standardizes precomposed and combining representations (e.g., base consonant + matra) into canonical code points.
2. **Preservation of Dependent Vowel Signs (Matras):** Matras are never stripped, converted to independent vowels, or replaced. Each script's distinct vowel sign range is fully retained.
3. **Preservation of Virama / Halant:** Crucial for consonant clusters and conjunct formation (`్` Telugu, `्` Hindi, `்` Tamil, `್` Kannada, `്` Malayalam). Retained verbatim.
4. **Preservation of Modifier Marks:** Anusvara, Visarga, Nukta (`़`), and Aytham (`ஂ`) are preserved without transliteration or simplification.
5. **Malayalam Chillu Characters:** Traditional and atomic chillu characters (`ൺ` through `ൿ`) are preserved.
6. **Zero-Width Joiners (ZWJ / ZWNJ):** Zero-Width Non-Joiner (`‌`) and Zero-Width Joiner (`‍`) are preserved when used to control conjunct ligature presentation.
7. **Whitespace & Control Characters:** Invisible control characters (`\x00` through `\x1F` except spaces) are removed. Consecutive spaces are collapsed into single spaces (`\s+` -> `' '`).


---

## 3. 10-Point Data Validation & Quality Audit

Every sample in the pipeline is audited against a 10-point quality checklist:

1. **Image Openability:** Validated with dual-engine verification (Pillow image verification + OpenCV C++ decoder).
2. **Transcription Existence:** Validated non-empty string with whitespace stripping.
3. **Image-to-Text Alignment:** Width-to-character ratio checks ensure lines are wide enough to render the target text.
4. **Missing/Invalid Labels:** Non-printable control characters and purely punctuation labels are identified and rejected.
5. **Deduplication Engine:** Exact SHA-256 binary hash + 64-bit difference perceptual hashing (`dHash`) with Hamming distance thresholds.
6. **Script Consistency:** Code point range validation ensures $\ge 90\%$ of lexical characters belong to target script block.
7. **Dimension Profiling:** Filters out images smaller than $16\times 12$ px or with extreme aspect ratios $> 45.0$.
8. **Blank Canvas Detection:** Pixel variance threshold ($\sigma^2 \ge 2.0$) rejects corrupted white/black boxes.
9. **Provenance Tracking:** Mandates `source_type` (`real` vs `synthetic`) and `license` metadata fields.
10. **Data-Quality Report Generation:** Detailed rejection reason logs saved to `data/prepared/data_quality_report.json`.

### Quality Audit Results Per Language

| Language | Audited Samples | Valid Passed | Rejected | Quality Score | Mean Width | Mean Height | Mean Aspect Ratio |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `te` | 123 | 122 | 1 | **99.2%** | 148.0 px | 32.3 px | 4.57 |
| `hi` | 123 | 122 | 1 | **99.2%** | 119.4 px | 32.3 px | 3.68 |
| `ta` | 123 | 121 | 2 | **98.4%** | 219.8 px | 32.3 px | 6.81 |
| `kn` | 123 | 122 | 1 | **99.2%** | 168.4 px | 32.3 px | 5.21 |
| `ml` | 123 | 122 | 1 | **99.2%** | 228.4 px | 32.3 px | 7.08 |

---

## 4. Character Inventory & Class Imbalance Analysis

A standardized token inventory is constructed per script, featuring special CTC tokens (`<blank>`, `<pad>`, `<unk>`, `<sos>`, `<eos>`).

| Language | Total Vocab | Imbalance Ratio (Max/Min) | Rare Characters (< 5 count) | Common Characters Sample |
| :--- | :--- | :--- | :--- | :--- |
| **Telugu** (`te`) | **55** | 242.0:1 | 10 characters | `బ, ళ, ,, ఞ, థ, ఏ` |
| **Devanagari** (`hi`) | **58** | 104.5:1 | 14 characters | `ू, ओ, ञ, ौ, थ, उ` |
| **Tamil** (`ta`) | **44** | 507.0:1 | 8 characters | `உ, ஒ, ீ, ஏ, ோ, ஆ` |
| **Kannada** (`kn`) | **55** | 160.5:1 | 9 characters | `ಇ, ಅ, ಖ, ೇ, ಒ, ೈ` |
| **Malayalam** (`ml`) | **60** | 490.0:1 | 15 characters | `അ, ൃ, ൗ, ഥ, ബ, ആ` |

---

## 5. Synthetic Generation & Missing Glyph (Tofu) Prevention

- **Permissive Fonts:** High-quality TrueType fonts (`NotoSans` & `NotoSerif`) licensed under **SIL Open Font License 1.1**.
- **Active Tofu Detection:** Evaluates `font.getbbox(char)` for positive dimensions and checks against the font's missing-glyph bitmap. Unrenderable glyphs are detected and rejected prior to dataset insertion.
- **Photorealistic Augmentations:**
  - Background palettes: clean white, warm book paper, newsprint, office scan, and dark mode.
  - Foreground colors: black, dark gray, navy ink, and maroon.
  - Spatial transformations: bilinear rotation ($-3^\circ$ to $+3^\circ$), perspective scaling.
  - Optical degradation: Gaussian blur, Gaussian noise, brightness/contrast jitter, and JPEG compression artifacts ($Q=65\text{--}88$).

---

## 6. Manifest File Specifications & Standardized Interface

Prepared manifests are written in standard JSONL format under `data/prepared/<lang>/`:

1. **`real_manifest.jsonl`:** Contains only verified real samples (designated as `split='test'`).
2. **`synthetic_manifest.jsonl`:** Contains only verified synthetic samples (partitioned into `split='train'` and `split='val'`).
3. **`combined_manifest.jsonl`:** Complete unified manifest with fields:

```json
{
  "sample_id": "te_synth_00001",
  "image_path": "C:\\PROJECTS\\ML\\data\\prepared\\te\\synthetic\\te_synth_00001.png",
  "text": "కృత్రిమ మేధస్సు పరిశోధన",
  "language": "te",
  "script": "Telugu",
  "source_type": "synthetic",
  "license": "SIL OFL 1.1 / CC-BY 4.0",
  "split": "train",
  "width": 248,
  "height": 32,
  "aspect_ratio": 7.75,
  "char_len": 23,
  "font_name": "NotoSansTelugu-Regular",
  "augmentations": ["rotate_1.2deg", "contrast_1.15"]
}
```

---

## 7. Smoke-Test Verification & Training Code Readiness

> [!TIP]
> A 50-sample smoke-test dataset is prepared at `data/prepared/smoke_test/` (10 samples per language: 6 train, 2 val, 2 test) with an automated loader check. Training code can be verified in seconds before initiating full model training.

- **Smoke-Test Location:** `data/prepared/smoke_test/`
- **Automated Dataloader Check:** **PASSED** (all 50 images load into `numpy.ndarray`, resize cleanly to $32$px height, and encode/decode through script tokenizers).

---
*Report automatically compiled by IndicVision AI Dataset Preparation Pipeline.*
