# INDICVISION AI — Multilingual Indic Text Intelligence Platform
## Research-Grade Architecture & Technical Specification

**Author**: Senior Machine Learning & Computer Vision Research Team  
**Date**: October 2026  
**Target Languages**: Telugu (`te`), Hindi (`hi`), Tamil (`ta`), Kannada (`kn`), Malayalam (`ml`)  
**Target Platforms**: CPU inference (local backend), GPU training (Google Colab / Cloud GPU)

---

### 1. Executive Summary & Core Principles

INDICVISION AI is a full-stack, research-grade multilingual optical text intelligence platform built specifically for Indian languages. Unlike naive OCR pipelines that treat Indic scripts as simple 1D sequences of Latin-like glyphs, INDICVISION AI is engineered around the linguistic, orthographic, and structural reality of Brahmi-derived scripts.

#### Core Engineering Principles:
1. **Zero Fabrication**: No hardcoded dummy strings, fabricated confidence percentages, or simulated benchmark scores. If ground truth is absent for an image, the system reports token confidence and explicitly clarifies that CER/WER cannot be computed.
2. **Script-Aware Tokenization & Normalization**: Accurate representation of consonant conjuncts (*vatthulu*, *ottu*, *samyuktaksar*), dependent vowel signs (*matras*), virama/halant, and nuktas via strict Unicode NFC/NFD canonical normalization.
3. **Independent Language Specialization**: Each of the 5 initial languages (Telugu, Hindi, Tamil, Kannada, Malayalam) has dedicated vocabularies, dedicated recognition models, and dedicated quantitative benchmarks.
4. **Decoupled Modular Architecture**: Text detection, image diagnostics, script identification, text recognition, transliteration, translation, and evaluation metrics operate as standalone, unit-testable modules.
5. **Dual Inference Modes**: Fast, reliable CPU inference for local workstations with pre-quantized or lightweight checkpoints; full-precision GPU execution for training and high-throughput server workloads.

---

### 2. Supported Languages & Orthographic Analysis

| Language | Script | Unicode Range | Key Orthographic Complexities |
| :--- | :--- | :--- | :--- |
| **Telugu** | Telugu | `U+0C00` – `U+0C7F` | High circularity, complex superscript/subscript conjuncts (*vatthulu*), right-side and top matras, extensive vertical stacking. |
| **Hindi** | Devanagari | `U+0900` – `U+097F` | Shirorekha (horizontal headline), half-consonants (*ardh-akshar*), left-spanning pre-base *chhoti-ee* matra (`U+093F`), nuktas. |
| **Tamil** | Tamil | `U+0B80` – `U+0BFF` | Linear, modular structure with relatively fewer conjuncts; multi-part split vowel signs (e.g. `U+0BC6`, `U+0BC7`, `U+0BCA`), Aytham mark (`U+0B83`). |
| **Kannada** | Kannada | `U+0C80` – `U+0CFF` | Structural similarity to Telugu with distinct loop geometry, *ottu* conjunct forms, complex multi-component glyph shaping. |
| **Malayalam** | Malayalam | `U+0D00` – `U+0D7F` | Intricate loops, traditional vs. reformed orthography, standalone *chillu* characters (`U+0D7A` – `U+0D7F`), complex ligatures. |

---

### 3. System Architecture & Component Interaction

```mermaid
graph TD
    User([User: Browser / Web Client]) --> Frontend[React + TypeScript + Vite + Tailwind CSS]
    
    subgraph Frontend Pages & Modules
        OCRStudio[OCR Studio: Single/Multi/PDF/Webcam]
        EvalPage[Evaluation & Benchmark Page]
        TranslitPage[Transliteration Studio]
        TransPage[Translation Hub]
        DashPage[Model & Dataset Analytics]
        RobustLab[Robustness Stress Lab]
    end
    
    Frontend --> OCRStudio
    Frontend --> EvalPage
    Frontend --> TranslitPage
    Frontend --> TransPage
    Frontend --> DashPage
    Frontend --> RobustLab
    
    OCRStudio -->|REST API Requests| Backend[FastAPI Backend Server]
    EvalPage -->|REST API Requests| Backend
    TranslitPage -->|REST API Requests| Backend
    TransPage -->|REST API Requests| Backend
    DashPage -->|REST API Requests| Backend
    RobustLab -->|REST API Requests| Backend

    subgraph Backend Core Pipeline
        Preproc[Image Diagnostics & Preprocessor]
        LID[Script / Language Identifier]
        Detector[Text Detection: DBNet / CRAFT / Contour]
        Cropper[Oriented RoI Extractor & Rectifier]
        Recognizer[Language Recognizers: CRNN / PARSeq]
        Postproc[Unicode Normalizer & Post-Processor]
        MetricsEngine[Evaluation Engine: CER, WER, Acc]
        NLP[Transliteration & Translation Engine]
    end

    Backend --> Preproc
    Preproc --> Detector
    Detector --> Cropper
    Cropper --> LID
    LID --> Recognizer
    Recognizer --> Postproc
    Postproc --> MetricsEngine
    Postproc --> NLP

    subgraph Storage & Checkpoints
        SQLite[(SQLite DB: Jobs, Evals, Cache)]
        Checkpoints[Checkpoints: models/checkpoints/{lang}]
        VocabFiles[Vocabularies: models/vocabularies/{lang}]
    end

    Backend --> SQLite
    Recognizer --> Checkpoints
    Recognizer --> VocabFiles
```

---

### 4. Machine Learning & Computer Vision Specifications

#### 4.1 Image Diagnostics & Quality Assessment
Before text recognition, uploaded images pass through a quality diagnostic pass:
1. **Laplacian Variance Blur Metric**:
   $$\sigma^2 = \text{Var}(\nabla^2 I)$$
   Thresholds: $< 100$ (Severe Blur), $100 - 300$ (Marginal), $> 300$ (Crisp).
2. **Illumination Uniformity & Contrast**:
   Evaluates dynamic range between 5th and 95th percentiles of luminance histogram. Detects low-contrast or washed-out scans.
3. **Deskew & Orientation Detection**:
   Hough Transform line angle detection on edge maps and minimum bounding area rectification to correct document rotation between $-45^\circ$ and $+45^\circ$.
4. **Resolution & DPI Check**:
   Estimates average character pixel height; flags low-resolution inputs ($< 20$ px text height) where recognition degradation is probable.

#### 4.2 Text Detection Module
- **Neural Detector**: DBNet (Differentiable Binarization Network) or CRAFT (Character Region Awareness for Text Detection) for general scene text and complex non-uniform layouts.
- **CPU-Optimized Morphological Line & Word Segmenter**:
  - Multi-scale Otsu adaptive binarization.
  - Directional morphological closing kernels tailored to Indic text baselines and shirorekha lines.
  - Connected component analysis with geometric aspect-ratio and area filters.
  - Top-to-bottom, left-to-right reading order sorting.
  - 4-point perspective warp and standardized height padding ($H = 32$ or $48$ pixels).

#### 4.3 Text Recognition Models
Two complementary model families are supported:
1. **CRNN Baseline (Convolutional Recurrent Neural Network + CTC Loss)**:
   - Backbone: 7-layer CNN / MobileNetV2 feature extractor.
   - Sequence Modeling: 2-layer Bidirectional LSTM (hidden size 256).
   - Loss Function: Connectionist Temporal Classification (CTC) loss.
   - Strengths: Extremely lightweight ($< 15$ MB), ultra-fast CPU inference ($< 30$ ms per line crop).
2. **PARSeq (Permutation Autoregressive Sequence Recognizer)**:
   - Architecture: Vision Transformer (ViT) patch embedding + Multi-head Self-Attention + Autoregressive Token Decoder.
   - Strengths: State-of-the-art accuracy on irregular, low-resolution, and curved text; captures bidirectional linguistic context.

#### 4.4 Language-Specific Vocabularies
Each language maintains its own canonical character inventory:
- Special Tokens: `[PAD] = 0`, `[UNK] = 1`, `[SOS] = 2`, `[EOS] = 3`, `[BLANK] = 4` (CTC blank).
- Script Code Points:
  - Telugu: Independent vowels, consonants, dependent matras, virama (`0C4D`), numerals (`0C66`–`0C6F`), punctuation.
  - Hindi: Vowels, consonants, matras, virama (`094D`), nukta (`093C`), numerals (`0966`–`096F`), purna viram (`0964`).
  - Tamil: Vowels, consonants, matras, virama (`0BCD`), Aytham (`0B83`), numerals (`0BE6`–`0BEF`).
  - Kannada: Vowels, consonants, matras, virama (`0CCD`), numerals (`0CE6`–`0CEF`).
  - Malayalam: Vowels, consonants, matras, virama (`0D4D`), chillu characters (`0D7A`–`0D7F`), numerals (`0D66`–`0D6F`).

---

### 5. Evaluation & Metric Calculation Strategy

#### 5.1 Unicode Normalization Protocol
Indic text comparison requires strict normalization to prevent spurious mismatches:
1. **Unicode NFC Canonical Composition**: Ensures decomposed combining sequences (Base + combining matra) match composed equivalents.
2. **Virama / Halant & Zero-Width Controls**: Standardizes Zero-Width Joiner (ZWJ `\u200D`) and Zero-Width Non-Joiner (ZWNJ `\u200C`) occurrences based on standard linguistic rules.
3. **Whitespace Standardization**: Replaces non-breaking spaces (`\u00A0`), tabs, and multiple consecutive whitespace characters with a single space `\u0020`.
4. **Punctuation Options**: Configurable evaluation modes: Strict (exact punctuation & case) vs. Normalized (stripped punctuation & trailing spaces).

#### 5.2 Metrics Formulation
Given ground truth string $GT$ of length $N = |GT|$ and predicted string $P$:
1. **Levenshtein Edit Distance ($D(GT, P)$)**:
   Minimum operations (substitutions, insertions, deletions) to transform $GT$ into $P$.
2. **Character Error Rate (CER)**:
   $$\text{CER} = \frac{D(GT, P)}{N}$$
3. **Character Accuracy**:
   $$\text{Char Accuracy} = 100 \times \left(1 - \frac{D(GT, P)}{N}\right)$$
   (Bounded between $0\%$ and $100\%$).
4. **Word Error Rate (WER)**:
   Let $GT_{\text{words}}$ and $P_{\text{words}}$ be whitespace-tokenized arrays.
   $$\text{WER} = \frac{D_{\text{word}}(GT_{\text{words}}, P_{\text{words}})}{|GT_{\text{words}}|}$$
5. **Word Accuracy**:
   $$\text{Word Accuracy} = 100 \times \frac{\text{Correctly Matched Words}}{|GT_{\text{words}}|}$$
6. **Inference Latency & Model Footprint**:
   Measures pre-processing time, detection time, recognition time, total elapsed time (ms), and checkpoint size on disk (MB).

#### 5.3 Unlabelled Upload Disclosure
For arbitrary image uploads lacking ground truth transcription:
- CER and WER are **not computed or shown**.
- The UI displays: *"Ground-truth transcription unavailable. Quantitative CER/WER metrics require reference text. Displaying model token confidence scores instead."*

---

### 6. Downstream NLP Modules

1. **Transliteration Engine**:
   - High-fidelity phonetic transliteration between all 5 Indic scripts and Latin (IAST, Harvard-Kyoto, ISO 15919).
   - Cross-Indic transliteration (e.g. Telugu text directly transliterated to Hindi Devanagari or Tamil script preserving phonetic pronunciation).
2. **Translation Engine**:
   - Bidirectional translation support between Indic languages and English.
   - Modular architecture integrating open NMT models (IndicTrans / MarianMT) with graceful offline fallback.

---

### 7. Implementation Roadmap & Phases

- **Phase 1: Project Skeleton & System Foundation** (Current)
  - Virtual environment & dependency verification.
  - FastAPI backend structure with health check and modular routers.
  - React + Vite + Tailwind frontend structure with theme and navigation.
  - Model directory and configuration schema.
- **Phase 2: Core Vision, Image Diagnostics & Preprocessing Engine**
  - Laplacian variance, contrast histogram, skew correction, deskew pipeline.
  - Fast morphological text detector & DBNet/CRAFT wrapper.
  - Interactive bounding-box visualizer on canvas.
- **Phase 3: Language-Specific Indic Recognizers & Model Checkpoint Management**
  - PyTorch CRNN architecture with CTC decoding.
  - Script vocabularies for Telugu, Hindi, Tamil, Kannada, Malayalam.
  - Model registry loading authentic state dicts.
  - Real sample images and verifiable model inference.
- **Phase 4: Quantitative Evaluation Harness & Normalization Suite**
  - Unicode NFC and grapheme cluster normalizer.
  - Exact CER, WER, Character Accuracy, and Word Accuracy calculators.
  - Benchmark test harness against reference ground truth datasets.
- **Phase 5: Downstream NLP: Transliteration & Translation Hub**
  - Cross-script Indic transliteration engine.
  - Translation integration.
- **Phase 6: Interactive Dashboards, Analytics & Robustness Lab**
  - Plotly-powered latency, confidence, and accuracy distributions.
  - Synthetic stress test lab (noise, blur, contrast, rotation degradation).
  - Multi-format exports (JSON, TXT, CSV, PDF summary).
- **Phase 7: End-to-End Verification & Colab GPU Training Suite**
  - Google Colab GPU training scripts and documentation.
  - Comprehensive unit and integration test suite.
