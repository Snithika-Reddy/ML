import cv2
import numpy as np
from typing import Dict, Any, Tuple, List
from backend.app.core.config import settings


class PreprocessingService:
    @staticmethod
    def compute_diagnostics(image: np.ndarray) -> Dict[str, Any]:
        """
        Analyzes document quality: Laplacian blur, contrast score, brightness,
        Hough line skew angle, image dimensions, and character height distribution.
        Presented as diagnostic indicators, not guaranteed predictions of OCR accuracy.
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
            warnings.append("High blur detected. Recognition accuracy may be affected.")

        # 2. Contrast & Brightness
        p5 = float(np.percentile(gray, 5))
        p95 = float(np.percentile(gray, 95))
        contrast_range = p95 - p5
        contrast_score = round(contrast_range / 255.0, 3)
        mean_brightness = round(float(np.mean(gray)), 1)

        if contrast_score < 0.35:
            contrast_assessment = "low_contrast"
            warnings.append("Low contrast between text and document background.")
        elif mean_brightness > 235:
            contrast_assessment = "overexposed"
            warnings.append("Image is overexposed or washed out.")
        elif mean_brightness < 45:
            contrast_assessment = "underexposed"
            warnings.append("Image is underexposed or poorly lit.")
        else:
            contrast_assessment = "optimal"

        # 3. Estimated Skew Angle via Hough Lines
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
                        if -45 < angle_deg < 45:
                            angles.append(angle_deg)
                if angles:
                    skew_angle = round(float(np.median(angles)), 2)
        except Exception:
            skew_angle = 0.0

        if abs(skew_angle) > 2.0:
            warnings.append(f"Document skew detected ({skew_angle}°). Automatic deskew recommended.")

        # 4. Average Character Height Estimation
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(thresh, connectivity=8)

        char_heights = []
        min_h = 6
        max_h = h // 4
        for i in range(1, num_labels):
            stat_h = stats[i, cv2.CC_STAT_HEIGHT]
            stat_w = stats[i, cv2.CC_STAT_WIDTH]
            area = stats[i, cv2.CC_STAT_AREA]
            if min_h <= stat_h <= max_h and stat_w <= (w // 3) and area > 10:
                char_heights.append(stat_h)

        avg_char_height = round(float(np.median(char_heights)), 1) if char_heights else 22.0

        # 5. Resolution & Dimensions
        total_pixels = w * h
        res_mp = round(total_pixels / 1_000_000.0, 2)
        if (total_pixels >= 800 * 600 and avg_char_height >= 16) or (w >= 400 and avg_char_height >= 12):
            resolution_assessment = "high"
        elif total_pixels >= 200 * 40 and avg_char_height >= 8:
            resolution_assessment = "adequate"
        else:
            resolution_assessment = "low_resolution"
            warnings.append("Low resolution or tiny text size.")

        is_suitable = (
            blur_assessment != "severe_blur"
            and contrast_assessment != "low_contrast"
            and resolution_assessment != "low_resolution"
        )

        return {
            "image_width_px": w,
            "image_height_px": h,
            "resolution_megapixels": res_mp,
            "blur_laplacian_var": round(laplacian_var, 2),
            "blur_assessment": blur_assessment,
            "brightness_mean": mean_brightness,
            "contrast_score": contrast_score,
            "contrast_assessment": contrast_assessment,
            "estimated_skew_degrees": skew_angle,
            "estimated_avg_char_height_px": avg_char_height,
            "resolution_assessment": resolution_assessment,
            "is_suitable_for_ocr": is_suitable,
            "warnings": warnings,
            "diagnostic_notice": "Practical quality indicators. Not a guarantee of recognition accuracy.",
        }

    @staticmethod
    def deskew(image: np.ndarray, angle_deg: float) -> np.ndarray:
        """Rotates image around center by angle_deg with boundary replication."""
        if abs(angle_deg) < 0.5:
            return image
        h, w = image.shape[:2]
        center = (w // 2, h // 2)
        m = cv2.getRotationMatrix2D(center, angle_deg, 1.0)
        cos = np.abs(m[0, 0])
        sin = np.abs(m[0, 1])
        new_w = int((h * sin) + (w * cos))
        new_h = int((h * cos) + (w * sin))
        m[0, 2] += (new_w / 2) - center[0]
        m[1, 2] += (new_h / 2) - center[1]
        return cv2.warpAffine(
            image, m, (new_w, new_h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE
        )

    @staticmethod
    def enhance_for_mode(image: np.ndarray, mode: str = "printed") -> np.ndarray:
        """
        Mode-specific document conditioning:
        - 'scene': CLAHE on LAB luminance channel for lighting correction in camera/scene text
        - 'handwritten': Bilateral filter to smooth ink grain while preserving handwritten edges
        - 'scanned': Morphological opening to despeckle scanner dust artifacts
        - 'printed': Standard contrast normalization
        """
        if mode == "scene":
            if len(image.shape) == 3:
                lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
                l, a, b = cv2.split(lab)
                clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
                cl = clahe.apply(l)
                enhanced_lab = cv2.merge((cl, a, b))
                return cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2BGR)
            else:
                clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
                return clahe.apply(image)

        elif mode == "handwritten":
            # Bilateral filtering to smooth paper texture without blurring pen stroke edges
            if len(image.shape) == 3:
                return cv2.bilateralFilter(image, d=7, sigmaColor=50, sigmaSpace=50)
            else:
                return cv2.bilateralFilter(image, d=7, sigmaColor=50, sigmaSpace=50)

        elif mode == "scanned":
            # Despeckle scanned noise
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image
            kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
            despeckled = cv2.morphologyEx(gray, cv2.MORPH_OPEN, kernel)
            if len(image.shape) == 3:
                return cv2.cvtColor(despeckled, cv2.COLOR_GRAY2BGR)
            return despeckled

        return image

    @staticmethod
    def prepare_line_tensor(line_img: np.ndarray, target_h: int = 32, target_w: int = 256) -> np.ndarray:
        """Scales line image to target_h while maintaining aspect ratio, padding with 255 (white)."""
        if len(line_img.shape) == 3:
            gray = cv2.cvtColor(line_img, cv2.COLOR_BGR2GRAY)
        else:
            gray = line_img

        h, w = gray.shape
        if h == 0 or w == 0:
            return np.zeros((1, 1, target_h, target_w), dtype=np.float32)

        scale = target_h / float(h)
        new_w = int(w * scale)

        if new_w > target_w:
            resized = cv2.resize(gray, (target_w, target_h), interpolation=cv2.INTER_AREA)
        else:
            resized = cv2.resize(gray, (new_w, target_h), interpolation=cv2.INTER_AREA)
            padded = np.full((target_h, target_w), 255, dtype=np.uint8)
            padded[:, :new_w] = resized
            resized = padded

        normalized = (resized.astype(np.float32) / 127.5) - 1.0
        return np.expand_dims(np.expand_dims(normalized, axis=0), axis=0)


preprocessing_service = PreprocessingService()
