import cv2
import numpy as np
from typing import List, Dict, Any, Tuple


class DetectionService:
    @staticmethod
    def detect_text_lines(
        image: np.ndarray,
        min_area: int = 150
    ) -> List[Dict[str, Any]]:
        """
        Segments document text into line regions using morphological dilation and contour clustering.
        Sorts detected regions into a sensible reading sequence (top-to-bottom, left-to-right).
        Preserves bounding box coordinates in normalized [ymin, xmin, ymax, xmax] format.
        """
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            h, w, _ = image.shape
        else:
            gray = image
            h, w = image.shape

        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        thresh = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 15, 6
        )

        kernel_w = max(9, w // 60)
        kernel_h = max(2, h // 180)
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (kernel_w, kernel_h))
        dilated = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)

        contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        raw_boxes = []
        for c in contours:
            x, y, bw, bh = cv2.boundingRect(c)
            area = bw * bh
            # Allow text lines and words without dropping wide text
            if area >= min_area and bh >= 6 and bw >= 8:
                # Filter out pure outer border covering >99% of image
                if bw >= 0.99 * w and bh >= 0.99 * h:
                    continue
                raw_boxes.append((x, y, bw, bh))

        # Apply Non-Maximum Suppression to remove overlapping duplicate boxes
        deduped_boxes = []
        for b in sorted(raw_boxes, key=lambda item: item[2] * item[3], reverse=True):
            bx, by, bw, bh = b
            overlap = False
            for dx, dy, dw, dh in deduped_boxes:
                ix = max(bx, dx)
                iy = max(by, dy)
                ix2 = min(bx + bw, dx + dw)
                iy2 = min(by + bh, dy + dh)
                if ix2 > ix and iy2 > iy:
                    inter_area = (ix2 - ix) * (iy2 - iy)
                    min_box_area = min(bw * bh, dw * dh)
                    if inter_area / max(1, min_box_area) > 0.45:
                        overlap = True
                        break
            if not overlap:
                deduped_boxes.append(b)
        raw_boxes = deduped_boxes

        if not raw_boxes:
            # Fallback to single entire canvas if no distinct text line is segmented
            return [{
                "id": "box_1",
                "box": [0.0, 0.0, 1.0, 1.0],
                "pixel_box": [0, 0, w, h],
                "reading_order_index": 1,
                "detection_method": "full_image_fallback",
            }]

        median_h = np.median([b[3] for b in raw_boxes]) if raw_boxes else 20
        line_threshold = max(10, int(median_h * 0.7))

        # 1. Sort primarily by Y coordinate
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
                # Sort current line horizontally (left-to-right) and merge close words
                current_line.sort(key=lambda item: item[0])
                merged = DetectionService._merge_adjacent_line_words(current_line)
                lines.append(merged)
                current_line = [b]
                current_y = b[1]

        if current_line:
            current_line.sort(key=lambda item: item[0])
            merged = DetectionService._merge_adjacent_line_words(current_line)
            lines.append(merged)

        # Flatten into sorted reading order
        sorted_boxes = [b for line in lines for b in line]

        results = []
        for idx, (x, y, bw, bh) in enumerate(sorted_boxes):
            ymin = round(y / float(h), 4)
            xmin = round(x / float(w), 4)
            ymax = round(min(h, y + bh) / float(h), 4)
            xmax = round(min(w, x + bw) / float(w), 4)

            results.append({
                "id": f"box_{idx + 1}",
                "box": [ymin, xmin, ymax, xmax],
                "pixel_box": [x, y, bw, bh],
                "reading_order_index": idx + 1,
                "detection_method": "morphological_line_clustering",
            })

        return results

    @staticmethod
    def _merge_adjacent_line_words(
        line_boxes: List[Tuple[int, int, int, int]]
    ) -> List[Tuple[int, int, int, int]]:
        """
        Merges adjacent bounding boxes belonging to the same horizontal text line
        (e.g., '200' and 'కి.మీ.' on a milestone).
        """
        if not line_boxes:
            return []

        merged: List[Tuple[int, int, int, int]] = []
        for b in line_boxes:
            if not merged:
                merged.append(b)
            else:
                prev_x, prev_y, prev_w, prev_h = merged[-1]
                cur_x, cur_y, cur_w, cur_h = b
                gap = cur_x - (prev_x + prev_w)
                max_h = max(prev_h, cur_h)

                # Merge if horizontal gap is small (< 1.6 * line height) and vertical baseline aligns
                if 0 <= gap <= int(1.6 * max_h):
                    new_x = prev_x
                    new_y = min(prev_y, cur_y)
                    new_w = (cur_x + cur_w) - prev_x
                    new_h = max(prev_y + prev_h, cur_y + cur_h) - new_y
                    merged[-1] = (new_x, new_y, new_w, new_h)
                else:
                    merged.append(b)

        return merged


detection_service = DetectionService()
