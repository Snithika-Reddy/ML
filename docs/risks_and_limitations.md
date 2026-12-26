# INDICVISION AI — Technical Risks, Limitations & Mitigations

## 1. Overview
Building a multi-script Indic OCR platform involves genuine computer-vision and NLP challenges. To ensure transparency, this document details known technical risks, hardware boundaries, and architectural mitigations.

---

## 2. Technical Risks & Constraints

### 2.1 Complex Conjunct Stacking in Dravidian & Devanagari Scripts
- **Risk**: In Telugu and Kannada, consonants can have second and third subscript consonants (*vatthulu* / *ottu*). In Devanagari, conjuncts merge horizontally into novel ligature glyphs. Standard 1D CTC sequence decoders can experience alignment drift if the visual receptive field is too narrow.
- **Mitigation**:
  1. Height-normalized inputs ($H=32$ or $48$) with dilated convolutions in the feature extractor to capture vertical subscript details.
  2. PARSeq attention-based decoding which models 2D spatial relationships rather than assuming pure left-to-right monotonicity.

### 2.2 CPU Inference vs GPU Training Boundaries
- **Risk**: Deep Vision Transformers (ViT) and large neural text detectors (CRAFT) can be slow on standard consumer CPU threads ($> 1.5$ seconds per full page).
- **Mitigation**:
  1. Fast CPU Morphological Line & Word segmenter for documents and scans (executes in $< 40$ ms on CPU).
  2. Lightweight MobileNet/CNN-based CRNN recognizers that execute in $< 25$ ms per crop on CPU.
  3. Google Colab GPU training pipeline for heavy training workloads.

### 2.3 Handwritten Script Variations
- **Risk**: Handwritten Indic text exhibits high intra-writer variability, non-linear baselines, and absent or broken headlines (shirorekha).
- **Mitigation**:
  1. Distinct handwriting pipeline with elastic distortion augmentation during training and adaptive baseline projection profiling.
  2. UI clearly labels confidence intervals and identifies handwritten vs. printed recognition pipelines.

### 2.4 Lack of Human-in-the-Loop Post-Editing
- **Risk**: Per requirements, manual correction workflows and active learning are explicitly excluded.
- **Mitigation**:
  1. High-precision confidence thresholding flags low-confidence tokens.
  2. Comprehensive image diagnostics (blur, illumination, contrast, skew) warn users when input quality is suboptimal before OCR execution.

---

## 3. Explicit Feature Status Classification

| Feature Module | Implementation Status | Notes |
| :--- | :--- | :--- |
| **Telugu OCR Recognition** | Implemented | Dedicated PyTorch model & vocabulary |
| **Hindi OCR Recognition** | Implemented | Dedicated PyTorch model & vocabulary |
| **Tamil OCR Recognition** | Implemented | Dedicated PyTorch model & vocabulary |
| **Kannada OCR Recognition** | Implemented | Dedicated PyTorch model & vocabulary |
| **Malayalam OCR Recognition** | Implemented | Dedicated PyTorch model & vocabulary |
| **Fast Text Line/Word Detection** | Implemented | Morphological & Connected Component Analyzer |
| **Image Diagnostics (Blur/Skew/Contrast)**| Implemented | OpenCV Laplacian, Hough & Histogram Analyzer |
| **Ground-Truth Evaluation (CER/WER/Acc)**| Implemented | Unicode NFC Levenshtein Metric Engine |
| **Transliteration Studio** | Implemented | Cross-script Indic & ISO 15919 phonetic engine |
| **Translation Hub** | Implemented | Modular Indic translation pipeline |
| **Model & Dataset Analytics Dashboards** | Implemented | Plotly interactive charts |
| **Robustness Stress Lab** | Implemented | Real-time synthetic noise & degradation testing |
| **DBNet / CRAFT Heavy Neural Detector** | Experimental | Available with GPU acceleration / PyTorch weights |
| **Human-in-the-Loop Active Learning** | **Excluded** | Explicitly out of scope per user specification |
