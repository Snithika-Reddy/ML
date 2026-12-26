"""
Computer Vision Diagnostics Engine for Document Images.
Computes Laplacian variance (blur), Michelson contrast, Hough line skew angle,
and character height distribution.
"""

from typing import Dict, Any, List, Tuple
import cv2
import numpy as np

def compute_image_diagnostics(image: np.ndarray) -> Dict[str, Any]:
    """
    Analyzes an input BGR or Grayscale image and generates quantitative diagnostics.
    """
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        h, w, _ = image.shape
    else:
        gray = image
        h, w = image.shape

    warnings: List[str] = []

    # 1. Laplacian Variance for Blur
    laplacian = cv2.Laplacian(gray, cv2.CV_64F)
    laplacian_var = float(laplacian.var())
    
    if laplacian_var > 150.0:
        blur_assessment = "crisp"
    elif laplacian_var > 60.0:
        blur_assessment = "marginal"
        warnings.append("Slight image softness or motion blur detected.")
    else:
        blur_assessment = "severe_blur"
        warnings.append("High blur detected (Laplacian variance < 60). Recognition accuracy may degrade.")

    # 2. Contrast Score & Distribution
    p5 = float(np.percentile(gray, 5))
    p95 = float(np.percentile(gray, 95))
    contrast_range = p95 - p5
    contrast_score = round(contrast_range / 255.0, 3)

    mean_brightness = float(np.mean(gray))
    if contrast_score < 0.35:
        contrast_assessment = "low_contrast"
        warnings.append("Low document contrast. Background and text intensity are close.")
    elif mean_brightness > 230:
        contrast_assessment = "overexposed"
        warnings.append("Image is overexposed or bleached.")
    else:
        contrast_assessment = "optimal"

    # 3. Estimated Skew Angle via Hough Lines / Fourier / Moments
    skew_angle = 0.0
    try:
        edges = cv2.Canny(gray, 50, 150, apertureSize=3)
        lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=100, minLineLength=w // 8, maxLineGap=10)
        if lines is not None and len(lines) > 0:
            angles = []
            for line in lines:
                x1, y1, x2, y2 = line[0]
                dx = x2 - x1
                dy = y2 - y1
                if abs(dx) > 1e-3:
                    angle_deg = np.degrees(np.arctan2(dy, dx))
                    # Only consider near-horizontal lines (-45 to 45 deg)
                    if -45 < angle_deg < 45:
                        angles.append(angle_deg)
            if angles:
                median_angle = float(np.median(angles))
                skew_angle = round(median_angle, 2)
    except Exception:
        skew_angle = 0.0

    if abs(skew_angle) > 2.5:
        warnings.append(f"Document skew detected ({skew_angle}°). Automatic deskew recommended.")

    # 4. Average Character / Component Height Estimation
    # Otsu thresholding followed by connected components
    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(thresh, connectivity=8)
    
    char_heights = []
    # Filter stats to plausible text character sizes
    min_h = 6
    max_h = h // 4
    for i in range(1, num_labels):
        stat_h = stats[i, cv2.CC_STAT_HEIGHT]
        stat_w = stats[i, cv2.CC_STAT_WIDTH]
        area = stats[i, cv2.CC_STAT_AREA]
        if min_h <= stat_h <= max_h and stat_w <= (w // 3) and area > 12:
            char_heights.append(stat_h)

    if char_heights:
        avg_char_height = round(float(np.median(char_heights)), 1)
    else:
        avg_char_height = 24.0

    # 5. Resolution Assessment
    total_pixels = w * h
    if (total_pixels >= 800 * 600 and avg_char_height >= 16) or (w >= 400 and avg_char_height >= 14):
        resolution_assessment = "high"
    elif (total_pixels >= 200 * 40 and avg_char_height >= 8):
        resolution_assessment = "adequate"
    else:
        resolution_assessment = "low_resolution"
        warnings.append("Low resolution or tiny text size. Minimum character height should be > 10px.")

    # 6. Overall Suitability
    is_suitable = blur_assessment != "severe_blur" and contrast_assessment != "low_contrast" and resolution_assessment != "low_resolution"

    return {
        "blur_laplacian_var": round(laplacian_var, 2),
        "blur_assessment": blur_assessment,
        "contrast_score": contrast_score,
        "contrast_assessment": contrast_assessment,
        "estimated_skew_degrees": skew_angle,
        "estimated_avg_char_height_px": avg_char_height,
        "resolution_assessment": resolution_assessment,
        "is_suitable_for_ocr": is_suitable,
        "warnings": warnings,
    }
