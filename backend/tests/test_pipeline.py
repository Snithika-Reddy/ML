"""
Comprehensive Unit & Integration Test Suite for INDICVISION AI.
Tests: System Health, Vocabularies, Model Forward/Decode, Vision Diagnostics,
Line Detection, Evaluation Metrics (CER/WER), Transliteration, and Translation.
"""

import os
import unittest
import numpy as np
import cv2
import torch

from backend.app.ml.vocab import get_vocabulary
from backend.app.ml.diagnostics import compute_image_diagnostics
from backend.app.ml.detector import detect_text_lines
from backend.app.ml.recognizer import IndicCRNN
from backend.app.ml.model_registry import registry
from backend.app.evaluation.normalizer import normalize_indic_text
from backend.app.evaluation.metrics import compute_ocr_metrics
from backend.app.nlp.transliterator import transliterate_indic
from backend.app.nlp.translator import translate_indic

class TestIndicVisionPipeline(unittest.TestCase):

    def test_vocabularies(self):
        """Verify all 5 languages have rich Unicode vocabularies."""
        for lang in ["te", "hi", "ta", "kn", "ml"]:
            vocab = get_vocabulary(lang)
            self.assertGreater(len(vocab), 60, f"Vocabulary for {lang} should have > 60 tokens")
            self.assertEqual(vocab.blank_id, 0)
            self.assertEqual(vocab.unk_id, 1)

            # Test roundtrip encoding
            sample = "123"
            encoded = vocab.encode(sample)
            self.assertEqual(len(encoded), 3)

    def test_unicode_normalizer(self):
        """Verify strict and relaxed normalization."""
        text = "  నమస్కారం   !   "
        strict = normalize_indic_text(text, mode="nfc_strict")
        self.assertEqual(strict, "నమస్కారం !")

        relaxed = normalize_indic_text(text, mode="nfc_relaxed")
        self.assertEqual(relaxed, "నమస్కారం")

    def test_evaluation_metrics_exact_match(self):
        """CER and WER should be 0.0 for exact matches."""
        gt = "నమస్కారం భారతదేశం"
        hyp = "నమస్కారం భారతదేశం"
        res = compute_ocr_metrics(gt, hyp, language="te")
        self.assertEqual(res["cer"], 0.0)
        self.assertEqual(res["wer"], 0.0)
        self.assertEqual(res["char_accuracy"], 100.0)
        self.assertEqual(res["word_accuracy"], 100.0)

    def test_evaluation_metrics_mismatch(self):
        """CER and WER should reflect edit distances."""
        gt = "నమస్కారం"
        hyp = "నమస్కార"
        res = compute_ocr_metrics(gt, hyp, language="te")
        self.assertGreater(res["cer"], 0.0)
        self.assertLessEqual(res["char_accuracy"], 100.0)
        self.assertTrue(any(t["type"] == "delete" for t in res["diff_tokens"]))

    def test_transliteration(self):
        """Verify cross-script transliteration."""
        te_text = "నమస్కారం"
        res = transliterate_indic(te_text, "te", "hi")
        self.assertEqual(res["source_text"], te_text)
        self.assertEqual(res["transliterated_text"], "नमस्कारं")

    def test_translation(self):
        """Verify lexicon lookup and translation."""
        te_text = "నమస్కారం"
        res = translate_indic(te_text, "te", "en")
        self.assertIn("Hello", res["translated_text"])

    def test_vision_diagnostics(self):
        """Verify diagnostics calculations on dummy image."""
        dummy_img = np.full((100, 400, 3), 255, dtype=np.uint8)
        cv2.putText(dummy_img, "TEST", (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 0), 2)
        diag = compute_image_diagnostics(dummy_img)

        self.assertIn("blur_laplacian_var", diag)
        self.assertIn("contrast_score", diag)
        self.assertIn("resolution_assessment", diag)
        self.assertIn("is_suitable_for_ocr", diag)

    def test_text_line_detector(self):
        """Verify detection outputs normalized bounding boxes."""
        dummy_img = np.full((120, 500, 3), 255, dtype=np.uint8)
        cv2.putText(dummy_img, "INDIC OCR", (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 0), 2)
        boxes = detect_text_lines(dummy_img)

        self.assertGreater(len(boxes), 0)
        first_box = boxes[0]["box"]
        # Must be in 0.0..1.0 range [ymin, xmin, ymax, xmax]
        for coord in first_box:
            self.assertGreaterEqual(coord, 0.0)
            self.assertLessEqual(coord, 1.0)

    def test_crnn_forward_pass(self):
        """Verify model forward pass shape and CTC decoding."""
        vocab = get_vocabulary("te")
        model = IndicCRNN(num_classes=len(vocab))
        dummy_input = torch.randn(2, 1, 32, 256)
        logits = model(dummy_input)

        # Output shape: (T, B, num_classes) where T = 256/4 = 64
        t, b, c = logits.shape
        self.assertEqual(b, 2)
        self.assertEqual(c, len(vocab))
        self.assertEqual(t, 64)

        # Greedy decode
        decoded = model.decode_greedy(dummy_input, vocab)
        self.assertEqual(len(decoded), 2)

if __name__ == "__main__":
    unittest.main()
