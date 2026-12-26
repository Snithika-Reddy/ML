"""
PyTorch CRNN (Convolutional Recurrent Neural Network) Architecture for Indic OCR.
Backbone: 7-layer CNN with BatchNorm + LeakyReLU + MaxPool
Sequence: 2-layer Bidirectional LSTM
Output: Linear Projection to Indic Vocabulary + CTC Greedy Decoder
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import List, Tuple, Dict, Any
from backend.app.ml.vocab import IndicVocabulary, get_vocabulary

class IndicCRNN(nn.Module):
    def __init__(self, num_classes: int, in_channels: int = 1, hidden_size: int = 256):
        super(IndicCRNN, self).__init__()
        self.num_classes = num_classes

        # CNN Feature Extractor
        # Target input: (B, 1, 32, W)
        self.cnn = nn.Sequential(
            # Block 1: 32 -> 16
            nn.Conv2d(in_channels, 64, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(64),
            nn.LeakyReLU(0.2, inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2),  # 16 x W/2

            # Block 2: 16 -> 8
            nn.Conv2d(64, 128, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(128),
            nn.LeakyReLU(0.2, inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2),  # 8 x W/4

            # Block 3: 8 -> 4
            nn.Conv2d(128, 256, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(256),
            nn.LeakyReLU(0.2, inplace=True),
            nn.Conv2d(256, 256, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(256),
            nn.LeakyReLU(0.2, inplace=True),
            nn.MaxPool2d(kernel_size=(2, 1), stride=(2, 1)),  # 4 x W/4

            # Block 4: 4 -> 1
            nn.Conv2d(256, 512, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(512),
            nn.LeakyReLU(0.2, inplace=True),
            nn.MaxPool2d(kernel_size=(2, 1), stride=(2, 1)),  # 2 x W/4

            # Block 5: Conv to collapse height to 1
            nn.Conv2d(512, 512, kernel_size=(2, 1), stride=(2, 1), padding=0),  # 1 x W/4
            nn.BatchNorm2d(512),
            nn.LeakyReLU(0.2, inplace=True),
        )

        # Recurrent Sequence Modeling
        self.rnn = nn.LSTM(
            input_size=512,
            hidden_size=hidden_size,
            num_layers=2,
            bidirectional=True,
            batch_first=False,
            dropout=0.25,
        )

        # Linear Classifier to Class Probabilities
        self.fc = nn.Linear(hidden_size * 2, num_classes)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Input: (B, 1, 32, W)
        Output: (T, B, num_classes) log-probabilities for CTC
        """
        # Feature extraction
        features = self.cnn(x)  # (B, 512, 1, W')
        b, c, h, w = features.size()
        assert h == 1, f"Expected height 1, got {h}"

        features = features.squeeze(2)  # (B, 512, W')
        features = features.permute(2, 0, 1)  # (W', B, 512)

        # BiLSTM
        recurrent, _ = self.rnn(features)  # (W', B, 512)

        # Linear projection
        logits = self.fc(recurrent)  # (W', B, num_classes)
        return logits

    def decode_greedy(
        self,
        x: torch.Tensor,
        vocab: IndicVocabulary,
        min_confidence: float = 0.12
    ) -> List[Tuple[str, float, List[float]]]:
        """
        Runs forward pass and greedy CTC decoding with noise suppression.
        Tokens with softmax emission probability below min_confidence are treated as blank.
        Returns List of (decoded_text, avg_confidence, token_confidences)
        """
        self.eval()
        with torch.no_grad():
            logits = self.forward(x)  # (T, B, num_classes)
            probs = F.softmax(logits, dim=-1)  # (T, B, num_classes)
            max_probs, preds = torch.max(probs, dim=-1)  # (T, B)

            batch_size = preds.size(1)
            results = []

            for b in range(batch_size):
                token_ids = preds[:, b].tolist()
                token_probs = max_probs[:, b].tolist()

                # CTC collapse
                res_chars = []
                res_confs = []
                prev_id = -1

                for t_id, prob in zip(token_ids, token_probs):
                    if t_id != prev_id:
                        if t_id != vocab.blank_id and t_id != vocab.unk_id:
                            # Suppress low-confidence noise floor (tokens emitted purely by chance)
                            if prob >= min_confidence:
                                ch = vocab.id_to_char.get(t_id, "")
                                if ch:
                                    res_chars.append(ch)
                                    res_confs.append(round(float(prob), 4))
                        prev_id = t_id

                text = "".join(res_chars)
                avg_conf = round(float(sum(res_confs) / len(res_confs)), 4) if res_confs else 0.0
                results.append((text, avg_conf, res_confs))

            return results
