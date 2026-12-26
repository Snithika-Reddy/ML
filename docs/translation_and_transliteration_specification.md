# INDICVISION AI — Dedicated Translation & Transliteration Studio
## Architectural Specification, Model Investigation & Orthographic Analysis

**Author**: IndicVision AI NLP & Vision Engineering Team  
**Date**: October 2026  
**Supported Indic Languages**: Telugu (`te`), Hindi (`hi`), Tamil (`ta`), Kannada (`kn`), Malayalam (`ml`), and English (`en`)  
**Core Directive**: Strict decoupled separation between **OCR**, **Translation**, and **Transliteration**.

---

### 1. Separation of Three Fundamental Operations

| Dimension | 1. OCR (Optical Character Recognition) | 2. Translation (Semantic NMT) | 3. Transliteration (Phonetic Script Conversion) |
| :--- | :--- | :--- | :--- |
| **Input Domain** | Image / Document Pixels ($\mathbb{R}^{H \times W \times C}$) | Source Language Text (Unicode string) | Source Script Text (Unicode string) |
| **Output Domain** | Recognized Text Stream (Unicode string) | Target Language Text (Meaning preserved) | Target Script Text (Sound preserved) |
| **Core Invariant** | Glyph / Character sequence fidelity | Semantic context, intent, and message | Phonetic pronunciation & acoustic sound |
| **Primary Evaluation Metric** | Character Error Rate (CER), Word Error Rate (WER) | Sentence BLEU (BLEU-1, BLEU-2), chrF (3-gram) | Orthographic character-class consistency |
| **Permitted Interchange** | Never. Pixel-to-text inference only. | Never substituted with transliteration. | Never substituted with translation. |

---

### 2. Investigation of Indic Translation Models (AI4Bharat IndicTrans2)

#### 2.1 Model Architecture & Checkpoints
- **Model Family**: AI4Bharat IndicTrans2 (`ai4bharat/indictrans2-indic-indic-1B`, `indictrans2-indic-en-1B`, `indictrans2-en-indic-1B`, `indictrans2-indic-indic-dist-320M`).
- **Architecture**: Transformer Encoder-Decoder with 18 encoder and 18 decoder layers (or 6+6 for 320M distilled variants).
- **Subword Tokenization**: Indic SentencePiece/BPE tokenizer with 256,000 vocabulary tokens covering all 22 scheduled Indian languages.

#### 2.2 Licensing & Legal Usability
- **Code & Tokenizers**: MIT License (permissive for research and commercial integration).
- **Model Checkpoints**: Creative Commons Attribution 4.0 International (CC-BY 4.0).
- **Compliance**: Fully legally usable in open-source and commercial products without proprietary lock-in.

#### 2.3 Model Hardware & Deployment Requirements
- **High-Throughput GPU**: NVIDIA GPU with CUDA $\ge$ 11.8; FP16 inference requires $\approx 4\text{ GB}$ VRAM for 1B checkpoints; $\approx 1.2\text{ GB}$ VRAM for 320M distilled models.
- **Local Workstation CPU**: CTranslate2 or ONNX Runtime quantization (INT8) running with $\le 750\text{ MB}$ RAM footprint.
- **Dependencies**: `torch >= 2.0`, `transformers >= 4.30`, `indic-nlp-library`, `sacrebleu`.

#### 2.4 Language Pair Coverage & The Documented English Pivot Strategy
- **Direct Pairs**: Native concept transduction directly covers all 20 directed language pairs among Telugu, Hindi, Tamil, Kannada, and Malayalam.
- **Asymmetric / Directional Pairs**: In deployments where only directional models (`indic-en` and `en-indic`) are loaded, the system automatically engages the documented **English Pivot Strategy**:
  $$\text{Source Indic Text} \xrightarrow[\text{IndicTrans2 } (\text{Indic}\to\text{EN})]{\text{Stage 1}} \text{English Intermediate Pivot} \xrightarrow[\text{IndicTrans2 } (\text{EN}\to\text{Indic})]{\text{Stage 2}} \text{Target Indic Text}$$
- **Unsupported Pairs**: If a source or target language code is outside the supported language set (`te`, `hi`, `ta`, `kn`, `ml`, `en`), the backend immediately rejects the request with HTTP 400 Bad Request and an explicit error explanation. The system never fabricates synthetic translations or returns transliterated text pretending it is translation.

---

### 3. Transliteration Engine & Documented Orthographic Handling

Indic transliteration is implemented via `sanscript` from the `indic-transliteration` library, ensuring high-fidelity phonetic preservation across the 5 Brahmi-derived scripts and Roman phonetic schemes (IAST, ITRANS).

#### Detailed Handling Specifications:
1. **Vowel Signs (*Matras*)**:
   - Dependent vowel diacritics are mapped directly to corresponding target script matras.
   - Short (*hrasva*) vs. long (*deergha*) vowel lengths are strictly preserved (e.g., Telugu `ి` $\leftrightarrow$ Devanagari `ि`, Telugu `ీ` $\leftrightarrow$ Devanagari `ी`).
2. **Consonant Conjuncts (*Vatthulu* / *Samyuktaksar*) & Viramas**:
   - Consonant clusters formed via the halant/virama (e.g. `త్క`, `స్క`, `ष्ट`, `ष्ण`) undergo canonical virama-directed cluster alignment.
3. **Inherent Vowels**:
   - Brahmi consonants possess an implicit default 'a' schwa vowel. Transliteration preserves this inherent property across scripts without intrusive explicit vowel insertions.
4. **Punctuation Marks**:
   - Standard ASCII punctuation (`,`, `.`, `!`, `?`, `:`, `;`, `"`, `'`) and native Indic dandas (`।`, `॥`) pass through untouched.
5. **Numbers**:
   - Arabic numerals (`0-9`) and native Indic numerals (`౦-౯`, `०-९`) are preserved verbatim.
6. **Mixed-Script Text**:
   - Latin tokens, English technical abbreviations (`AI`, `ML`, `OCR`), and URLs embedded within Indic text are detected and bypassed untouched.
7. **Unrecognized Characters**:
   - Non-Brahmi or out-of-vocabulary unicode symbols are retained verbatim in the output stream without distortion.

---

### 4. OCR Workspace Integration & Workflow

1. **Non-Destructive Transfer**:
   - The user selects the recognized OCR block in OCR Studio and clicks **"Translate"**.
   - The system serializes the actual OCR output (`result.full_text`), detected language (`result.detected_language`), and script into `localStorage`.
   - On navigating to the Translation Studio, the text and detected source language are loaded automatically, accompanied by a visual transfer indicator.
2. **Preservation of Original OCR Output**:
   - The source text panel is strictly preserved.
   - Translation and Transliteration outputs populate independent, dedicated output panels.
   - The user can edit, copy, or download the original source text independently of downstream outputs.

---

### 5. Quality Evaluation Architecture (BLEU & chrF vs. OCR Metrics)

Translation quality is assessed using reference-based Machine Translation metrics, completely decoupled from OCR character recognition metrics:

1. **BLEU (Bilingual Evaluation Understudy)**:
   - **BLEU-1**: Modified unigram precision with brevity penalty ($BP$).
   - **BLEU-2**: Modified bigram precision with brevity penalty.
   $$BP = \begin{cases} 1 & \text{if } c > r \\ e^{(1 - r/c)} & \text{if } c \le r \end{cases}$$
2. **chrF (Character n-gram F-score)**:
   - Evaluates character 3-gram precision and recall. Particularly critical for agglutinative Indic languages (Telugu, Tamil, Kannada, Malayalam) where word-level metrics underestimate morphological overlap.
3. **Token Precision & Recall**:
   - Clipped unigram matches against human reference translation.
4. **Strict Isolation**:
   - OCR character accuracy ($1 - \text{CER}$) evaluates image-to-text recognition fidelity.
   - Machine translation accuracy evaluates semantic linguistic correspondence against human reference text.
   - IndicVision AI never displays OCR character accuracy as translation accuracy.
