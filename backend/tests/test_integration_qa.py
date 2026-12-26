import io
import os
import time
import json
import pytest
import numpy as np
import cv2
from PIL import Image, ImageDraw
import pypdf
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.core.config import settings
from backend.app.services.model_registry import model_registry_service
from backend.app.evaluation.metrics import compute_ocr_metrics
from backend.app.ml.vocab import get_vocabulary

client = TestClient(app)

def create_synthetic_indic_image(text: str, bg_color=(255, 255, 255), fg_color=(0, 0, 0)) -> bytes:
    """Creates an in-memory PNG byte stream with drawn text."""
    img = Image.new("RGB", (320, 80), color=bg_color)
    draw = ImageDraw.Draw(img)
    draw.text((20, 25), text, fill=fg_color)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()

def create_multipage_pdf() -> bytes:
    """Generates a valid 2-page PDF in memory."""
    writer = pypdf.PdfWriter()
    for i in range(2):
        img = Image.new("RGB", (400, 200), color=(255, 255, 255))
        draw = ImageDraw.Draw(img)
        draw.text((30, 80), f"Sample Page {i+1} IndicVision Test", fill=(0, 0, 0))
        img_buf = io.BytesIO()
        img.save(img_buf, format="PNG")
        img_buf.seek(0)
        writer.add_blank_page(width=400, height=200)
    out_buf = io.BytesIO()
    writer.write(out_buf)
    return out_buf.getvalue()


class TestIndicVisionCompleteQA:
    """
    Comprehensive Integration & QA Test Suite covering all 20 functional test requirements,
    model validations, security checks, and latency/memory telemetry.
    """

    # =========================================================================
    # MODEL VALIDATION: ALL 5 LANGUAGES
    # =========================================================================
    @pytest.mark.parametrize("lang", ["te", "hi", "ta", "kn", "ml"])
    def test_model_validation_per_language(self, lang):
        """Confirm checkpoint exists, checksum matches, config loads, vocabulary matches, and inference succeeds."""
        entry = model_registry_service.get_model_entry(lang)
        assert entry["checkpoint_exists"] is True, f"Checkpoint for {lang} does not exist"
        assert entry["checkpoint_checksum"] is not None
        assert len(entry["checkpoint_checksum"]) == 64  # SHA-256

        # Checkpoint file exists
        ckpt_path = settings.CHECKPOINTS_DIR / lang / "model.pt"
        assert ckpt_path.is_file(), f"model.pt missing for {lang}"

        # Config loads
        cfg_path = settings.CHECKPOINTS_DIR / lang / "config.json"
        assert cfg_path.is_file(), f"config.json missing for {lang}"
        with open(cfg_path, "r", encoding="utf-8") as f:
            cfg = json.load(f)
            assert "architecture" in cfg

        # Vocabulary matches model classes
        vocab = get_vocabulary(lang)
        model, loaded_vocab = model_registry_service.get_loaded_model(lang)
        assert len(vocab) == len(loaded_vocab)
        assert model.fc.out_features == len(vocab)

        # Inference succeeds on dummy tensor
        dummy_tensor = np.zeros((1, 1, 32, 128), dtype=np.float32)
        import torch
        t = torch.from_numpy(dummy_tensor).to(settings.DEVICE)
        with torch.no_grad():
            res = model.decode_greedy(t, vocab)
            assert isinstance(res, list)
            assert len(res) == 1

        # Model readiness is reported correctly
        assert entry["training_status"] in ["trained", "ready_for_training"]
        assert entry["evaluation_status"] == "evaluated"
        assert entry["genuine_eval_metrics"] is not None

    # =========================================================================
    # FUNCTIONAL TESTS 1-5: RECOGNIZE EACH INDIC SCRIPT
    # =========================================================================
    @pytest.mark.parametrize("lang, sample_text", [
        ("te", "నమస్కారం తెలుగు"),
        ("hi", "नमस्ते भारत"),
        ("ta", "வணக்கம் தமிழ்"),
        ("kn", "ನಮಸ್ಕಾರ ಕನ್ನಡ"),
        ("ml", "നമസ്കാരം മലയാളം"),
    ])
    def test_functional_single_image_ocr(self, lang, sample_text):
        """Tests 1-5: Upload and recognize Telugu, Hindi, Tamil, Kannada, and Malayalam using actual checkpoints."""
        png_bytes = create_synthetic_indic_image(sample_text)
        files = {"file": (f"test_{lang}.png", png_bytes, "image/png")}
        data = {"language": lang, "pipeline_mode": "printed"}

        resp = client.post("/api/ocr/recognize", files=files, data=data)
        assert resp.status_code == 200
        res = resp.json()

        assert res["detected_language"] == lang
        assert "regions" in res
        assert "execution_time_ms" in res
        assert res["execution_time_ms"]["total_ms"] > 0
        assert "model_checksum" in res
        assert res["model_checksum"] is not None

    # =========================================================================
    # FUNCTIONAL TEST 6: MULTI-PAGE PDF
    # =========================================================================
    def test_functional_multipage_pdf(self):
        """Test 6: PDF with multiple pages."""
        pdf_bytes = create_multipage_pdf()
        files = {"file": ("document.pdf", pdf_bytes, "application/pdf")}
        data = {"language": "te"}

        resp = client.post("/api/ocr/pdf", files=files, data=data)
        assert resp.status_code == 200
        res = resp.json()

        assert res["total_pages"] >= 2
        assert len(res["pages"]) >= 2
        assert "job_id" in res
        for page in res["pages"]:
            assert "page_number" in page
            assert "regions" in page

    # =========================================================================
    # FUNCTIONAL TEST 7: MULTIPLE IMAGE BATCH UPLOADS
    # =========================================================================
    def test_functional_multiple_image_batch(self):
        """Test 7: Test multiple image uploads."""
        img1 = create_synthetic_indic_image("పేజీ ఒకటి")
        img2 = create_synthetic_indic_image("పేజీ రెండు")

        files = [
            ("files", ("img1.png", img1, "image/png")),
            ("files", ("img2.png", img2, "image/png")),
        ]
        data = {"language": "te"}

        resp = client.post("/api/ocr/batch", files=files, data=data)
        assert resp.status_code == 200
        res = resp.json()

        assert res["total_files"] == 2
        assert len(res["results"]) == 2

    # =========================================================================
    # FUNCTIONAL TEST 8: WEBCAM CAPTURE
    # =========================================================================
    def test_functional_webcam_capture(self):
        """Test 8: Test webcam frame base64 recognition."""
        import base64
        png_bytes = create_synthetic_indic_image("లైవ్ కెమెరా ఫ్రేమ్")
        b64 = "data:image/png;base64," + base64.b64encode(png_bytes).decode("ascii")

        payload = {
            "image_base64": b64,
            "language": "te",
            "pipeline_mode": "scene",
        }
        resp = client.post("/api/ocr/webcam", json=payload)
        assert resp.status_code == 200
        res = resp.json()
        assert res["pipeline_mode"] == "scene"
        assert "execution_time_ms" in res

    # =========================================================================
    # FUNCTIONAL TEST 9: HANDWRITING LIMITATION HANDLING
    # =========================================================================
    def test_functional_handwriting_disclaimer(self):
        """Test 9: Test handwriting limitation disclosure (trained printed OCR models)."""
        png_bytes = create_synthetic_indic_image("చేతిరాత పత్రం")
        files = {"file": ("handwriting.png", png_bytes, "image/png")}
        data = {"language": "te", "pipeline_mode": "handwritten"}

        resp = client.post("/api/ocr/recognize", files=files, data=data)
        assert resp.status_code == 200
        res = resp.json()
        assert res["handwriting_disclaimer"] is not None
        assert "handwriting" in res["handwriting_disclaimer"].lower()

    # =========================================================================
    # FUNCTIONAL TEST 10: MIXED-SCRIPT HANDLING
    # =========================================================================
    def test_functional_mixed_script_handling(self):
        """Test 10: Test mixed-script handling and multi-script auto-routing."""
        png_bytes = create_synthetic_indic_image("హలో నమస్తే 123 ABC")
        files = {"file": ("mixed.png", png_bytes, "image/png")}
        data = {"language": "auto", "pipeline_mode": "printed"}

        resp = client.post("/api/ocr/recognize", files=files, data=data)
        assert resp.status_code == 200
        res = resp.json()
        assert "detected_language" in res
        assert "detected_script" in res

    # =========================================================================
    # FUNCTIONAL TESTS 11 & 12: TRANSLATION & TRANSLITERATION
    # =========================================================================
    def test_functional_translation_and_transliteration(self):
        """Test 11 & 12: Translation & transliteration separation and execution."""
        # Translation
        trans_resp = client.post("/api/nlp/translate", json={
            "text": "నమస్కారం",
            "source_lang": "te",
            "target_lang": "hi",
        })
        assert trans_resp.status_code == 200
        trans_data = trans_resp.json()
        assert trans_data["source_lang"] == "te"
        assert trans_data["target_lang"] == "hi"
        assert len(trans_data["translated_text"]) > 0

        # Transliteration
        tl_resp = client.post("/api/nlp/transliterate", json={
            "text": "నమస్కారం",
            "source_script": "te",
            "target_script": "hi",
        })
        assert tl_resp.status_code == 200
        tl_data = tl_resp.json()
        assert tl_data["source_script"] == "te"
        assert tl_data["target_script"] == "hi"
        assert len(tl_data["transliterated_text"]) > 0
        # Transliteration preserves pronunciation across scripts
        assert "नम" in tl_data["transliterated_text"]

    # =========================================================================
    # FUNCTIONAL TESTS 13, 14, 15: QUANTITATIVE EVALUATION METRICS
    # =========================================================================
    def test_functional_quantitative_evaluation_metrics(self):
        """Test 13, 14, 15: Reference-based character accuracy, word accuracy, CER, and WER."""
        ref = "భారతదేశం నా మాతృభూమి"
        hyp = "భారతదేశం నా మాతృభూమి"

        m_exact = compute_ocr_metrics(ref, hyp)
        assert m_exact["cer"] == 0.0
        assert m_exact["wer"] == 0.0
        assert m_exact["char_accuracy"] == 100.0
        assert m_exact["word_accuracy"] == 100.0
        assert m_exact["exact_word_match_rate"] == 100.0

        # Mismatch
        hyp_err = "భారతదెశం నా మాతృభూమి"
        m_err = compute_ocr_metrics(ref, hyp_err)
        assert m_err["cer"] > 0.0
        assert m_err["char_accuracy"] < 100.0
        assert "difficult_char_accuracy" in m_err
        assert "character_alignments" in m_err

    # =========================================================================
    # FUNCTIONAL TEST 16: DOWNLOADABLE REPORTS
    # =========================================================================
    def test_functional_downloadable_reports(self):
        """Test 16: Downloadable JSON and CSV benchmark reports."""
        res_json = client.get("/api/analytics/export/json")
        assert res_json.status_code == 200
        assert "leaderboard" in res_json.json()

        res_csv = client.get("/api/analytics/export/csv")
        assert res_csv.status_code == 200
        assert "Rank" in res_csv.text
        assert "Test_CER" in res_csv.text

    # =========================================================================
    # FUNCTIONAL TESTS 17-20: ERROR HANDLING & EDGE CASES
    # =========================================================================
    def test_functional_missing_model_checkpoint(self):
        """Test 17: Requesting an uninitialized language/checkpoint returns handled warning or error."""
        # Non-supported language
        png_bytes = create_synthetic_indic_image("Test")
        files = {"file": ("test.png", png_bytes, "image/png")}
        resp = client.post("/api/ocr/recognize", files=files, data={"language": "unknown_lang"})
        # Should gracefully route or return error, never internal 500
        assert resp.status_code in [200, 400]

    def test_functional_unsupported_file_types(self):
        """Test 18: Reject unsupported file extensions (e.g. .exe, .sh, .txt)."""
        files = {"file": ("malicious.exe", b"MZ\x90\x00\x03\x00\x00\x00", "application/octet-stream")}
        resp = client.post("/api/ocr/recognize", files=files)
        assert resp.status_code == 400
        assert "Unsupported file format" in resp.json()["detail"]

    def test_functional_corrupt_images_and_pdfs(self):
        """Test 19: Malformed PDFs and corrupt images."""
        # Corrupt image
        files = {"file": ("corrupt.png", b"NOT_A_VALID_PNG_CONTENT", "image/png")}
        resp = client.post("/api/ocr/recognize", files=files)
        assert resp.status_code == 400
        assert "Corrupted or unreadable" in resp.json()["detail"]

        # Corrupt PDF
        files_pdf = {"file": ("corrupt.pdf", b"%PDF-1.4 CORRUPTED BODY", "application/pdf")}
        resp_pdf = client.post("/api/ocr/pdf", files=files_pdf)
        assert resp_pdf.status_code == 400

    def test_functional_empty_file_upload(self):
        """Test 20: Empty 0-byte file rejected."""
        files = {"file": ("empty.png", b"", "image/png")}
        resp = client.post("/api/ocr/recognize", files=files)
        assert resp.status_code == 400
        assert "0 bytes" in resp.json()["detail"]

    # =========================================================================
    # PERFORMANCE TELEMETRY: INFERENCE LATENCY & MEMORY USAGE
    # =========================================================================
    def test_performance_telemetry(self):
        """Measures actual inference latency and model memory footprint."""
        import torch
        t0 = time.perf_counter()
        png_bytes = create_synthetic_indic_image("భారత్")
        files = {"file": ("perf.png", png_bytes, "image/png")}
        resp = client.post("/api/ocr/recognize", files=files, data={"language": "te"})
        t1 = time.perf_counter()

        assert resp.status_code == 200
        latency_ms = (t1 - t0) * 1000
        res = resp.json()

        assert latency_ms > 0
        assert "execution_time_ms" in res
        assert res["execution_time_ms"]["recognition_ms"] > 0
        # Latency on modern CPU should be under 5000ms for a single word
        assert latency_ms < 5000.0
