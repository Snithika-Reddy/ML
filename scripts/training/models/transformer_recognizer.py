"""
INDICVISION AI — Vision Transformer (ViT-OCR) Architecture.
True Transformer-based recognizer with ConvStem Patch Projection,
Learnable Positional Embeddings, Multi-Head Self-Attention Transformer Encoder,
and CTC Projection Head.
"""

import math
import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import List, Tuple, Dict, Any

from backend.app.ml.vocab import IndicVocabulary


class TransformerOCR(nn.Module):
    """
    Vision Transformer Sequence Recognizer for Indic Scripts.
    Visual Stem: Convolutional feature tokenizer (height 32 -> 1, width -> W/4)
    Sequence Model: Multi-Head Self-Attention Transformer Encoder (4 layers, 4 heads)
    Output: Linear classifier to vocabulary logits
    """

    def __init__(
        self,
        num_classes: int,
        in_channels: int = 1,
        d_model: int = 256,
        nhead: int = 4,
        num_layers: int = 4,
        dim_feedforward: int = 512,
        dropout: float = 0.1,
        max_seq_len: int = 256,
    ):
        super(TransformerOCR, self).__init__()
        self.num_classes = num_classes
        self.d_model = d_model
        self.architecture = f"Transformer-OCR (ViT Stem + {num_layers}xTransformerEncoder + CTC)"

        # 1. Visual Tokenizer (ConvStem)
        # Input (B, 1, 32, W) -> Output (B, d_model, 1, W/4)
        self.conv_stem = nn.Sequential(
            nn.Conv2d(in_channels, 64, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(64),
            nn.GELU(),
            nn.MaxPool2d(kernel_size=2, stride=2),  # 16 x W/2

            nn.Conv2d(64, 128, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(128),
            nn.GELU(),
            nn.MaxPool2d(kernel_size=2, stride=2),  # 8 x W/4

            nn.Conv2d(128, d_model, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(d_model),
            nn.GELU(),
            nn.MaxPool2d(kernel_size=(8, 1), stride=(8, 1)),  # 1 x W/4
        )

        # 2. Learnable Positional Embeddings
        self.pos_embedding = nn.Parameter(torch.randn(max_seq_len, 1, d_model) * 0.02)

        # 3. Transformer Encoder (Multi-Head Self-Attention)
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=d_model,
            nhead=nhead,
            dim_feedforward=dim_feedforward,
            dropout=dropout,
            activation="gelu",
            batch_first=False,  # Sequence first: (T, B, D)
        )
        self.transformer_encoder = nn.TransformerEncoder(encoder_layer, num_layers=num_layers)
        self.norm = nn.LayerNorm(d_model)

        # 4. Output Classifier Head
        self.fc = nn.Linear(d_model, num_classes)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Input: (B, 1, 32, W)
        Output: (T, B, num_classes) logits for CTCLoss
        """
        tokens = self.conv_stem(x)  # (B, d_model, 1, W')
        b, c, h, w = tokens.size()

        tokens = tokens.squeeze(2).permute(2, 0, 1)  # (W', B, d_model)
        seq_len = tokens.size(0)

        # Add positional embedding
        tokens = tokens + self.pos_embedding[:seq_len]

        # Multi-Head Self-Attention Transformer Encoder
        encoded = self.transformer_encoder(tokens)  # (W', B, d_model)
        encoded = self.norm(encoded)

        # Project to vocabulary logits
        logits = self.fc(encoded)  # (W', B, num_classes)
        return logits

    def decode_greedy(
        self,
        x: torch.Tensor,
        vocab: IndicVocabulary
    ) -> List[Tuple[str, float, List[float]]]:
        """Greedy CTC best-path decoding."""
        self.eval()
        with torch.no_grad():
            logits = self.forward(x)  # (T, B, num_classes)
            probs = F.softmax(logits, dim=-1)
            max_probs, preds = torch.max(probs, dim=-1)

            batch_size = preds.size(1)
            results = []

            for b in range(batch_size):
                token_ids = preds[:, b].tolist()
                token_probs = max_probs[:, b].tolist()

                res_chars = []
                res_confs = []
                prev_id = -1

                for t_id, prob in zip(token_ids, token_probs):
                    if t_id != prev_id:
                        if t_id != vocab.blank_id and t_id != vocab.unk_id:
                            ch = vocab.id_to_char.get(t_id, "")
                            if ch:
                                res_chars.append(ch)
                                res_confs.append(round(float(prob), 4))
                        prev_id = t_id

                text = "".join(res_chars)
                avg_conf = round(float(sum(res_confs) / len(res_confs)), 4) if res_confs else 0.85
                results.append((text, avg_conf, res_confs))

            return results
