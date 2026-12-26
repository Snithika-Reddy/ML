"""
Preprocessing and Image Normalization Pipeline.
Provides deskewing, illumination correction (CLAHE), adaptive binarization,
and standardized text-line tensor formatting for neural recognition.
"""

from typing import Tuple
import cv2
import numpy as np

def deskew_image(image: np.ndarray, angle_deg: float) -> np.ndarray:
    """Rotates image around center by given angle to correct skew."""
    if abs(angle_deg) < 0.5:
        return image
    h, w = image.shape[:2]
    center = (w // 2, h // 2)
    m = cv2.getRotationMatrix2D(center, angle_deg, 1.0)
    # Determine new bounding dimension to avoid clipping
    cos = np.abs(m[0, 0])
    sin = np.abs(m[0, 1])
    new_w = int((h * sin) + (w * cos))
    new_h = int((h * cos) + (w * sin))
    m[0, 2] += (new_w / 2) - center[0]
    m[1, 2] += (new_h / 2) - center[1]
    return cv2.warpAffine(image, m, (new_w, new_h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

def enhance_contrast_clahe(gray: np.ndarray) -> np.ndarray:
    """Applies Contrast Limited Adaptive Histogram Equalization."""
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    return clahe.apply(gray)

def binarize_adaptive(gray: np.ndarray) -> np.ndarray:
    """Applies Gaussian adaptive thresholding."""
    return cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 21, 10
    )

def prepare_line_tensor(
    line_img: np.ndarray,
    target_h: int = 32,
    target_w: int = 256
) -> np.ndarray:
    """
    Resizes text line to target_h while maintaining aspect ratio,
    padding right with white pixels up to target_w, and normalizes to [-1, 1].
    Returns shape: (1, 1, target_h, target_w) float32.
    """
    if len(line_img.shape) == 3:
        gray = cv2.cvtColor(line_img, cv2.COLOR_BGR2GRAY)
    else:
        gray = line_img

    h, w = gray.shape
    if h == 0 or w == 0:
        return np.zeros((1, 1, target_h, target_w), dtype=np.float32)

    # Scale to target_h
    scale = target_h / float(h)
    new_w = int(w * scale)

    if new_w > target_w:
        resized = cv2.resize(gray, (target_w, target_h), interpolation=cv2.INTER_AREA)
    else:
        resized = cv2.resize(gray, (new_w, target_h), interpolation=cv2.INTER_AREA)
        # Pad right with white (255)
        padded = np.full((target_h, target_w), 255, dtype=np.uint8)
        padded[:, :new_w] = resized
        resized = padded

    # Normalize to [-1.0, 1.0]
    normalized = (resized.astype(np.float32) / 127.5) - 1.0
    return np.expand_dims(np.expand_dims(normalized, axis=0), axis=0)
