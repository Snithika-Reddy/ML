import io
import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.utils.security import sanitize_filename, validate_path_within_directory
from backend.app.core.config import settings

client = TestClient(app)

def test_sanitize_filename_traversal_prevention():
    # Directory traversal patterns
    assert sanitize_filename("../../../etc/passwd") == "passwd"
    assert sanitize_filename("..\\..\\windows\\system32\\cmd.exe") == "cmd.exe"
    assert sanitize_filename(".hidden_script.sh") == "hidden_script.sh"
    assert sanitize_filename("normal_image.png") == "normal_image.png"

def test_validate_path_within_directory():
    base = settings.UPLOAD_DIR
    safe_target = base / "images" / "test.png"
    unsafe_target = base / ".." / ".." / "system.dll"

    assert validate_path_within_directory(safe_target, base) is True
    assert validate_path_within_directory(unsafe_target, base) is False

def test_unsupported_file_extension_rejection():
    fake_file = io.BytesIO(b"malicious script content")
    response = client.post(
        "/api/ocr/image",
        files={"file": ("malicious.exe", fake_file, "application/octet-stream")},
        data={"language": "te"}
    )
    assert response.status_code == 400
    assert "Unsupported file format" in response.json()["detail"]

def test_empty_file_rejection():
    empty_file = io.BytesIO(b"")
    response = client.post(
        "/api/ocr/image",
        files={"file": ("empty.png", empty_file, "image/png")},
        data={"language": "te"}
    )
    assert response.status_code == 400
    assert "empty" in response.json()["detail"]

def test_corrupt_image_rejection():
    corrupt_file = io.BytesIO(b"corrupt image bytes that cannot be decoded by opencv")
    response = client.post(
        "/api/ocr/image",
        files={"file": ("corrupt.png", corrupt_file, "image/png")},
        data={"language": "te"}
    )
    assert response.status_code == 400
    assert "Corrupted or unreadable" in response.json()["detail"]
