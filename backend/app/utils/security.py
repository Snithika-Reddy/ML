import re
import hashlib
import uuid
from pathlib import Path
from typing import Union

def generate_id(prefix: str = "") -> str:
    token = uuid.uuid4().hex[:12]
    return f"{prefix}_{token}" if prefix else token

def sanitize_filename(filename: str) -> str:
    """
    Strips directory traversal characters, null bytes, and unsafe symbols.
    Preserves valid file extensions.
    """
    if not filename:
        return "unnamed_file"
    # Remove null bytes
    clean = filename.replace("\0", "")
    # Remove directory paths (both forward and backward slashes)
    clean = Path(clean).name
    # Keep only alphanumeric, dashes, underscores, and dots
    clean = re.sub(r"[^a-zA-Z0-9_.-]", "_", clean)
    # Prevent leading dots (hidden files) and excessive dots
    clean = clean.lstrip(".")
    if not clean:
        clean = "unnamed_file"
    return clean[:128]

def validate_path_within_directory(target_path: Union[str, Path], base_directory: Union[str, Path]) -> bool:
    """
    Prevents path traversal attacks by ensuring the target path is strictly inside the base directory.
    """
    try:
        base = Path(base_directory).resolve()
        target = Path(target_path).resolve()
        return base in target.parents or base == target
    except Exception:
        return False

def calculate_file_checksum(file_path: Union[str, Path]) -> str:
    """
    Computes SHA-256 hash of a file in streaming chunks.
    """
    path = Path(file_path)
    if not path.is_file():
        return ""
    sha256 = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            sha256.update(chunk)
    return sha256.hexdigest()
