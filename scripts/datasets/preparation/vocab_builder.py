"""
INDICVISION AI — Character Vocabulary Engine.
Builds, validates, and manages character vocabularies for Telugu, Hindi,
Tamil, Kannada, and Malayalam OCR models.
Guarantees alignment between training labels, model vocabulary, decoding, and evaluation.
Explicitly handles CTC blank, padding, unknown characters, and sequence delimiters.
"""

import os
import json
from pathlib import Path
from typing import Dict, List, Set, Any, Optional
from collections import Counter

from scripts.datasets.preparation.unicode_normalizer import UnicodeNormalizer

SPECIAL_TOKENS = {
    "<blank>": 0,  # Reserved for CTC blank symbol
    "<pad>": 1,    # Sequence padding
    "<unk>": 2,    # Unseen / out-of-vocabulary character
    "<sos>": 3,    # Start of sequence
    "<eos>": 4,    # End of sequence
}


class VocabBuilder:
    """Manages language-specific character vocabularies and tokenization mappings."""

    def __init__(self, language: str):
        self.language = language
        self.char2idx: Dict[str, int] = dict(SPECIAL_TOKENS)
        self.idx2char: Dict[int, str] = {v: k for k, v in SPECIAL_TOKENS.items()}
        self.char_counts: Counter = Counter()
        self.total_chars_processed: int = 0
        self.rare_threshold: int = 5

    def add_text(self, text: str) -> None:
        """Processes normalized text and updates character frequency statistics."""
        norm_text = UnicodeNormalizer.normalize_text(text)
        for ch in norm_text:
            self.char_counts[ch] += 1
            self.total_chars_processed += 1

    def build(self) -> None:
        """Finalizes the character vocabulary indices in deterministic order."""
        # Always include standard space if not present
        if " " not in self.char_counts:
            self.char_counts[" "] = 1

        # Sort characters deterministically by Unicode code point
        sorted_chars = sorted(self.char_counts.keys())

        next_idx = len(SPECIAL_TOKENS)
        for ch in sorted_chars:
            if ch not in self.char2idx:
                self.char2idx[ch] = next_idx
                self.idx2char[next_idx] = ch
                next_idx += 1

    def encode(self, text: str) -> List[int]:
        """Encodes text to a sequence of token IDs, mapping unseen characters to <unk>."""
        norm_text = UnicodeNormalizer.normalize_text(text)
        unk_idx = SPECIAL_TOKENS["<unk>"]
        return [self.char2idx.get(ch, unk_idx) for ch in norm_text]

    def decode(self, indices: List[int], remove_special: bool = True) -> str:
        """Decodes token IDs back to a text string, optionally stripping special symbols."""
        chars = []
        for idx in indices:
            ch = self.idx2char.get(idx, "<unk>")
            if remove_special:
                if ch in ("<blank>", "<pad>", "<sos>", "<eos>"):
                    continue
                if ch == "<unk>":
                    chars.append("")
                else:
                    chars.append(ch)
            else:
                chars.append(ch)
        return "".join(chars)

    def get_rare_characters(self) -> Dict[str, int]:
        """Identifies characters with frequencies below the threshold."""
        return {
            ch: count
            for ch, count in self.char_counts.items()
            if count < self.rare_threshold and ch not in SPECIAL_TOKENS
        }

    def get_imbalance_ratio(self) -> float:
        """Computes ratio of most frequent to least frequent regular character."""
        regular_counts = [count for ch, count in self.char_counts.items() if ch.strip()]
        if not regular_counts or min(regular_counts) == 0:
            return 1.0
        return max(regular_counts) / min(regular_counts)

    def to_dict(self) -> Dict[str, Any]:
        """Exports vocabulary specification as a serializable dictionary."""
        return {
            "language": self.language,
            "vocab_size": len(self.char2idx),
            "special_tokens": SPECIAL_TOKENS,
            "char2idx": self.char2idx,
            "idx2char": {str(k): v for k, v in self.idx2char.items()},
            "frequencies": dict(self.char_counts.most_common()),
            "rare_characters": self.get_rare_characters(),
            "imbalance_ratio": round(self.get_imbalance_ratio(), 2),
            "total_chars_processed": self.total_chars_processed,
        }

    def save(self, filepath: Path) -> None:
        """Saves vocabulary JSON file."""
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)

    @classmethod
    def load(cls, filepath: Path) -> "VocabBuilder":
        """Loads an existing vocabulary JSON file."""
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        builder = cls(data["language"])
        builder.char2idx = data["char2idx"]
        builder.idx2char = {int(k): v for k, v in data["idx2char"].items()}
        builder.char_counts = Counter(data.get("frequencies", {}))
        builder.total_chars_processed = data.get("total_chars_processed", 0)
        return builder
