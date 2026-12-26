import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def test_evaluation_compare_exact_match():
    response = client.post(
        "/api/evaluation/compare",
        json={
            "ground_truth": "నమస్కారం భారతదేశం",
            "hypothesis": "నమస్కారం భారతదేశం",
            "language": "te",
            "normalization_mode": "nfc_strict"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["cer"] == 0.0
    assert data["wer"] == 0.0
    assert data["char_accuracy"] == 100.0
    assert data["word_accuracy"] == 100.0

def test_evaluation_compare_mismatch():
    response = client.post(
        "/api/evaluation/compare",
        json={
            "ground_truth": "నమస్కారం",
            "hypothesis": "నమస్కార",
            "language": "te",
            "normalization_mode": "nfc_strict"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["cer"] > 0.0
    assert data["char_edit_distance"] == 1
    assert len(data["diff_tokens"]) > 0

def test_evaluation_results_history():
    response = client.get("/api/evaluation/results")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
