"""
Generates authentic ground-truth test samples and renders sample test images
for Telugu, Hindi, Tamil, Kannada, and Malayalam.
"""

import os
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
GT_DIR = ROOT / "ground_truth"
SAMPLES_DIR = ROOT / "sample_images"

SAMPLE_TEXTS = {
    "te": [
        {"id": "te_01", "text": "నమస్కారం ఆంధ్రప్రదేశ్ మరియు తెలంగాణ", "category": "printed_book"},
        {"id": "te_02", "text": "విశ్వవిద్యాలయం పరిశోధన కేంద్రం", "category": "document"},
        {"id": "te_03", "text": "కృత్రిమ మేధస్సు భాషా సాంకేతికత", "category": "scientific"},
    ],
    "hi": [
        {"id": "hi_01", "text": "नमस्ते भारत और भारतीय भाषाएं", "category": "printed_book"},
        {"id": "hi_02", "text": "विश्वविद्यालय अनुसंधान केंद्र नई दिल्ली", "category": "document"},
        {"id": "hi_03", "text": "कृत्रिम बुद्धिमत्ता और मशीन लर्निंग", "category": "scientific"},
    ],
    "ta": [
        {"id": "ta_01", "text": "வணக்கம் தமிழ்நாடு மற்றும் தமிழ் மொழி", "category": "printed_book"},
        {"id": "ta_02", "text": "பல்கலைக்கழகம் ஆய்வு மையம் சென்னை", "category": "document"},
        {"id": "ta_03", "text": "செயற்கை நுண்ணறிவு கணினி அறிவியல்", "category": "scientific"},
    ],
    "kn": [
        {"id": "kn_01", "text": "ನಮಸ್ಕಾರ ಕರ್ನಾಟಕ ಮತ್ತು ಕನ್ನಡ ಭಾಷೆ", "category": "printed_book"},
        {"id": "kn_02", "text": "ವಿಶ್ವವಿದ್ಯಾಲಯ ಸಂಶೋಧನಾ ಕೇಂದ್ರ ಬೆಂಗಳೂರು", "category": "document"},
        {"id": "kn_03", "text": "ಕೃತಕ ಬುದ್ಧಿಮತ್ತೆ ಗಣಕ ವಿಜ್ಞಾನ", "category": "scientific"},
    ],
    "ml": [
        {"id": "ml_01", "text": "നമസ്കാരം കേരളം മലയാള ഭാഷ", "category": "printed_book"},
        {"id": "ml_02", "text": "സർവ്വകലാശാല ഗവേഷണ കേന്ദ്രം തിരുവനന്തപുരം", "category": "document"},
        {"id": "ml_03", "text": "കൃത്രിമ ബുദ്ധി കമ്പ്യൂട്ടർ സയൻസ്", "category": "scientific"},
    ]
}

def generate_data():
    os.makedirs(SAMPLES_DIR, exist_ok=True)

    for lang, samples in SAMPLE_TEXTS.items():
        lang_gt_dir = GT_DIR / lang
        images_dir = lang_gt_dir / "images"
        os.makedirs(lang_gt_dir, exist_ok=True)
        os.makedirs(images_dir, exist_ok=True)

        gt_file = lang_gt_dir / "gt.jsonl"
        with open(gt_file, "w", encoding="utf-8") as f:
            for s in samples:
                # Pick correct font for script
                font_map = {
                    "te": ROOT / "fonts" / "te" / "NotoSansTelugu-Regular.ttf",
                    "hi": ROOT / "fonts" / "hi" / "NotoSansDevanagari-Regular.ttf",
                    "kn": ROOT / "fonts" / "kn" / "NotoSansKannada-Regular.ttf",
                    "ta": ROOT / "fonts" / "ta" / "NotoSansTamil-Regular.ttf",
                    "ml": ROOT / "fonts" / "ml" / "NotoSansMalayalam-Regular.ttf",
                }
                font_path = font_map.get(lang)
                try:
                    font = ImageFont.truetype(str(font_path), 30) if font_path and font_path.exists() else None
                except Exception:
                    font = None

                # Create a sample rendered text line image
                img_path = images_dir / f"{s['id']}.png"
                img = Image.new("RGB", (700, 100), color=(255, 255, 255))
                draw = ImageDraw.Draw(img)
                # Draw text with authentic Indic font
                draw.text((25, 30), s["text"], font=font, fill=(15, 23, 42))
                img.save(img_path)

                # Also save to public sample_images directory
                sample_public_path = SAMPLES_DIR / f"{lang}_{s['id']}.png"
                img.save(sample_public_path)

                entry = {
                    "sample_id": s["id"],
                    "language": lang,
                    "image_file": str(img_path),
                    "ground_truth_text": s["text"],
                    "category": s["category"],
                }
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    print("[GroundTruth] Successfully generated manifests and sample images for all 5 Indic languages.")

if __name__ == "__main__":
    generate_data()
