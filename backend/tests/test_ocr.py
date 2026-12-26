import io
import base64
import pytest
import numpy as np
import cv2
from PIL import Image, ImageDraw
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def create_dummy_test_image(text: str = "నమస్కారం") -> bytes:
    img = Image.new("RGB", (400, 80), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)
    draw.text((20, 25), text, fill=(0, 0, 0))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()

def test_ocr_image_endpoint():
    img_bytes = create_dummy_test_image("నమస్కారం")
    response = client.post(
        "/api/ocr/image",
        files={"file": ("test_doc.png", io.BytesIO(img_bytes), "image/png")},
        data={"language": "te", "pipeline_mode": "printed"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "job_id" in data
    assert "diagnostics" in data
    assert "regions" in data
    assert "execution_time_ms" in data
    assert data["detected_language"] == "te"

def test_ocr_recognize_legacy_alias():
    img_bytes = create_dummy_test_image("నమస్కారం")
    response = client.post(
        "/api/ocr/recognize",
        files={"file": ("test_doc.png", io.BytesIO(img_bytes), "image/png")},
        data={"language": "te"}
    )
    assert response.status_code == 200
    assert "job_id" in response.json()

def test_ocr_webcam_endpoint():
    img_bytes = create_dummy_test_image("నమస్కారం")
    b64 = "data:image/jpeg;base64," + base64.b64encode(img_bytes).decode("ascii")
    response = client.post(
        "/api/ocr/webcam",
        json={"image_base64": b64, "language": "te"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "job_id" in data
    assert data["image_name"].startswith("webcam_capture")
