import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def test_real_vs_synthetic_endpoint():
    """Feature 1: Real vs Synthetic data experiment comparison."""
    response = client.get("/api/analytics/real-vs-synthetic?language=te")
    assert response.status_code == 200
    data = response.json()

    assert data["language"] == "te"
    assert "independent_test_set" in data
    assert "comparable_conditions" in data
    assert len(data["experiments"]) == 3

    exp_ids = [e["experiment_id"] for e in data["experiments"]]
    assert "exp1_real_baseline" in exp_ids
    assert "exp2_synthetic_model" in exp_ids
    assert "exp3_real_plus_synthetic" in exp_ids

    for exp in data["experiments"]:
        assert "test_cer" in exp
        assert "test_wer" in exp
        assert "char_accuracy" in exp
        assert "word_accuracy" in exp
        assert "difficult_char_accuracy" in exp
        assert 0.0 <= exp["test_cer"] <= 1.0
        assert 0.0 <= exp["char_accuracy"] <= 100.0

    assert "exp1_real_baseline" in data["history_curves"]
    assert "exp2_synthetic_model" in data["history_curves"]
    assert "exp3_real_plus_synthetic" in data["history_curves"]
    assert len(data["history_curves"]["exp3_real_plus_synthetic"]) > 0


def test_robustness_sweep_endpoint():
    """Feature 2: Automated 8-distortion robustness sweep with logged parameters."""
    response = client.get("/api/analytics/robustness-sweep?language=te")
    assert response.status_code == 200
    data = response.json()

    assert data["language"] == "te"
    assert "clean_metrics" in data
    assert "cer" in data["clean_metrics"]
    assert "disclaimer" in data
    assert "genuine real-world" in data["disclaimer"].lower() or "synthetic" in data["disclaimer"].lower()

    conditions = data["conditions"]
    assert len(conditions) == 8

    expected_distortions = [
        "blur",
        "noise",
        "low_res",
        "brightness",
        "contrast",
        "rotation",
        "perspective",
        "compression",
    ]

    found_types = [c["distortion_type"] for c in conditions]
    for exp_type in expected_distortions:
        assert exp_type in found_types

    for cond in conditions:
        assert isinstance(cond["parameters"], dict)
        assert len(cond["parameters"]) > 0
        assert "cer" in cond
        assert "wer" in cond
        assert "degradation_delta_cer" in cond
        assert "resilience_score" in cond


def test_difficulty_aware_endpoint():
    """Feature 3: Difficulty-aware evaluation subsets using reproducible classification rules."""
    response = client.get("/api/analytics/difficulty-aware?language=te")
    assert response.status_code == 200
    data = response.json()

    assert data["language"] == "te"
    assert "linguistic_rules_reference" in data
    assert len(data["subsets"]) == 5

    tier_ids = [s["tier_id"] for s in data["subsets"]]
    assert "simple_words" in tier_ids
    assert "matra_heavy" in tier_ids
    assert "conjunct_heavy" in tier_ids
    assert "rare_characters" in tier_ids
    assert "complex_combinations" in tier_ids

    for subset in data["subsets"]:
        assert len(subset["classification_rule"]) > 0
        assert subset["word_count"] >= 0
        assert "cer" in subset
        assert "wer" in subset
        assert "char_accuracy" in subset
        assert "word_accuracy" in subset
        assert "recovery_rate" in subset


def test_model_comparison_endpoint():
    """Feature 4: Model comparison across architectures with unexecuted models labeled pending."""
    response = client.get("/api/analytics/model-comparison")
    assert response.status_code == 200
    data = response.json()

    assert "models" in data
    assert len(data["models"]) >= 3
    assert "comparison_disclaimer" in data

    crnn = next((m for m in data["models"] if "CRNN" in m["architecture"]), None)
    assert crnn is not None
    assert crnn["checkpoint_status"] in ["ready", "evaluated"]
    assert crnn["cer"] is not None
    assert crnn["char_accuracy"] is not None
    assert crnn["model_size_mb"] is not None

    # Unexecuted models should be marked pending with null metrics (not fabricated zero)
    pending_models = [m for m in data["models"] if m["checkpoint_status"] == "pending"]
    assert len(pending_models) >= 2
    for pm in pending_models:
        assert pm["cer"] is None
        assert pm["wer"] is None
        assert "Pending" in pm["compatibility_note"] or "planned" in pm["compatibility_note"].lower()


def test_language_leaderboard_endpoint():
    """Feature 5: Language leaderboard across 5 Indic languages with verified metrics."""
    response = client.get("/api/analytics/leaderboard")
    assert response.status_code == 200
    data = response.json()

    assert data["total_languages"] == 5
    assert len(data["leaderboard"]) == 5
    assert "policy_note" in data

    lang_codes = [entry["language_code"] for entry in data["leaderboard"]]
    for code in ["te", "hi", "ta", "kn", "ml"]:
        assert code in lang_codes

    for entry in data["leaderboard"]:
        assert "evaluation_status" in entry
        assert "model_readiness" in entry
        assert entry["evaluation_samples_count"] > 0
        if entry["evaluation_status"] == "evaluated":
            assert entry["test_cer"] is not None
            assert entry["char_accuracy"] is not None
            assert entry["rank"] is not None
        else:
            assert entry["rank"] is None


def test_dataset_analytics_endpoint():
    """Feature 6: Dataset analytics with language counts, task splits, and provenance."""
    response = client.get("/api/analytics/dataset-analytics")
    assert response.status_code == 200
    data = response.json()

    assert "languages_summary" in data
    assert len(data["languages_summary"]) == 5
    for lang in ["te", "hi", "ta", "kn", "ml"]:
        assert lang in data["languages_summary"]
        assert data["languages_summary"][lang]["samples"] > 0

    assert "tasks_distribution" in data
    assert "printed_ocr" in data["tasks_distribution"]
    assert "scene_text" in data["tasks_distribution"]

    assert "global_split_counts" in data
    assert data["global_split_counts"]["train"] > 0
    assert data["global_split_counts"]["validation"] > 0
    assert data["global_split_counts"]["test"] > 0

    assert "real_vs_synthetic_counts" in data
    assert data["real_vs_synthetic_counts"]["real"] > 0
    assert data["real_vs_synthetic_counts"]["synthetic"] > 0

    assert "character_frequencies" in data
    assert "te" in data["character_frequencies"]
    assert len(data["character_frequencies"]["te"]) > 0

    assert "rare_characters" in data
    assert "te" in data["rare_characters"]

    assert "invalid_samples" in data
    assert isinstance(data["invalid_samples"], list)

    assert "provenance_sources" in data
    assert len(data["provenance_sources"]) >= 3

    assert "license_metadata" in data
    assert len(data["license_metadata"]) >= 2

    # Verify alias /dataset-stats also responds correctly
    alias_res = client.get("/api/analytics/dataset-stats")
    assert alias_res.status_code == 200


def test_performance_dashboard_endpoint():
    """Feature 7: Performance dashboard compilation."""
    response = client.get("/api/analytics/performance-dashboard")
    assert response.status_code == 200
    data = response.json()

    assert "leaderboard" in data
    assert "real_vs_synthetic" in data
    assert "experiments_history" in data
    assert "robustness_summary" in data
    assert "dataset_summary" in data
    assert "model_size_comparison" in data


def test_export_endpoints():
    """Feature 8: Export downloadable JSON and CSV benchmark reports."""
    # JSON Export
    json_res = client.get("/api/analytics/export/json")
    assert json_res.status_code == 200
    assert "application/json" in json_res.headers["content-type"]
    json_data = json_res.json()
    assert "report_name" in json_data
    assert "export_timestamp" in json_data
    assert "evaluation_configuration" in json_data
    assert "leaderboard" in json_data

    # CSV Export
    csv_res = client.get("/api/analytics/export/csv")
    assert csv_res.status_code == 200
    assert "text/csv" in csv_res.headers["content-type"]
    csv_content = csv_res.text
    assert "Language_Code" in csv_content
    assert "Test_CER" in csv_content
    assert "Architecture" in csv_content
    assert "Telugu" in csv_content
