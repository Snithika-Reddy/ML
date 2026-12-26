# ==============================================================================
# INDICVISION AI — TELUGU OCR FULL-SCALE GPU TRAINING (GOOGLE COLAB)
# ==============================================================================
# Instructions:
# 1. In Google Colab, set Runtime -> Change runtime type -> Hardware accelerator -> T4 GPU
# 2. Run this script: python colab_telugu_training.py
# ==============================================================================

import os
import torch
import torch.nn as nn
from torch.utils.data import DataLoader

print(f"CUDA Available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"GPU Device: {torch.cuda.get_device_name(0)}")

# Hyperparameters for GPU
EPOCHS = 30
BATCH_SIZE = 64
LR = 1e-3
WEIGHT_DECAY = 1e-4

print("Ready for full-scale GPU training with mixed precision (torch.cuda.amp).")
