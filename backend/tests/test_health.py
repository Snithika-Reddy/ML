import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "app_name" in data
    assert "runtime" in data
    assert "supported_languages" in data
    assert len(data["supported_languages"]) == 5
    assert "te" in data["supported_languages"]
    assert "hi" in data["supported_languages"]

def test_languages_endpoint():
    response = client.get("/api/languages")
    assert response.status_code == 200
    langs = response.json()
    assert len(langs) == 5
    for code in ["te", "hi", "ta", "kn", "ml"]:
        assert code in langs
        assert "name" in langs[code]
        assert "script" in langs[code]

def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "operational"
    assert data["api_documentation"] == "/docs"
