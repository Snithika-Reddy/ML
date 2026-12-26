# INDICVISION AI — Model Training Strategy & Google Colab Pipeline

## 1. Overview
The training pipeline is engineered for reproducible, script-isolated deep learning on GPU environments (e.g., Google Colab, Kaggle, or cloud instances with NVIDIA T4 / A100 GPUs) while enabling local CPU-compatible checkpoint execution.

---

## 2. Models & Objectives

### 2.1 CRNN Architecture (Fast, Robust Baseline)
- **Input Dimensions**: Height $H = 32$, Variable Width $W$ (or padded batch with $W = 256 / 384$).
- **Channels**: 1 (Grayscale) or 3 (RGB), normalized to $[-1, 1]$.
- **Backbone**:
  - Conv2d(3, 64, 3, 1, 1) -> ReLU -> MaxPool2d(2, 2)
  - Conv2d(64, 128, 3, 1, 1) -> ReLU -> MaxPool2d(2, 2)
  - Conv2d(128, 256, 3, 1, 1) -> BatchNorm2d -> ReLU
  - Conv2d(256, 256, 3, 1, 1) -> ReLU -> MaxPool2d((2, 2), stride=(2, 1), padding=(0, 1))
  - Conv2d(256, 512, 3, 1, 1) -> BatchNorm2d -> ReLU
  - Conv2d(512, 512, 3, 1, 1) -> ReLU -> MaxPool2d((2, 2), stride=(2, 1), padding=(0, 1))
  - Conv2d(512, 512, 2, 1, 0) -> BatchNorm2d -> ReLU (reduces height from 2 to 1)
- **Recurrent Map**:
  - Bidirectional LSTM(512, 256, num_layers=2, batch_first=True, dropout=0.2).
- **Output Projection**:
  - Linear(512, $|V| + 1$), where $|V|$ is the language vocabulary size and index 0 is CTC Blank.
- **Loss Function**: `torch.nn.CTCLoss(blank=0, zero_infinity=True)`.

### 2.2 PARSeq (ViT Sequence Recognizer)
- **Input Dimensions**: $3 \times 32 \times 128$.
- **Backbone**: Vision Transformer patch size $4 \times 8$, 12 layers, 384 embedding dim, 6 heads.
- **Decoder**: Cross-attention over visual tokens with permuted autoregressive causal masking.
- **Objective**: Cross-Entropy loss over permutations.

---

## 3. Training Hyperparameters

| Hyperparameter | Value (CRNN) | Value (PARSeq) |
| :--- | :--- | :--- |
| **Optimizer** | AdamW | AdamW |
| **Initial Learning Rate** | $1 \times 10^{-3}$ | $7 \times 10^{-4}$ |
| **LR Scheduler** | OneCycleLR / CosineAnnealing | OneCycleLR with 10% warmup |
| **Weight Decay** | $1 \times 10^{-4}$ | $1 \times 10^{-4}$ |
| **Batch Size** | 64 (GPU) / 16 (CPU) | 64 (GPU) / 16 (CPU) |
| **Epochs** | 30 | 25 |
| **Gradient Clipping** | Max norm 5.0 | Max norm 5.0 |
| **Mixed Precision** | FP16 (torch.cuda.amp) | FP16 / BF16 |

---

## 4. Checkpoint Artifacts & Metadata Schema

Each trained model produces an immutable artifact package in `backend/models/checkpoints/{lang}/`:
```
backend/models/checkpoints/{lang}/
├── model.pt            # PyTorch state dict
├── config.json         # Architecture hyperparameters (hidden_size, vocab_size, etc.)
├── vocab.json          # Ordered token mapping: {char: index, index: char}
├── training_log.json   # Per-epoch loss, CER, WER, learning rate
└── evaluation.json     # Quantitative benchmark metrics on test holdout
```

### Checkpoint Metadata (`config.json`):
```json
{
  "model_name": "crnn_telugu_v1",
  "architecture": "CRNN",
  "language": "te",
  "script": "Telugu",
  "vocab_size": 115,
  "img_h": 32,
  "img_w": 256,
  "channels": 1,
  "hidden_size": 256,
  "trained_epochs": 30,
  "train_samples": 45000,
  "val_samples": 5000,
  "best_val_cer": 0.048,
  "best_val_wer": 0.124,
  "date_trained": "2026-10-11"
}
```

---

## 5. Google Colab GPU Execution Pipeline

A ready-to-run Jupyter Notebook is provided in `training/colab_train_pipeline.ipynb`:
1. Connects to free Colab T4 GPU runtime.
2. Clones or uploads project scripts.
3. Automatically generates synthetic text batches and downloads real datasets.
4. Executes `python training/train_crnn.py --language {te|hi|ta|kn|ml}` with GPU acceleration.
5. Evaluates checkpoints and exports zipped `.pt` weights directly for deployment into `backend/models/checkpoints/`.
