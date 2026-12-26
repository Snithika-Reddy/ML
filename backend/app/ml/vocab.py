"""
Unicode Vocabularies and Tokenizer for Indic Scripts.
Supports: Telugu (te), Hindi (hi), Tamil (ta), Kannada (kn), Malayalam (ml).
Includes CTC blank token (<blank>=0), unknown token (<unk>), and space.
"""

from typing import Dict, List, Tuple
import unicodedata

# Core shared characters: digits and standard punctuation
COMMON_CHARS = list("0123456789 .,!?-/():;\"'’‘“”₹%+=*<>_#@&[]{}|\\")

# Indic Unicode blocks (canonical characters)
INDIC_RANGES = {
    "te": (0x0C00, 0x0C7F),  # Telugu
    "hi": (0x0900, 0x097F),  # Devanagari (Hindi)
    "ta": (0x0B80, 0x0BFF),  # Tamil
    "kn": (0x0C80, 0x0CFF),  # Kannada
    "ml": (0x0D00, 0x0D7F),  # Malayalam
    "en": (0x0020, 0x007E),  # Basic Latin (English)
}

class IndicVocabulary:
    def __init__(self, lang: str):
        self.lang = lang
        self.blank_token = "<blank>"
        self.unk_token = "<unk>"
        self.space_token = " "

        chars = [self.blank_token, self.unk_token]
        # Add script-specific valid Unicode characters
        start, end = INDIC_RANGES.get(lang, (0x0900, 0x097F))
        for cp in range(start, end + 1):
            ch = chr(cp)
            # Only include characters with valid Unicode categories
            cat = unicodedata.category(ch)
            if not cat.startswith("C"):  # Skip control chars
                chars.append(ch)

        # Add digits & punctuation
        for ch in COMMON_CHARS:
            if ch not in chars:
                chars.append(ch)

        self.char_list = chars
        self.char_to_id: Dict[str, int] = {c: i for i, c in enumerate(chars)}
        self.id_to_char: Dict[int, str] = {i: c for i, c in enumerate(chars)}
        self.blank_id = 0
        self.unk_id = 1

    def __len__(self) -> int:
        return len(self.char_list)

    def encode(self, text: str) -> List[int]:
        normalized = unicodedata.normalize("NFC", text)
        return [self.char_to_id.get(c, self.unk_id) for c in normalized]

    def decode(self, ids: List[int], remove_ctc_repeats: bool = True) -> str:
        if not remove_ctc_repeats:
            return "".join([self.id_to_char.get(i, "") for i in ids if i not in (self.blank_id, self.unk_id)])

        # CTC greedy decoding: collapse duplicates and remove blanks
        res = []
        prev = -1
        for i in ids:
            if i != prev:
                if i != self.blank_id and i != self.unk_id:
                    res.append(self.id_to_char.get(i, ""))
                prev = i
        return "".join(res)


# Registry of instantiated vocabularies
_VOCAB_CACHE: Dict[str, IndicVocabulary] = {}

def get_vocabulary(lang: str) -> IndicVocabulary:
    if lang not in _VOCAB_CACHE:
        _VOCAB_CACHE[lang] = IndicVocabulary(lang)
    return _VOCAB_CACHE[lang]
