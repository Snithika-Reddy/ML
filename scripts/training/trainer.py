"""
INDICVISION AI — Telugu OCR Training Engine.
Supports CRNN and Transformer architectures, AdamW optimization, Cosine Annealing,
Early Stopping on Validation CER, Checkpoint Saving, Resume Support, and Device Detection.
"""

import os
import time
import json
import random
from pathlib import Path
from typing import Dict, List, Tuple, Any, Optional
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
import numpy as np
import Levenshtein

from backend.app.ml.vocab import IndicVocabulary, get_vocabulary
from scripts.training.dataset import TeluguOCRDataset, pad_collate_fn
from scripts.training.models.crnn import IndicCRNN
from scripts.training.models.transformer_recognizer import TransformerOCR


def set_seed(seed: int = 42) -> None:
    """Enforces deterministic reproducibility."""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False


def calculate_metrics(predictions: List[str], ground_truths: List[str]) -> Tuple[float, float]:
    """Computes Character Error Rate (CER) and Word Error Rate (WER)."""
    total_char_dist = 0
    total_char_len = 0
    total_word_dist = 0
    total_word_len = 0

    for pred, gt in zip(predictions, ground_truths):
        pred = pred.strip()
        gt = gt.strip()

        # CER
        c_dist = Levenshtein.distance(pred, gt)
        total_char_dist += c_dist
        total_char_len += max(len(gt), 1)

        # WER
        pred_words = pred.split()
        gt_words = gt.split()
        w_dist = Levenshtein.distance(pred_words, gt_words)
        total_word_dist += w_dist
        total_word_len += max(len(gt_words), 1)

    cer = total_char_dist / max(total_char_len, 1)
    wer = total_word_dist / max(total_word_len, 1)
    return round(float(cer), 4), round(float(wer), 4)


class IndicTrainer:
    """Manages model configuration, training loops, checkpointing, and evaluation across Indic languages."""

    def __init__(
        self,
        experiment_name: str,
        lang: str = "te",
        architecture: str = "crnn",
        dataset_mode: str = "combined",
        epochs: int = 6,
        batch_size: int = 16,
        lr: float = 1e-3,
        patience: int = 5,
        output_dir: Optional[Path] = None,
        seed: int = 42,
    ):
        set_seed(seed)
        self.experiment_name = experiment_name
        self.lang = lang
        self.architecture = architecture.lower()
        self.dataset_mode = dataset_mode
        self.epochs = epochs
        self.batch_size = batch_size
        self.lr = lr
        self.patience = patience
        self.seed = seed

        # Device selection
        if torch.cuda.is_available():
            self.device = torch.device("cuda")
            self.device_name = torch.cuda.get_device_name(0)
        else:
            self.device = torch.device("cpu")
            self.device_name = "CPU (x86_64)"

        # Vocabulary dynamically loaded per language
        self.vocab = get_vocabulary(self.lang)
        self.num_classes = len(self.vocab)

        # Output directory
        if not output_dir:
            output_dir = Path(__file__).resolve().parent.parent.parent / "data" / "experiments" / experiment_name
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Instantiate model
        if self.architecture == "transformer":
            self.model = TransformerOCR(num_classes=self.num_classes, in_channels=1, d_model=256, nhead=4, num_layers=4)
        else:
            self.model = IndicCRNN(num_classes=self.num_classes, in_channels=1, hidden_size=256)

        self.model.to(self.device)

        # Loss, Optimizer & Scheduler
        self.criterion = nn.CTCLoss(blank=self.vocab.blank_id, zero_infinity=True)
        self.optimizer = torch.optim.AdamW(self.model.parameters(), lr=self.lr, weight_decay=1e-4)
        self.scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(self.optimizer, T_max=self.epochs, eta_min=1e-5)

        self.history: List[Dict[str, Any]] = []
        self.best_val_cer = float("inf")
        self.best_checkpoint_path = self.output_dir / "best_model.pt"

    def smoke_test(self, sample_batch: Dict[str, Any]) -> Dict[str, Any]:
        """
        Runs an isolated smoke test verifying:
        1. Forward pass computation
        2. CTC loss calculation
        3. Greedy decoding string output
        """
        self.model.eval()
        images = sample_batch["images"].to(self.device)
        targets = sample_batch["targets"].to(self.device)
        input_lengths = sample_batch["input_lengths"].to(self.device)
        target_lengths = sample_batch["target_lengths"].to(self.device)

        with torch.no_grad():
            logits = self.model(images)
            log_probs = logits.log_softmax(2)
            loss = self.criterion(log_probs, targets, input_lengths, target_lengths)
            decoded = self.model.decode_greedy(images, self.vocab)

        loss_val = float(loss.item()) if not (torch.isnan(loss) or torch.isinf(loss)) else -1.0
        return {
            "status": "PASSED" if loss_val >= 0 else "FAILED",
            "loss": round(loss_val, 4),
            "decoded_samples": len(decoded),
            "architecture": self.architecture,
            "vocab_size": self.num_classes,
            "language": self.lang,
        }

    def train_epoch(self, dataloader: DataLoader) -> float:
        """Executes one training epoch."""
        self.model.train()
        total_loss = 0.0
        batch_count = 0

        for batch in dataloader:
            images = batch["images"].to(self.device)
            targets = batch["targets"].to(self.device)
            input_lengths = batch["input_lengths"].to(self.device)
            target_lengths = batch["target_lengths"].to(self.device)

            self.optimizer.zero_grad()

            logits = self.model(images)  # (T, B, C)
            log_probs = logits.log_softmax(2)

            loss = self.criterion(log_probs, targets, input_lengths, target_lengths)

            if torch.isnan(loss) or torch.isinf(loss):
                continue

            loss.backward()
            nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=5.0)
            self.optimizer.step()

            total_loss += loss.item()
            batch_count += 1

        return round(total_loss / max(batch_count, 1), 4)

    def validate(self, dataloader: DataLoader) -> Tuple[float, float, float]:
        """Validates on the held-out validation set and calculates Loss, CER, and WER."""
        self.model.eval()
        total_loss = 0.0
        batch_count = 0
        all_preds: List[str] = []
        all_gts: List[str] = []

        with torch.no_grad():
            for batch in dataloader:
                images = batch["images"].to(self.device)
                targets = batch["targets"].to(self.device)
                input_lengths = batch["input_lengths"].to(self.device)
                target_lengths = batch["target_lengths"].to(self.device)

                logits = self.model(images)
                log_probs = logits.log_softmax(2)

                loss = self.criterion(log_probs, targets, input_lengths, target_lengths)
                if not (torch.isnan(loss) or torch.isinf(loss)):
                    total_loss += loss.item()
                    batch_count += 1

                # Decode greedy
                decoded_batch = self.model.decode_greedy(images, self.vocab)
                for (pred_text, conf, _), gt_text in zip(decoded_batch, batch["raw_texts"]):
                    all_preds.append(pred_text)
                    all_gts.append(gt_text)

        val_loss = round(total_loss / max(batch_count, 1), 4)
        val_cer, val_wer = calculate_metrics(all_preds, all_gts)
        return val_loss, val_cer, val_wer

    def fit(self, train_loader: DataLoader, val_loader: DataLoader) -> Dict[str, Any]:
        """Executes full training loop with early stopping."""
        print(f"\n[{self.experiment_name}] Starting training: Architecture={self.model.architecture}, Device={self.device_name}")
        patience_counter = 0

        for epoch in range(1, self.epochs + 1):
            t_epoch_start = time.perf_counter()

            train_loss = self.train_epoch(train_loader)
            val_loss, val_cer, val_wer = self.validate(val_loader)
            self.scheduler.step()

            duration = round(time.perf_counter() - t_epoch_start, 2)
            current_lr = self.optimizer.param_groups[0]["lr"]

            # GPU Memory tracking if available
            gpu_mem_mb = 0.0
            if torch.cuda.is_available():
                gpu_mem_mb = round(torch.cuda.max_memory_allocated() / (1024 * 1024), 1)

            epoch_record = {
                "epoch": epoch,
                "train_loss": train_loss,
                "val_loss": val_loss,
                "val_cer": val_cer,
                "val_wer": val_wer,
                "learning_rate": round(current_lr, 6),
                "duration_seconds": duration,
                "gpu_memory_mb": gpu_mem_mb,
            }
            self.history.append(epoch_record)

            is_best = val_cer < self.best_val_cer
            marker = "*" if is_best else " "
            print(
                f"  Epoch {epoch:02d}/{self.epochs:02d} | "
                f"Train Loss: {train_loss:.4f} | "
                f"Val Loss: {val_loss:.4f} | "
                f"Val CER: {val_cer:.4f} | "
                f"Val WER: {val_wer:.4f} | "
                f"Time: {duration}s {marker}"
            )

            # Checkpoint saving on best validation CER
            if is_best:
                self.best_val_cer = val_cer
                patience_counter = 0
                self.save_checkpoint(self.best_checkpoint_path, epoch=epoch, is_best=True)
            else:
                patience_counter += 1
                if patience_counter >= self.patience:
                    print(f"  [Early Stopping] No improvement in validation CER for {self.patience} epochs. Stopping.")
                    break

        # Save training history JSON
        history_file = self.output_dir / "training_history.json"
        with open(history_file, "w", encoding="utf-8") as f:
            json.dump({
                "experiment_name": self.experiment_name,
                "architecture": self.model.architecture,
                "best_val_cer": self.best_val_cer,
                "device": self.device_name,
                "history": self.history
            }, f, indent=2)

        return {
            "experiment_name": self.experiment_name,
            "architecture": self.model.architecture,
            "best_val_cer": self.best_val_cer,
            "best_checkpoint": str(self.best_checkpoint_path),
            "epochs_completed": len(self.history),
            "history": self.history,
        }

    def save_checkpoint(self, path: Path, epoch: int, is_best: bool = False) -> None:
        """Saves model weights, optimizer state, scheduler, and vocabulary."""
        checkpoint = {
            "epoch": epoch,
            "architecture": self.model.architecture,
            "model_state_dict": self.model.state_dict(),
            "optimizer_state_dict": self.optimizer.state_dict(),
            "scheduler_state_dict": self.scheduler.state_dict(),
            "best_val_cer": self.best_val_cer,
            "num_classes": self.num_classes,
            "vocab_lang": self.lang,
            "is_best": is_best,
        }
        torch.save(checkpoint, str(path))

    def load_checkpoint(self, path: Path) -> None:
        """Loads model weights from checkpoint."""
        checkpoint = torch.load(str(path), map_location=self.device)
        self.model.load_state_dict(checkpoint["model_state_dict"])
        self.best_val_cer = checkpoint.get("best_val_cer", float("inf"))
        print(f"Loaded checkpoint from {path} (Best Val CER: {self.best_val_cer})")


class TeluguTrainer(IndicTrainer):
    """Backward-compatible wrapper for TeluguTrainer."""
    def __init__(self, *args, **kwargs):
        if "lang" not in kwargs:
            kwargs["lang"] = "te"
        super().__init__(*args, **kwargs)

