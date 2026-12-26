# INDICVISION AI — Dataset Strategy & Data Engineering Pipeline

## 1. Overview
High-performance Optical Character Recognition for Indic scripts requires a rigorous multi-tiered dataset strategy encompassing:
1. **Curated Real-World Indic Datasets**: Publicly available research datasets for printed, scene, and handwritten Indic text.
2. **Synthetic Data Synthesis with Authentic Fonts**: Controlled generation of synthetic word and line images with diverse fonts, augmentations, and realistic degradations.
3. **Language-Specific Splitting & Stratification**: Independent training, validation, and test splits for Telugu, Hindi, Tamil, Kannada, and Malayalam.

---

## 2. Real-World Indic Datasets

### 2.1 Printed & Document Datasets
- **IIIT-H Indic HW / Printed Datasets**: IIIT Hyderabad Indian Language Technology dataset collections for Telugu, Hindi, Kannada, Tamil, Malayalam.
- **IIT Kharagpur / IIT Bombay Datasets**: Document images from Indian digital libraries containing multi-font printed books and periodicals.
- **Google Indic Document & Scene Datasets**: Open-source Indic OCR benchmarks.

### 2.2 Scene Text & Signboards
- **MLT (Multi-lingual Text) Dataset**: ICDAR Multi-lingual Scene Text datasets featuring Devanagari, Tamil, and other Indian scripts in natural scenes.
- **Indian Signboard Dataset**: Signboards with complex backgrounds, illumination variations, and dual-language (e.g. Telugu + English) text.

### 2.3 Handwritten Text
- **IIT Bombay & IIIT-H Handwritten Indic Collections**: Word- and line-level segmented handwritten samples for Hindi and Telugu.
- **Handwritten Pipeline Distinctions**: Handwritten text displays non-linear baselines and variable character proportions. The recognition pipeline applies adaptive vertical projection profiling, elastic distortions, and wider sequence context modeling.

---

## 3. Synthetic Data Synthesis Engine

Due to real-world annotation scarcity for specific Indic fonts, an automated synthetic dataset generation engine is included (`training/dataset_generator.py`):
1. **Unicode Indic Text Corpora**: Authentic text corpora extracted from Wikipedia, government gazettes, and public Indic corpora (AI4Bharat / OSCAR).
2. **Authentic Unicode Fonts**:
   - **Telugu**: Pothana2000, Gautami, Mandali, Suranna, Ramabhadra, Dhurjati.
   - **Hindi**: Lohit Devanagari, Mangal, Noto Sans Devanagari, Gargi, Kalimati.
   - **Tamil**: Lohit Tamil, Latha, Noto Sans Tamil, Vijaya.
   - **Kannada**: Lohit Kannada, Tunga, Noto Sans Kannada, Kedage.
   - **Malayalam**: Lohit Malayalam, Kartika, Noto Sans Malayalam, Meera, Chilanka.
3. **Augmentations Applied During Synthesis**:
   - Random font sizes (24px to 48px).
   - Random perspective tilt ($-15^\circ$ to $+15^\circ$).
   - Gaussian blur ($\sigma \in [0.5, 1.8]$).
   - Additive Gaussian and Poisson noise.
   - Background textures: Clean white, aged parchment, subtle halftone paper grain, signboard gradient.
   - Kerning, word-spacing, and line-spacing jitter.

---

## 4. Dataset Directory & Manifest Structure

```
data/
├── ground_truth/
│   ├── telugu/
│   │   ├── images/
│   │   │   ├── te_sample_001.png
│   │   │   └── ...
│   │   └── gt.jsonl        # {"image": "te_sample_001.png", "text": "తెలుగు భాష", "script": "telugu", "category": "printed"}
│   ├── hindi/
│   │   ├── images/
│   │   └── gt.jsonl
│   ├── tamil/
│   │   ├── images/
│   │   └── gt.jsonl
│   ├── kannada/
│   │   ├── images/
│   │   └── gt.jsonl
│   └── malayalam/
│       ├── images/
│       └── gt.jsonl
├── synthetic/              # Generated via dataset_generator.py
└── benchmarks/             # Standardized evaluation holdout sets
```

---

## 5. Data Hygiene & Zero-Leakage Protocol
1. Strict split boundaries: Synthetic training data does not overlap with benchmark evaluation holdouts.
2. Reference annotations are stored with normalized Unicode NFC representations.
3. Test sets are immutable to ensure reproducible benchmark scores across training runs.
