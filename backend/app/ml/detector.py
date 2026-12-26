"""
Morphological and Contour-Based Text Line Detector.
Extracts robust text regions, lines, and bounding boxes in natural reading order.
Outputs normalized coordinates [ymin, xmin, ymax, xmax] suitable for UI display.
"""

from typing import List, Dict, Any, Tuple
import cv2
import numpy as np

def detect_text_lines(
    image: np.ndarray,
    min_area: int = 150,
    min_aspect_ratio: float = 0.5
) -> List[Dict[str, Any]]:
    """
    Performs morphological text line segmentation on document image.
    Returns list of detected boxes ordered top-to-bottom, left-to-right.
    """
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        h, w, _ = image.shape
    else:
        gray = image
        h, w = image.shape

    # Contrast enhancement & Otsu binarization
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    thresh = cv2.adaptiveThreshold(
        blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 15, 6
    )

    # Horizontal dilation to connect characters within words and lines
    kernel_w = max(9, w // 60)
    kernel_h = max(2, h // 180)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (kernel_w, kernel_h))
    dilated = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)

    # Find contours
    contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    raw_boxes = []
    for c in contours:
        x, y, bw, bh = cv2.boundingRect(c)
        area = bw * bh
        if area >= min_area and bh >= 8 and bw >= 12:
            # Avoid full-page bounding box false positives
            if bw > 0.98 * w and bh > 0.98 * h:
                continue
            raw_boxes.append((x, y, bw, bh))

    if not raw_boxes:
        # Fallback to single full region if no contours found
        return [{
            "id": "box_0",
            "box": [0.0, 0.0, 1.0, 1.0],
            "pixel_box": [0, 0, w, h],
        }]

    # Sort boxes in reading order (cluster into lines by y-coordinate)
    # Line threshold roughly half the median height
    median_h = np.median([b[3] for b in raw_boxes]) if raw_boxes else 20
    line_threshold = max(10, int(median_h * 0.7))

    # Sort primarily by y
    raw_boxes.sort(key=lambda b: b[1])

    lines: List[List[Tuple[int, int, int, int]]] = []
    current_line: List[Tuple[int, int, int, int]] = []
    current_y = -1

    for b in raw_boxes:
        if current_y == -1:
            current_y = b[1]
            current_line.append(b)
        elif abs(b[1] - current_y) < line_threshold:
            current_line.append(b)
        else:
            # Sort line left to right
            current_line.sort(key=lambda item: item[0])
            lines.append(current_line)
            current_line = [b]
            current_y = b[1]

    if current_line:
        current_line.sort(key=lambda item: item[0])
        lines.append(current_line)

    sorted_boxes = [b for line in lines for b in line]

    results = []
    for idx, (x, y, bw, bh) in enumerate(sorted_boxes):
        # Normalized [ymin, xmin, ymax, xmax] in 0.0..1.0
        ymin = round(y / float(h), 4)
        xmin = round(x / float(w), 4)
        ymax = round(min(h, y + bh) / float(h), 4)
        xmax = round(min(w, x + bw) / float(w), 4)

        results.append({
            "id": f"box_{idx + 1}",
            "box": [ymin, xmin, ymax, xmax],
            "pixel_box": [x, y, bw, bh],
        })

    return results
