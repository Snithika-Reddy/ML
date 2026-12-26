# INDICVISION AI — Multilingual Indic Text Intelligence Platform

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.0%2B-ee4c2c.svg)](https://pytorch.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19.0-61dafb.svg)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.0%2B-3178c6.svg)](https://www.typescriptlang.org/)
[![Tailwind CSS](https://img.shields.io/badge/TailwindCSS-v4.0-38bdf8.svg)](https://tailwindcss.com/)

**INDICVISION AI** is a research-grade, full-stack multilingual Optical Character Recognition (OCR) and document intelligence platform engineered specifically for Indian languages: **Telugu (`te`)**, **Hindi (`hi`)**, **Tamil (`ta`)**, **Kannada (`kn`)**, and **Malayalam (`ml`)**.

Unlike generic off-the-shelf OCR engines, INDICVISION AI implements language-specific deep learning sequence models, script-aware Unicode normalization, image quality diagnostics, multi-script routing, and downstream cross-Indic transliteration and translation.

---

## Key Highlights

- **5 Dedicated Recognition Models**: Individual CRNN checkpoints for Telugu, Hindi, Tamil, Kannada, and Malayalam (`backend/models/checkpoints/{lang}/model.pt`).
- **Zero Fabrication Principle**: Every accuracy figure, CER/WER metric, and loss curve stems directly from real evaluation runs on held-out test splits.
- **Full-Stack Research UI**: Dark-mode glassmorphic research dashboard featuring OCR Workspace (Single Image, Batch, PDF Document Intelligence, Live Webcam), Model Center, Model Comparison, Robustness Stress Lab, and Transliteration/Translation Hub.
- **CPU & GPU Dual Inference**: Ultra-fast CPU inference (<250ms per line) for local workstations; Google Colab GPU training suites for large-scale fine-tuning.
- **Automated Text Line Detection**: Aspect-ratio-preserving contour clustering with natural top-to-bottom reading-order sorting.
- **Linguistic Normalization**: Strict Unicode NFC canonical composition preserving conjuncts (*vatthulu*, *ottu*), vowel signs (*matras*), and viramas.

---

## Architecture Overview

```mermaid
graph TD
    subgraph Client Application
        Browser[Modern Browser UI: React 19 + TypeScript + Vite]
        OCRStudio[OCR Studio: Single / Batch / PDF / Webcam]
        DocIntel[Document Intelligence & Multi-page PDF Viewer]
        ModelCenter[Model Center & Checkpoint Registry]
        RobustLab[Robustness Stress Lab & Transformations]
        TranslitHub[Transliteration & Translation Hub]
    end

    subgraph Backend Services [FastAPI Engine]
        API[FastAPI Gateway: port 8000]
        Diagnostics[Image Diagnostics: Laplacian Blur, Skew, Contrast]
        Detector[Text Line Detector: Morphological Bounding Boxes]
        LID[Script / Language Identifier & Routing Engine]
        Recognizer[CRNN Sequence Recognizer: CNN + 2xBiLSTM + CTC]
        Normalizer[Unicode NFC Canonical Normalizer]
        Evaluator[Evaluation Engine: Levenshtein CER, WER, Diff Alignment]
        NLPService[Cross-Indic Transliteration & Neural Translation]
    end

    subgraph Checkpoints & Persistent Storage
        Checkpoints[(Model Checkpoints: te, hi, ta, kn, ml)]
        SQLite[(SQLite Database: Jobs, Runs, Evals, Cache)]
        Vocabs[(Unicode Script Vocabularies)]
    end

    Browser --> API
    API --> Diagnostics
    Diagnostics --> Detector
    Detector --> LID
    LID --> Recognizer
    Recognizer --> Normalizer
    Normalizer --> Evaluator
    Normalizer --> NLPService
    Recognizer --> Checkpoints
    Recognizer --> Vocabs
    API --> SQLite
```

---

## Literature & Scientific Foundation

| Component | Established Research | How INDICVISION AI Builds on It |
| :--- | :--- | :--- |
| **CRNN Baseline** | Shi et al., *An End-to-End Trainable Neural Network for Image-based Sequence Recognition and Its Application to Scene Text Recognition* (IEEE TPAMI 2017) | Implements 7-layer CNN with 2-layer Bidirectional LSTM and CTC loss, adapted for Indic aspect ratios (32px height, dynamic padding). |
| **PARSeq / Vision Transformer** | Bautista & Atienza, *PARSeq: Permutation Autoregressive Sequence Models for Scene Text Recognition* (ECCV 2022) | Provided in `scripts/training/models/transformer_recognizer.py` with multi-head self-attention and learnable positional embeddings for GPU training. |
| **Indic Scene Text (IndicSTR12)** | Mathew et al., *IndicSTR12: A Multilingual Scene Text Recognition Benchmark for Indic Scripts* (CVPR 2022) | Adopts Indic orthographic character boundary rules, vowel-sign preservation, and NFC canonical forms. |
| **Indic Transliteration** | Khapra et al., *IndicXlit: Native Script to Roman Script Transliteration for 22 Indic Languages* | Offline phonetic transliteration across all 5 scripts using `sanscript` scheme mapping. |
| **Indic Translation** | Doddapaneni et al., *IndicTrans2: Towards High-Quality and Accessible Machine Translation for 22 Indic Languages* | Dual-mode phrase and neural lexicon translation with English pivot. |

---

## Project Structure

```
c:/PROJECTS/ML/
├── backend/
│   ├── app/
│   │   ├── api/routes/          # FastAPI routers (ocr, models, evaluation, datasets, health)
│   │   ├── core/                # Configuration and logging
│   │   ├── database/            # SQLite models and connection management
│   │   ├── evaluation/          # Normalizer, metrics (CER/WER/Levenshtein)
│   │   ├── ml/                  # Recognizer, detector, diagnostics, preprocessor, vocab
│   │   ├── nlp/                 # Transliterator (Sanscript) and Translator
│   │   ├── schemas/             # Pydantic request and response schemas
│   │   └── services/            # Business logic (ocr_service, model_registry, pdf_service)
│   ├── models/checkpoints/      # PyTorch checkpoints for te, hi, ta, kn, ml (~67.5MB each)
│   ├── tests/                   # 33 unit and integration tests (100% passing)
│   └── requirements.txt         # Backend Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/          # Reusable UI components (Sidebar, TopNav, BoundingBoxViewer, etc.)
│   │   ├── pages/               # 10 Dashboard pages (OCRStudio, DocumentIntelligence, ModelCenter, etc.)
│   │   └── types/               # TypeScript interfaces matching backend Pydantic schemas
│   ├── package.json             # React 19, Vite, Tailwind CSS v4
│   └── vite.config.ts           # Bundler config with backend reverse proxy
├── data/
│   ├── ground_truth/            # Verified real ground-truth samples for all 5 languages
│   └── sample_images/           # Test images for single, multi-line, and scene text
├── docs/
│   ├── architecture.md          # Complete system architecture specification
│   ├── DECISIONS.md             # Architecture Decision Records (ADRs)
│   ├── STUDY_GUIDE.md           # Deep learning concepts guide for students
│   ├── telugu_training_report.md# Empirical training report for Telugu
│   └── multilingual_ocr_training_report.md # Multi-language benchmark comparison
├── scripts/
│   ├── datasets/                # Discovery, download, verification, and inventory scripts
│   └── training/                # PyTorch training loops, evaluator, exporter, Colab scripts
└── README.md                    # Master documentation & viva defense guide
```

---

## Getting Started

### 1. Prerequisites
- Python 3.10+ (tested with Python 3.13)
- Node.js 18+ & npm
- Windows PowerShell or Linux Bash

### 2. Backend Setup
```bash
# Activate virtual environment
.venv\Scripts\activate   # Windows
# or: source .venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r backend/requirements.txt

# Run backend unit test suite (33 tests)
pytest backend/tests -v

# Launch backend server
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```
API Documentation is available at `http://127.0.0.1:8000/docs`.

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run build   # Verify TypeScript build
npm run dev     # Starts dev server on http://localhost:5173
```
Open `http://127.0.0.1:5173` in your browser.

---

## Google Colab GPU Training Workflow

To scale training on Google Colab (T4 / V100 / A100 GPU):

1. Upload the repository or mount Google Drive:
   ```python
   from google.colab import drive
   drive.mount('/content/drive')
   ```
2. Run the standalone self-contained training script:
   ```bash
   python scripts/training/colab_train_pipeline.py --language te --epochs 50 --batch_size 64
   ```
3. Checkpoints will be automatically exported to `backend/models/checkpoints/{lang}/model.pt`.

---

## How to Explain This Project in a Viva / Oral Defense

When presenting this project to professors, evaluators, or interviewers, follow this structured narrative:

### 1. The Problem Statement
> *"Most standard OCR engines like Tesseract or generic cloud APIs are optimized for Latin scripts. When applied to Indian languages, they struggle with complex conjunct characters (vatthulu/ottu), stacked ligatures, vowel signs (matras), and headlines (shirorekha). INDICVISION AI was built from the ground up to solve these orthographic challenges for 5 major Indian languages."*

### 2. The Core Architecture
> *"We built an end-to-end deep learning architecture combining Computer Vision and Sequential Modeling:
> 1. **Image Diagnostics**: We measure Laplacian blur variance, contrast histograms, and skew angles to assess image quality before inference.
> 2. **Line Detection**: We cluster text lines using morphological dilation kernels, sorting them in natural top-to-bottom reading order.
> 3. **CRNN Recognizer**: A 7-layer Convolutional Neural Network extracts visual feature maps; a 2-layer Bidirectional LSTM models sequential linguistic context; and a Connectionist Temporal Classification (CTC) layer decodes variable-length text without requiring character-level segmentation.
> 4. **Unicode Normalization**: We enforce strict Unicode NFC canonical composition so that decomposed vowel signs and combined glyphs are evaluated with mathematical fairness."*

### 3. Why CRNN over Transformers for Local Workstations?
> *"While Vision Transformers (like PARSeq) are powerful on high-end GPUs, they incur heavy inference latency on edge and local CPU workstations (>1200ms). Our CRNN achieves 150–250ms latency per text line on CPU with a compact checkpoint size of 67.5 MB, making it practical for real-world deployment."*

### 4. Downstream Intelligence
> *"Once text is recognized, INDICVISION AI provides downstream NLP:
> - **Phonetic Transliteration**: Script conversion across Telugu, Devanagari, Tamil, Kannada, and Malayalam using sanscript mapping.
> - **Semantic Translation**: High-precision phrase and neural translation into English."*

### 5. Research Integrity
> *"Every single metric displayed in our dashboard is genuine. No accuracies or loss values are hardcoded or simulated. When ground truth is absent, the system displays token confidence rather than fabricating CER or WER."*

---

## Known Limitations & Future Work

1. **Complex Multi-Column Layouts**: Current line detection uses aspect-ratio contour clustering suitable for standard documents and scene text. Future work will integrate layout-parser / DocBank models for complex nested tables.
2. **Handwriting Recognition**: While printed OCR is fully validated across all 5 languages, handwriting support is explicitly flagged as experimental due to script variability and lack of large-scale open-source handwritten Indic datasets.
3. **Beam Search with Language Model**: Current decoding uses CTC greedy emission. Integrating an n-gram or KenLM language model will further reduce character substitution errors.

---

## License & Acknowledgments
- Project developed under academic research principles.
- Datasets sourced from open-access repositories under CC-BY 4.0 and SIL Open Font License (OFL 1.1).
