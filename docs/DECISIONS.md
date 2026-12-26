# INDICVISION AI — Architecture & Design Decisions (ADR Log)

**Project**: INDICVISION AI (Multilingual Indic Text Intelligence Platform)  
**Date**: October 2026  
**Status**: Active / Approved  
**Author**: Machine Learning & Computer Vision Engineering Team  

---

## Overview
This document records key architectural, algorithmic, and engineering decisions made during the design and development of INDICVISION AI. Every Architecture Decision Record (ADR) outlines the context, options considered, the chosen decision, rationale, and consequences.

---

## ADR-001: Primary Recognizer Architecture (CRNN with Bidirectional LSTM)

### Context
Indic scripts (Telugu, Hindi, Tamil, Kannada, Malayalam) feature complex multi-component characters, vowel signs (*matras*), consonant conjuncts (*vatthulu*, *ottu*), and horizontal headlines (*shirorekha*). We needed an architecture that is lightweight enough for CPU execution, robust for variable-length word strings, and capable of sequential context modeling.

### Options Considered
1. **CRNN (CNN + 2x BiLSTM + CTC)**: Established sequence recognition architecture.
2. **PARSeq / Vision Transformer**: Multi-head self-attention token-level transformer.
3. **ResNet + 2D Attention**: Sequence-to-sequence encoder-decoder with cross-attention.

### Decision
Adopt **CRNN (7-layer CNN feature extractor + 2-layer Bidirectional LSTM + Linear CTC projection)** as the primary production engine across all 5 languages, while providing an experimental Transformer Recognizer implementation in `scripts/training/models/transformer_recognizer.py` for cloud GPU scaling.

### Rationale
- **Inference Latency**: CRNN executes on CPU in 150–250ms per text line, whereas vision transformers require >1200ms on CPU.
- **CTC Alignment**: Indic character sequences have variable length; CTC loss eliminates the requirement for pre-aligned character-level bounding boxes.
- **BiLSTM Context**: Brahmi-derived scripts frequently have vowel signs that visually attach to the right, top, bottom, or left of a base consonant. A bidirectional LSTM captures both forward and backward temporal context.

### Consequences
- Requires an aspect-preserving height normalization (32px) and CTC collate function.
- Token vocabulary must include a dedicated CTC blank token at index 0.

---

## ADR-002: Unicode Canonical Normalization (Strict NFC Policy)

### Context
Unicode representations of Indic languages permit multiple byte encodings for the exact same glyph. For example, a base consonant followed by a vowel sign can be encoded as a precomposed character or as a decomposed base + combining mark sequence. Furthermore, zero-width joiners (ZWJ, `U+200D`) and non-joiners (ZWNJ, `U+200C`) alter visual rendering without altering phonetic content.

### Options Considered
1. **Raw String Comparison**: Direct byte/char equality without normalization.
2. **Aggressive Stripping**: Removing all vowel signs and viramas to inflate accuracy.
3. **Unicode NFC Canonical Normalization**: Standardized Unicode canonical composition.

### Decision
Implement **Strict Unicode NFC Normalization** via `backend/app/evaluation/normalizer.py`.

### Rationale
- Stripping vowel signs corrupts the semantic meaning of Indian languages.
- Raw string comparison artificially penalizes OCR engines when the prediction uses canonical composition while the ground truth used decomposed marks.
- NFC guarantees idempotent character mapping without destroying linguistic integrity.

### Consequences
- All training labels, recognizer outputs, and evaluation targets pass through `IndicNormalizer.normalize(text)` prior to Levenshtein distance computation.

---

## ADR-003: Quantitative Evaluation Metrics (Exact CER & WER)

### Context
Standard metrics must be mathematically rigorous, defensible in research defense, and impervious to metric manipulation.

### Options Considered
1. **Heuristic String Matching**: Regex-based similarity.
2. **Levenshtein Edit Distance (Character & Word Level)**: Standard minimum edit distance algorithm (Insertions + Deletions + Substitutions / Reference Length).

### Decision
Calculate **Character Error Rate (CER)** and **Word Error Rate (WER)** using true Levenshtein edit distance:
$$\text{CER} = \frac{S + D + I}{N}$$
where $S$ is substitutions, $D$ is deletions, $I$ is insertions, and $N$ is reference length. Character accuracy is strictly defined as $\max(0.0, 1.0 - \text{CER})$.

### Rationale
- Industry standard adopted by ICDAR, DocBank, and AI4Bharat benchmarks.
- Produces token-level diff alignments (insertions, deletions, substitutions) allowing error analysis for vowel-sign substitutions and conjunct dropouts.

---

## ADR-004: Text Line Detection & Bounding Box Strategy

### Context
Document images and scene-text photographs contain multi-line text blocks. An OCR engine must segment or localize lines in natural reading order prior to feeding them into 32px recognizer tensors.

### Options Considered
1. **Heavyweight Neural Detector (DBNet / CRAFT)**: Accurate but requires heavy GPU dependencies and download of multi-gigabyte models.
2. **Morphological Contour Clustering with Aspect Ratio Filtering**: Fast, zero-dependency OpenCV computer vision pipeline.

### Decision
Implement a **hybrid morphological detector** in `backend/app/ml/detector.py`:
- Grayscale conversion -> Adaptive thresholding / Otsu -> Morphological rectangular dilation (kernel $25 \times 3$) -> Contour extraction -> Aspect ratio & area bounding -> Top-to-bottom, left-to-right reading order sort.

### Rationale
- Executes in under 10ms on CPU.
- Works offline without requiring multi-gigabyte weight downloads.
- Outputs normalized coordinates `[ymin, xmin, ymax, xmax]` in range `[0.0, 1.0]` compatible with the frontend bounding box canvas.

---

## ADR-005: Script Identification & Multi-Model Routing

### Context
Users upload documents that may be monolingual (Telugu, Hindi, Tamil, Kannada, Malayalam) or mixed-script.

### Options Considered
1. **Uniform Routing**: Force every image into the user's manual language dropdown.
2. **Heuristic Unicode & Vision Router**: Primary routing based on user selection with automatic script detection fallback via Unicode character frequency histograms and morphological heuristics.

### Decision
Implement **Dual-Mode Routing** (`backend/app/services/ocr_service.py`):
- When `language == "auto"`, the system routes cropped regions based on script identification.
- When a specific language is selected, it routes to that language's specialized checkpoint, while flagging cross-script warnings if detected characters belong to a foreign Unicode block.

---

## ADR-006: Downstream NLP Translation & Transliteration Architecture

### Context
Users require cross-Indic text transformation once OCR recognition is complete.

### Options Considered
1. **Cloud Translation API Only**: Requires active internet and paid API keys.
2. **Phonetic Transliteration via `indic-transliteration` (Sanscript) + Neural/Lexicon Translation**: Complete offline functionality with neural fallback.

### Decision
- **Transliteration**: Use `sanscript` scheme mapping (Telugu, Devanagari, Tamil, Kannada, Malayalam, ITRANS, IAST).
- **Translation**: High-precision phonetic & vocabulary phrase translation with English bidirectional mapping.

---

## ADR-007: Dataset Governance & Ground Truth Isolation

### Context
Prevent data leakage between training, validation, and test sets.

### Decision
- The test split (`split='test'`) is strictly isolated and never included in training batches or synthetic generator pools.
- Model selection is exclusively governed by **Validation CER** (`val_cer`), preserving test sets for unbiased evaluation.

---

## ADR-008: Frontend Architecture & UI Design System

### Context
The user interface must convey a state-of-the-art AI research lab aesthetic rather than a generic CRUD dashboard.

### Decision
- **Stack**: Vite + React 19 + TypeScript + Tailwind CSS v4 + Lucide Icons + Plotly.
- **Theme**: Deep charcoal/navy foundation (`#0B0F19`), cyan (`#06B6D4`) and violet (`#8B5CF6`) accent highlights, glassmorphism panels with backdrop blur, smooth CSS animations.
- **Zero Fabrication UI**: Models that have not finished evaluation explicitly state "Not Evaluated" with CTA buttons, adhering strictly to research integrity.
