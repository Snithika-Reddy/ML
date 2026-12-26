import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.evaluation.metrics import (
    compute_ocr_metrics,
    is_indic_matra,
    is_indic_virama,
)

client = TestClient(app)

def test_indic_matra_and_virama_helpers():
    # Telugu aa-matra U+0C3E
    assert is_indic_matra("\u0C3E") is True
    # Telugu virama U+0C4D
    assert is_indic_virama("\u0C4D") is True
    # Hindi/Devanagari ee-matra U+093F
    assert is_indic_matra("\u093F") is True
    # Devanagari virama U+094D
    assert is_indic_virama("\u094D") is True
    # Standard Latin char is neither
    assert is_indic_matra("a") is False
    assert is_indic_virama("a") is False

def test_compute_ocr_metrics_exact_match():
    # Telugu phrase: నమస్కారం
    text = "నమస్కారం"
    res = compute_ocr_metrics(text, text, language="te")
    assert res["cer"] == 0.0
    assert res["char_accuracy"] == 100.0
    assert res["wer"] == 0.0
    assert res["word_accuracy"] == 100.0
    assert res["exact_word_match_rate"] == 100.0
    assert res["difficult_char_accuracy"] == 100.0
    assert res["error_categories"]["substitutions"] == 0
    assert res["error_categories"]["insertions"] == 0
    assert res["error_categories"]["deletions"] == 0

def test_compute_ocr_metrics_empty_reference():
    res = compute_ocr_metrics("", "భారత్", language="te")
    assert res["cer"] == 1.0
    assert res["char_accuracy"] == 0.0
    assert res["wer"] == 1.0
    assert res["word_accuracy"] == 0.0
    assert len(res["warnings"]) > 0

def test_compute_ocr_metrics_matra_and_virama_detection():
    # Telugu reference: కల్పన (has virama U+0C4D)
    # Hypothesis: కలాపన (substituted virama with aa-matra U+0C3E)
    ref = "కల్పన"
    hyp = "కలాపన"
    res = compute_ocr_metrics(ref, hyp, language="te")
    assert res["cer"] > 0.0
    cats = res["error_categories"]
    assert cats["conjunct_virama_errors"] > 0 or cats["vowel_sign_matra_errors"] > 0
    assert len(res["character_alignments"]) > 0
    assert len(res["word_alignments"]) == 1

def test_word_alignments_and_exact_match_rate():
    ref = "తెలుగు భాష చాలా గొప్పది"
    hyp = "తెలుగు భాష మిక్కిలి గొప్పది"
    res = compute_ocr_metrics(ref, hyp, language="te")
    assert res["total_ground_truth_words"] == 4
    assert res["exact_matched_words"] == 3
    assert res["exact_word_match_rate"] == 75.0
    assert len(res["word_alignments"]) == 4

def test_evaluation_compare_endpoint():
    payload = {
        "ground_truth": "భారతదేశం",
        "hypothesis": "భారతదెశం",
        "language": "te",
        "normalization_mode": "nfc_strict",
    }
    response = client.post("/api/evaluation/compare", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "cer" in data
    assert "char_accuracy" in data
    assert "exact_word_match_rate" in data
    assert "character_alignments" in data
    assert "word_alignments" in data
    assert "error_categories" in data

def test_dataset_evaluation_endpoint():
    payload = {
        "language": "te",
        "split": "test",
        "model_version": "1.0.0",
        "normalization_mode": "nfc_strict",
    }
    response = client.post("/api/evaluation/dataset", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["language"] == "te"
    assert "mean_cer" in data
    assert "mean_wer" in data
    assert "mean_char_accuracy" in data
    assert "total_samples_evaluated" in data
    assert "samples" in data
