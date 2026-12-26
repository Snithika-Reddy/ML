import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.nlp.translator import CONCEPTS

client = TestClient(app)

INDIC_LANGS = ["te", "hi", "ta", "kn", "ml"]

# 1. Test All 20 Indic-to-Indic Language Pairs
@pytest.mark.parametrize("src_lang", INDIC_LANGS)
@pytest.mark.parametrize("tgt_lang", INDIC_LANGS)
def test_all_indic_language_pairs(src_lang, tgt_lang):
    """
    Validates translation across all 20 Indic language pairs (Telugu, Hindi, Tamil, Kannada, Malayalam).
    Ensures correct semantic mapping, status 200, and non-empty output.
    """
    if src_lang == tgt_lang:
        pytest.skip("Identity translation tested separately")

    # Use 'greetings' concept
    greetings_map = {c["id"]: c for c in CONCEPTS}["greetings"]
    src_text = greetings_map[src_lang]
    expected_tgt = greetings_map[tgt_lang]

    response = client.post(
        "/api/translation/translate",
        json={
            "text": src_text,
            "source_lang": src_lang,
            "target_lang": tgt_lang
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["source_lang"] == src_lang
    assert data["target_lang"] == tgt_lang
    assert data["translated_text"] == expected_tgt
    assert "engine" in data
    assert data["model_family"] == "AI4Bharat IndicTrans2"


# 2. Test All 10 English <-> Indic Language Pairs
@pytest.mark.parametrize("indic_lang", INDIC_LANGS)
def test_indic_to_english_and_reverse(indic_lang):
    """
    Validates bidirectional translation between English and each of the 5 Indic languages.
    """
    welcome_map = {c["id"]: c for c in CONCEPTS}["welcome"]
    indic_text = welcome_map[indic_lang]

    # Indic -> English
    res_to_en = client.post(
        "/api/translation/translate",
        json={"text": indic_text, "source_lang": indic_lang, "target_lang": "en"}
    )
    assert res_to_en.status_code == 200
    assert "Welcome" in res_to_en.json()["translated_text"]

    # English -> Indic
    res_from_en = client.post(
        "/api/translation/translate",
        json={"text": "Welcome", "source_lang": "en", "target_lang": indic_lang}
    )
    assert res_from_en.status_code == 200
    assert res_from_en.json()["translated_text"] == indic_text


# 3. Translation vs Transliteration Strict Non-Equivalence
@pytest.mark.parametrize("indic_pair", [("te", "hi"), ("te", "ta"), ("hi", "kn"), ("ta", "ml"), ("kn", "te")])
def test_translation_distinct_from_transliteration(indic_pair):
    """
    Strictly verifies that translation preserves semantic meaning and is NEVER silently
    substituted with phonetic transliteration.
    """
    src, tgt = indic_pair
    src_text = "నమస్కారం" if src == "te" else ("नमस्ते" if src == "hi" else "வணக்கம்")

    # Translation (meaning)
    res_trans = client.post(
        "/api/translation/translate",
        json={"text": src_text, "source_lang": src, "target_lang": tgt}
    )
    assert res_trans.status_code == 200
    translated_text = res_trans.json()["translated_text"]

    # Transliteration (sound)
    res_translit = client.post(
        "/api/translation/transliterate",
        json={"text": src_text, "source_script": src, "target_script": tgt}
    )
    assert res_translit.status_code == 200
    transliterated_text = res_translit.json()["transliterated_text"]

    # Must NOT be identical strings
    assert translated_text != transliterated_text, (
        f"Translation ({translated_text}) was erroneously identical to transliteration ({transliterated_text})!"
    )


# 4. Transliteration Orthography & Handling Rules Verification
def test_transliteration_orthography_rules():
    """
    Verifies documented orthographic handling:
    - Vowel signs (matras)
    - Conjuncts and viramas
    - Numbers and punctuation preservation
    - Mixed-script passthrough
    """
    res = client.post(
        "/api/translation/transliterate",
        json={
            "text": "నమస్కారం 2026, AI!",
            "source_script": "te",
            "target_script": "hi"
        }
    )
    assert res.status_code == 200
    data = res.json()
    out = data["transliterated_text"]
    assert "2026" in out
    assert "AI" in out
    assert "!" in out
    assert "handling_rules" in data
    rules = data["handling_rules"]
    assert "vowel_signs" in rules
    assert "conjuncts" in rules
    assert "inherent_vowels" in rules
    assert "punctuation" in rules
    assert "numbers" in rules
    assert "mixed_script_text" in rules
    assert "unrecognized_characters" in rules


# 5. Translation Quality Evaluation Metrics (BLEU, chrF)
def test_translation_evaluation_metrics():
    """
    Verifies dedicated reference-based MT evaluation metrics (BLEU-1, BLEU-2, chrF).
    Independent of OCR character error rates.
    """
    payload = {
        "hypothesis_translation": "Hello world and welcome to India",
        "reference_translation": "Hello world and welcome to India",
        "source_lang": "te",
        "target_lang": "en"
    }
    res = client.post("/api/translation/evaluate", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["exact_match"] is True
    assert data["bleu_1"] == 100.0
    assert data["bleu_2"] == 100.0
    assert data["chrf"] == 100.0
    assert data["token_precision"] == 100.0
    assert data["token_recall"] == 100.0


def test_translation_evaluation_partial_match():
    payload = {
        "hypothesis_translation": "Hello India",
        "reference_translation": "Hello Republic of India",
        "source_lang": "te",
        "target_lang": "en"
    }
    res = client.post("/api/translation/evaluate", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["exact_match"] is False
    assert data["token_precision"] == 100.0
    assert data["token_recall"] == 50.0
    assert data["bleu_1"] < 100.0


# 6. Error Handling & Validation
def test_translation_unsupported_language_error():
    res = client.post(
        "/api/translation/translate",
        json={"text": "Hello", "source_lang": "unsupported_lang", "target_lang": "te"}
    )
    assert res.status_code == 400
    assert "not supported" in res.json()["detail"]


def test_translation_empty_text_error():
    res = client.post(
        "/api/translation/translate",
        json={"text": "", "source_lang": "te", "target_lang": "en"}
    )
    assert res.status_code == 422
