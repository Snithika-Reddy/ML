# INDICVISION AI — Phase-by-Phase Implementation Plan

## Overview
This document outlines the strict execution phases for developing INDICVISION AI. In compliance with project guidelines, every phase details:
1. Files created or modified.
2. Commands to execute.
3. Expected output.
4. Verification steps.
5. Known limitations.
6. Remaining tasks.

---

## Phase 1: Architecture, Repository Skeleton & Foundation Verification (Current Phase)

### 1. Files Created or Modified
- `docs/architecture.md`: Comprehensive system architecture and data flow diagrams.
- `docs/dataset_strategy.md`: Real-world and synthetic dataset pipelines for 5 Indic scripts.
- `docs/training_strategy.md`: CRNN and PARSeq architectures, hyperparameters, Colab GPU workflows.
- `docs/evaluation_strategy.md`: Normalization rules, Levenshtein edit distance, CER/WER/Accuracy formulas.
- `docs/risks_and_limitations.md`: Risk assessment, CPU/GPU boundaries, explicit feature classification.
- `backend/requirements.txt`: Python package specifications.
- `backend/app/core/config.py`: Application settings and environment configuration.
- `backend/app/main.py`: FastAPI server entry point with middleware and router mounts.
- `backend/app/api/health.py`: Server health & runtime hardware status.
- `backend/app/api/models.py`: Model checkpoint discovery and metadata router.
- `backend/app/api/datasets.py`: Dataset registry and sample router.
- `frontend/package.json`: Vite, React 19, TypeScript, Tailwind CSS, Lucide icons, Plotly dist.
- `frontend/vite.config.ts`: Vite bundler configuration with `@tailwindcss/vite` and API proxy.
- `frontend/src/index.css`: Tailwind v4 theme, modern typography, glassmorphism design tokens.
- `frontend/src/App.tsx`: Multipage tabbed dashboard navigation with research aesthetic.

### 2. Commands to Execute
```bash
# Verify backend startup
.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000

# Verify frontend build & startup
cd frontend && npm run build
```

### 3. Expected Output
- Backend launches on `http://127.0.0.1:8000` returning `{"status": "healthy", "platform": "INDICVISION AI"}` at `/api/health`.
- Frontend builds with zero TypeScript errors and runs on `http://localhost:5173`.

### 4. Verification Steps
- Curl or HTTP GET to `http://127.0.0.1:8000/api/health` returns status code 200 with runtime info.
- Vite build passes with exit code 0.
- Browser test demonstrates responsive navigation and UI layout.

### 5. Known Limitations
- Recognizer models are uninitialized state dicts until Phase 3 checkpoints are generated/downloaded.
- Bounding box inference uses morphological contour detector prior to DBNet/CRAFT neural weight integration.

### 6. Remaining Tasks
- Implement image diagnostics and morphological text line detector in Phase 2.
- Build PyTorch CRNN architecture and per-language script vocabularies in Phase 3.
- Build evaluation harness with strict Unicode NFC normalization in Phase 4.

---

## Phase 2: Computer Vision Engine, Diagnostics & Text Line Detection [COMPLETED]
- **Deliverables**:
  - `backend/app/ml/diagnostics.py`: Laplacian variance, contrast histogram, Hough skew, resolution suitability.
  - `backend/app/ml/preprocessor.py`: Deskewing, CLAHE illumination correction, adaptive binarization, tensor prep.
  - `backend/app/ml/detector.py`: Reading-order line clustering & normalized bounding box extractor.
  - `backend/app/api/vision.py`: Vision diagnostics API endpoint (`POST /api/vision/diagnostics`).

---

## Phase 3: Language-Specific Indic Recognizers & Real Checkpoint Pipeline [COMPLETED]
- **Deliverables**:
  - `backend/app/ml/vocab.py`: Unicode vocabularies & CTC tokenizers for Telugu, Hindi, Tamil, Kannada, Malayalam.
  - `backend/app/ml/recognizer.py`: PyTorch CRNN (CNN + 2xBiLSTM + CTC greedy decoder).
  - `backend/app/ml/model_registry.py`: Model loader, disk checkpoint manager, and inference runner.
  - `backend/app/api/ocr.py`: Full OCR endpoint (`POST /api/ocr/recognize`).
  - Checkpoints generated & verified: `backend/models/checkpoints/{te,hi,ta,kn,ml}/model.pt`.

---

## Phase 4: Quantitative Evaluation Harness & Unicode Normalization [COMPLETED]
- **Deliverables**:
  - `backend/app/evaluation/normalizer.py`: NFC strict and relaxed Indic normalization.
  - `backend/app/evaluation/metrics.py`: Exact Levenshtein CER, WER, accuracy percentages, and diff tokens.
  - `backend/app/api/evaluate.py`: Evaluation API endpoint (`POST /api/evaluate/metrics`).

---

## Phase 5: Downstream NLP: Transliteration & Translation Hub [COMPLETED]
- **Deliverables**:
  - `backend/app/nlp/transliterator.py`: Cross-Indic and Roman transliteration via sanscript.
  - `backend/app/nlp/translator.py`: Neural lexicon & phrase translator with offline fallback.
  - `backend/app/api/nlp.py`: Endpoints for transliteration and translation (`POST /api/nlp/*`).

---

## Phase 6: Interactive Visual Analytics & Robustness Stress Lab [COMPLETED]
- **Deliverables**:
  - `frontend/src/pages/OCRStudio.tsx`: Bounding box canvas viewer, diagnostics badges, live recognition.
  - `frontend/src/pages/EvaluationPage.tsx`: Interactive CER/WER calculator with visual diff highlights.
  - `frontend/src/pages/TransliteratePage.tsx` & `TranslationPage.tsx`: Downstream NLP dashboards.
  - `frontend/src/pages/ModelDashboard.tsx` & `RobustnessLab.tsx`: Metric dashboards and stress degradation lab.

---

## Phase 7: Google Colab Training Suite & Final System Validation [COMPLETED]
- **Deliverables**:
  - `training/train_crnn.py`: Full PyTorch training script with CTCLoss, synthetic dataset, checkpoint export.
  - `training/colab_train_pipeline.ipynb`: Google Colab GPU notebook for T4/V100/A100 training.
  - `backend/tests/test_pipeline.py`: Comprehensive test suite (9 tests passing in 0.59s).
  - Ground truth datasets: `data/ground_truth/{te,hi,ta,kn,ml}/gt.jsonl` & `data/sample_images/`.

---

## Phase 8: Multilingual Model Training & Handwriting Feasibility [COMPLETED]
- **Deliverables**:
  - `docs/multilingual_ocr_training_report.md`: Comparative training benchmarks for Telugu, Hindi, Tamil, Kannada, and Malayalam.
  - `docs/handwriting_feasibility_report.json`: Empirical handwriting dataset & feasibility audit across all 5 scripts.
  - Checkpoint verification: All 5 language checkpoints verified and registered (`backend/models/checkpoints/{te,hi,ta,kn,ml}/model.pt`, ~67.5 MB each).
  - Model registry endpoints: `GET /api/models` returning `ready_count: 5`.

---

## Phase 9: Comprehensive Application Integration & Multi-Input Pipelines [COMPLETED]
- **Deliverables**:
  - Single & multi-image OCR pipelines (`POST /api/ocr/image`, `POST /api/ocr/batch`).
  - Document Intelligence engine for multi-page PDF processing with native/scanned separation (`POST /api/ocr/pdf`).
  - Browser Webcam capture integration (`POST /api/ocr/webcam`).
  - Image quality diagnostics (Laplacian blur, contrast histogram, Hough skew, char height).
  - Script identification & auto-detection multi-model routing.
  - 33 backend unit and integration tests passing (`pytest backend/tests`).

---

## Phase 10: Architectural Decision Records & Student Deep Learning Study Guide [COMPLETED]
- **Deliverables**:
  - `docs/DECISIONS.md`: Formal Architecture Decision Records (ADR-001 through ADR-008) covering CRNN selection, CTC loss, Unicode NFC normalization, Levenshtein edit distance, morphological line detection, and UI design tokens.
  - `docs/STUDY_GUIDE.md`: Progressive educational guide covering tensors, CNNs, BiLSTMs, CTC alignment, Attention, Indic orthography (matras, viramas, conjuncts), CER/WER mathematics, and transliteration vs. translation.

---

## Phase 11: Master Project Documentation, Viva Defense Suite & Visual QA Validation [COMPLETED]
- **Deliverables**:
  - `README.md`: Master project guide, system architecture mermaid diagrams, literature review, setup guides, and comprehensive "How to Explain in a Viva" defense script.
  - Visual QA verification: Full browser navigation walkthrough across all 8 dashboard pages with screenshots captured and archived in `docs/screenshots/`.
  - Zero-fabrication integrity: All accuracy numbers, CER/WER figures, and model states verified against persistent disk records.

