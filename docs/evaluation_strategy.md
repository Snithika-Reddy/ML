# INDICVISION AI — Quantitative Evaluation & Benchmark Strategy

## 1. Overview
Evaluation in INDICVISION AI adheres to research-grade standards:
- **No Mock Accuracy**: Accuracy, CER, and WER are computed strictly when reference ground-truth text is provided.
- **Unlabelled Upload Disclosure**: If a user uploads an unlabelled image without ground-truth text, the system reports token confidence only, displaying an explicit disclaimer that CER/WER cannot be computed without reference text.
- **Strict Normalization Rules**: Documented handling of Unicode NFC normalization, zero-width joiners/non-joiners, Indic combining marks (virama/halant, matras, nuktas), and whitespace.

---

## 2. Normalization Protocol

Before computing edit distances, both Ground Truth ($GT$) and Hypothesis ($P$) undergo systematic normalization:

```
Raw Text ---> [Unicode NFC Composition] 
         ---> [Standardize ZWJ / ZWNJ] 
         ---> [Whitespace Normalization]
         ---> (Optional: Punctuation & Case Filter) 
         ---> Normalized Text
```

### 2.1 Rules:
1. **Unicode NFC**:
   ```python
   import unicodedata
   text = unicodedata.normalize('NFC', text)
   ```
   Ensures composed forms (e.g., base consonant + dependent vowel) match canonical precomposed code points.
2. **Virama / Halant & Nukta Ordering**:
   Validates canonical Brahmi phonetic order: Base Consonant + Nukta (optional) + Virama + Consonant (for conjuncts).
3. **Zero-Width Characters**:
   Removes spurious `\u200B` (zero-width space). Preserves `\u200C` (ZWNJ) and `\u200D` (ZWJ) only when linguistically relevant, or strips them in normalized evaluation mode.
4. **Whitespace Normalization**:
   Replaces tabs, carriage returns, non-breaking spaces with single space `' '`. Strips leading and trailing whitespace.

---

## 3. Mathematical Metric Definitions

### 3.1 Levenshtein Distance ($D_{\text{char}}$)
The minimum number of single-character operations (insertions $I$, deletions $D$, substitutions $S$) required to change $GT$ into $P$:
$$D_{\text{char}}(GT, P) = I + D + S$$

### 3.2 Character Error Rate (CER)
$$\text{CER} = \frac{D_{\text{char}}(GT, P)}{\max(1, |GT|)}$$

### 3.3 Character Accuracy (%)
Calculated strictly per user requirement:
$$\text{Char Accuracy} = 100 \times \left(1 - \frac{D_{\text{char}}(GT, P)}{|GT|}\right)$$
*(Capped at 0% if $D_{\text{char}} > |GT|$)*.

### 3.4 Word Error Rate (WER)
Given word tokens $GT_w = \text{tokenize}(GT)$ and $P_w = \text{tokenize}(P)$:
$$\text{WER} = \frac{D_{\text{word}}(GT_w, P_w)}{\max(1, |GT_w|)}$$

### 3.5 Word Accuracy (%)
Calculated strictly per user requirement:
$$\text{Word Accuracy} = 100 \times \frac{\text{Correctly Matched Words}}{|GT_w|}$$

### 3.6 Exact Word Match Rate (%)
$$\text{Exact Match Rate} = 100 \times \frac{\sum_{i} \mathbb{I}(GT_{w,i} == P_{w,i})}{\max(1, |GT_w|)}$$

### 3.7 Difficult-Character Accuracy (%)
Measures performance specifically on vowel signs (*matras*) and consonant conjunct suppressors (*virama/halant*):
$$\text{Difficult Char Accuracy} = 100 \times \frac{\text{Correct Matras} + \text{Correct Viramas}}{\max(1, \text{Total Matras} + \text{Total Viramas})}$$

---

## 4. Character-Level Trace Alignment & Error Classification

Using Levenshtein edit operations (`equal`, `replace`, `delete`, `insert`), the evaluation engine produces:
1. **Character Alignment Stream**: Reference character $\leftrightarrow$ Predicted character with exact operation tagging.
2. **Word Alignment Table**: Word-level edit distances, edit operations, and estimated confidence scores.
3. **Orthographic Error Breakdown**:
   - Vowel-sign (*matra*) substitutions & deletions
   - Consonant-cluster (*virama*) errors
   - Rare-character dropouts
   - Condition-inferred errors (blur-related, low-resolution, contrast noise)

---

## 5. Dataset-Level Evaluation Harness

Implemented via `POST /api/evaluation/dataset`, model checkpoints are benchmarked against independent test sets (`gt.jsonl`).
Stored metrics:
- Dataset version & Model version
- Number of evaluated samples
- Mean CER, Mean WER, Mean Character Accuracy, Mean Word Accuracy, Exact Word Match Rate
- Mean CPU/GPU inference latency (ms)
- Aggregate linguistic error distributions
- Per-sample evaluation breakdown with exportable JSON reports.

