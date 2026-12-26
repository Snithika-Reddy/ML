# INDICVISION AI — Beginner-to-Master Deep Learning Study Guide

**Welcome to Indic OCR & Deep Learning!**  
This guide is written especially for beginners who want to understand the foundational mathematics, deep learning concepts, and computer vision techniques powering INDICVISION AI. Every module in this repository maps directly to a concept explained below in progressive learning order.

---

## 1. Pedagogical Learning Path

```mermaid
graph LR
    Step1[1. Tensors & Arrays] --> Step2[2. Image Preprocessing & CV]
    Step2 --> Step3[3. Convolutional Neural Networks]
    Step3 --> Step4[4. Recurrent Networks & BiLSTMs]
    Step4 --> Step5[5. CTC Loss & Decoding]
    Step5 --> Step6[6. Self-Attention & Transformers]
    Step6 --> Step7[7. Unicode & Indic Orthography]
    Step7 --> Step8[8. Evaluation Metrics CER/WER]
    Step8 --> Step9[9. Downstream NLP]
```

---

## 2. Concept Explanations in Plain English

### Module 1: Tensors & Numerical Arrays
- **What is a Tensor?**  
  A tensor is simply a multi-dimensional array of numbers. A 0D tensor is a scalar (`5`), a 1D tensor is a vector (`[1, 2, 3]`), a 2D tensor is a matrix (like an image height $\times$ width), and a 4D tensor in PyTorch represents a batch of images: `[Batch_Size, Channels, Height, Width]`.
- **In INDICVISION AI**:  
  When an image of text is loaded, it is converted into a grayscale tensor `[B, 1, 32, W]`, where pixel values are normalized from $[0, 255]$ to $[-1.0, 1.0]$.
- **Free Learning Resource**: [PyTorch 60-Minute Blitz — Tensors](https://pytorch.org/tutorials/beginner/blitz/tensor_tutorial.html)

---

### Module 2: Computer Vision Diagnostics & Text Line Detection
- **Laplacian Variance for Blur**:  
  The Laplacian operator computes the 2nd derivative of an image. Sharp edges have high variance, while blurry images have low variance. In `backend/app/ml/diagnostics.py`, if variance $< 100$, the image is flagged as potentially blurry.
- **Morphological Text Line Detection**:  
  Letters in a text line are separated by tiny gaps, but words in different lines are separated by larger vertical gaps. By applying a wide, short rectangular dilation kernel ($25 \times 3$), individual letters fuse horizontally into a single continuous bounding box for each text line.
- **Free Learning Resource**: [OpenCV Python Tutorials — Morphological Operations](https://docs.opencv.org/4.x/d9/d61/tutorial_py_morphological_ops.html)

---

### Module 3: Convolutional Neural Networks (CNNs)
- **What does a CNN do?**  
  Instead of looking at the whole image at once, a CNN slides small filter matrices ($3 \times 3$ kernels) across the image to detect local features: first simple edges, then curves, loops, and finally complex Indic character components (*matras* and glyph loops).
- **Architecture in CRNN**:  
  We stack 7 convolutional layers with Batch Normalization and ReLU activations. MaxPooling downsamples the vertical height down to $1$ while preserving the horizontal time dimension $W'$.
- **Free Learning Resource**: [3Blue1Brown — But what is a Convolution?](https://www.youtube.com/watch?v=KuXjwB4LzSA)

---

### Module 4: Recurrent Neural Networks & Bidirectional LSTMs
- **Why do we need sequential models?**  
  Reading is inherently sequential. What letter comes next depends strongly on what letter came before. A standard feed-forward network has no memory; a Recurrent Neural Network (RNN) maintains a hidden state vector $h_t$ that carries past context.
- **Why Long Short-Term Memory (LSTM)?**  
  Standard RNNs suffer from vanishing gradients when sentences are long. LSTMs solve this using three gates:
  1. *Forget Gate*: What old information to discard.
  2. *Input Gate*: What new information to store in memory.
  3. *Output Gate*: What part of memory to emit as prediction.
- **Why Bidirectional (BiLSTM)?**  
  In Indic scripts, vowel signs can attach to the left (like Devanagari *chhoti-ee* `U+093F`) or right of a letter. A forward LSTM reads left-to-right, while a backward LSTM reads right-to-left. Concatenating both gives full context in both directions!
- **Free Learning Resource**: [Colah's Blog — Understanding LSTMs](https://colah.github.io/posts/2015-08-Understanding-LSTMs/)

---

### Module 5: Connectionist Temporal Classification (CTC)
- **The Core Problem**:  
  In speech recognition and text recognition, we don't know the exact horizontal pixel where each letter begins or ends. We only know the complete word transcription.
- **The CTC Solution**:  
  CTC introduces a special **blank token** (`<blank>`, index 0). For every horizontal time slice $t$, the model outputs a probability distribution over the vocabulary + blank.
- **CTC Alignment Collapse Rule**:  
  1. Consecutive duplicate characters are merged into one *unless separated by a blank*.  
     Example: `t - t - - e - - l - - u - - g - - u` $\to$ `telugu`  
     Example: `l - l` $\to$ `l` (collapsed)  
     Example: `l - <blank> - l` $\to$ `ll` (preserved double letter)
- **Decoding**:  
  - *Greedy Decoding*: At each time slice, pick the character with the highest softmax probability, then apply the collapse rule. Fast and CPU-friendly!
  - *Beam Search Decoding*: Keep the top $K$ most likely hypotheses at each step.
- **Free Learning Resource**: [Distill.pub — An Interactive Guide to Connectionist Temporal Classification](https://distill.pub/2017/ctc/)

---

### Module 6: Self-Attention & Vision Transformers (PARSeq)
- **Attention Mechanism**:  
  Instead of passing information step-by-step through an LSTM, attention allows every patch of the image to directly communicate with every other patch via Query, Key, and Value ($Q, K, V$) dot-products:
  $$\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right)V$$
- **In INDICVISION AI**:  
  Implemented in `scripts/training/models/transformer_recognizer.py` for cloud GPU fine-tuning.
- **Free Learning Resource**: [Jay Alammar — The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/)

---

### Module 7: Indic Orthography & Unicode Canonical Normalization
- **Orthographic Structure of Brahmi Scripts**:  
  Indic scripts are **alphasyllabaries** (*abugidas*), where the fundamental unit is the *akshara* (consonant + inherent vowel 'a').
  - **Matras (Vowel Signs)**: Attached to consonants (e.g., క + ా = కా).
  - **Virama / Halant**: Suppresses the inherent vowel to form consonant clusters (e.g., క + ్ + క = క్క).
  - **Shirorekha**: Horizontal headline connecting letters in Devanagari (Hindi).
- **Why Unicode Normalization is Critical**:  
  Unicode allows multiple byte representations for the same glyph. NFC (Normalization Form Canonical Composition) replaces decomposed character sequences with composite characters, guaranteeing that "క + ా" produces the exact canonical byte string across train and test sets.
- **Free Learning Resource**: [Unicode Technical Report #15 — Unicode Normalization Forms](https://unicode.org/reports/tr15/)

---

### Module 8: Evaluation Metrics (CER & WER)
- **Character Error Rate (CER)**:  
  Computed using Levenshtein distance:
  $$\text{CER} = \frac{\text{Substitutions} + \text{Deletions} + \text{Insertions}}{\text{Total Characters in Ground Truth}}$$
- **Word Error Rate (WER)**:  
  Same formula, but operating over space-separated words instead of characters.
- **Why CER is primary for Indic OCR**:  
  A single missed diacritic causes a word to be marked 100% wrong in WER, but CER accurately reflects that 9 out of 10 characters were correct.

---

### Module 9: Transliteration vs. Translation
- **Transliteration (Script Conversion)**:  
  Converts text from one script to another based on **phonetics / sound**, preserving the original language words.  
  *Example*: Telugu "నమస్కారం" $\to$ Devanagari "नमस्कारम्" or Roman English "namaskāram".
- **Translation (Language Conversion)**:  
  Converts text into words of a different language with identical **semantic meaning**.  
  *Example*: Telugu "నమస్కారం" $\to$ English "Greetings / Hello".
- **In INDICVISION AI**:  
  `backend/app/nlp/transliterator.py` handles cross-Indic script transliteration via Sanscript, while `backend/app/nlp/translator.py` handles cross-language semantic translation.

---

## 3. Recommended Study Order
1. Read **Module 1 & 2** and inspect [backend/app/ml/diagnostics.py](file:///c:/PROJECTS/ML/backend/app/ml/diagnostics.py).
2. Read **Module 3 & 4** and inspect [scripts/training/models/crnn.py](file:///c:/PROJECTS/ML/scripts/training/models/crnn.py).
3. Read **Module 5** and inspect [backend/app/ml/recognizer.py](file:///c:/PROJECTS/ML/backend/app/ml/recognizer.py).
4. Read **Module 7 & 8** and inspect [backend/app/evaluation/metrics.py](file:///c:/PROJECTS/ML/backend/app/evaluation/metrics.py).
5. Read **Module 9** and test the live Transliteration Studio on the frontend!
