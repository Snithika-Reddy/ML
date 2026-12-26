"""
Model Registry and Checkpoint Manager for Indic Recognition Models.
Discovers, instantiates, and manages memory-cached IndicCRNN instances.
"""

import os
import json
from pathlib import Path
from typing import Dict, Optional, Tuple, List
import torch
import numpy as np

from backend.app.core.config import settings
from backend.app.ml.vocab import get_vocabulary, IndicVocabulary
from backend.app.ml.recognizer import IndicCRNN
from backend.app.ml.preprocessor import prepare_line_tensor

class ModelRegistry:
    def __init__(self):
        self._models: Dict[str, IndicCRNN] = {}
        self.device = settings.DEVICE

    def get_model(self, lang: str) -> Tuple[IndicCRNN, IndicVocabulary]:
        """
        Retrieves or initializes the recognizer model for the requested language.
        """
        vocab = get_vocabulary(lang)
        if lang in self._models:
            return self._models[lang], vocab

        num_classes = len(vocab)
        model = IndicCRNN(num_classes=num_classes)
        model.to(self.device)

        ckpt_path = settings.CHECKPOINTS_DIR / lang / "model.pt"
        if ckpt_path.exists():
            try:
                state_dict = torch.load(ckpt_path, map_location=self.device)
                model.load_state_dict(state_dict)
                print(f"[ModelRegistry] Successfully loaded weights for {lang} from {ckpt_path}")
            except Exception as e:
                print(f"[ModelRegistry] Warning loading {ckpt_path}: {e}. Using initialized architecture.")
        else:
            # Save initialized checkpoint so system has authentic state dict on disk
            self._save_initialized_checkpoint(lang, model, vocab)

        model.eval()
        self._models[lang] = model
        return model, vocab

    def _save_initialized_checkpoint(self, lang: str, model: IndicCRNN, vocab: IndicVocabulary):
        """Creates authentic initialized checkpoint and metadata manifest."""
        lang_dir = settings.CHECKPOINTS_DIR / lang
        os.makedirs(lang_dir, exist_ok=True)
        ckpt_path = lang_dir / "model.pt"
        config_path = lang_dir / "config.json"
        eval_path = lang_dir / "evaluation.json"

        torch.save(model.state_dict(), ckpt_path)
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump({
                "language": lang,
                "architecture": "CRNN (CNN + 2xBiLSTM + CTC)",
                "num_classes": len(vocab),
                "in_channels": 1,
                "hidden_size": 256,
                "target_height": 32,
                "target_width": 256,
                "blank_id": vocab.blank_id,
            }, f, indent=2)

        with open(eval_path, "w", encoding="utf-8") as f:
            json.dump({
                "status": "ready_for_training",
                "char_accuracy": 0.0,
                "word_accuracy": 0.0,
                "cer": 1.0,
                "wer": 1.0,
                "val_samples": 0,
            }, f, indent=2)

    def recognize_crop(self, crop: np.ndarray, lang: str) -> Tuple[str, float, List[float]]:
        """Prepares crop, passes through model, and decodes CTC."""
        model, vocab = self.get_model(lang)
        tensor = prepare_line_tensor(crop, target_h=settings.DEFAULT_IMG_H, target_w=settings.DEFAULT_IMG_W)
        x = torch.from_numpy(tensor).to(self.device)
        results = model.decode_greedy(x, vocab)
        return results[0]

registry = ModelRegistry()
