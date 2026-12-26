import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def test_list_models():
    response = client.get("/api/models")
    assert response.status_code == 200
    data = response.json()
    assert "models" in data
    assert len(data["models"]) == 5
    for m in data["models"]:
        assert "language_id" in m
        assert "architecture" in m
        assert "training_status" in m
        assert "evaluation_status" in m
        assert "checkpoint_exists" in m

def test_get_single_model():
    response = client.get("/api/models/te")
    assert response.status_code == 200
    data = response.json()
    assert data["language_id"] == "te"
    assert data["language_name"] == "Telugu"
    assert "CRNN" in data["architecture"]
    assert "vocab_config" in data

def test_get_invalid_model_returns_404():
    response = client.get("/api/models/non_existent_lang")
    assert response.status_code == 404
    assert "not recognized" in response.json()["detail"]

def test_legacy_checkpoints_endpoint():
    response = client.get("/api/models/checkpoints")
    assert response.status_code == 200
    data = response.json()
    assert "checkpoints" in data
    assert "te" in data["checkpoints"]
    assert data["checkpoints"]["te"]["has_checkpoint"] is True
