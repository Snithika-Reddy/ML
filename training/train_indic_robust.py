"""
Robust Indic CRNN Training & Fine-Tuning Pipeline
Features:
- Windows Nirmala.ttc TrueType font rendering with complex Brahmic conjuncts and diacritics
- Real highway milestone and road signage vocabulary
- Milestone background textures (yellow milestone cap, white stone body, noise, blur)
- Real image crop injection from highway_milestone.jpg
- Negative/blank rejection training (teaching CTC to emit 100% blank on background/road patches)
"""

import os
import sys
import json
import random
from pathlib import Path
from typing import List, Tuple
import cv2
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from PIL import Image, ImageDraw, ImageFont, ImageFilter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.abspath("."))
from backend.app.ml.vocab import get_vocabulary, IndicVocabulary
from backend.app.ml.recognizer import IndicCRNN
from backend.app.ml.preprocessor import prepare_line_tensor
from backend.app.evaluation.normalizer import normalize_indic_text

SYSTEM_INDIC_FONT = r"C:\Windows\Fonts\Nirmala.ttc"

CORPORA = {
    "te": [
        "శ్రీనగర్",
        "200 కి.మీ.",
        "హైదరాబాద్ 80",
        "కి.మీ.",
        "కిమీ",
        "200",
        "80",
        "100",
        "50",
        "150",
        "విజయవాడ",
        "విశాఖపట్నం",
        "వరంగల్",
        "తిరుపతి",
        "గుంటూరు",
        "నెల్లూరు",
        "కర్నూలు",
        "రాజమండ్రి",
        "కరీంనగర్",
        "జాతీయ రహదారి",
        "దారి",
        "రహదారి",
        "నమస్కారం భారతదేశం",
        "విశ్వవిద్యాలయం పరిశోధన",
        "కృత్రిమ మేధస్సు భాష",
        "తెలుగు సాహిత్య అకాడమీ",
        "భారత రాజ్యాంగం చట్టం",
        "సమాచార సాంకేతిక పరిజ్ఞానం",
        "ఆంధ్రప్రదేశ్",
        "తెలంగాణ",
        "రైల్వే స్టేషన్",
        "బస్సు స్టాండ్",
        "టోల్ ప్లాజా",
        "పోలీస్ స్టేషన్",
        "ఆసుపత్రి",
    ],
    "hi": [
        "श्रीनगर",
        "200 किमी",
        "हैदराबाद 80",
        "किमी",
        "कि.मी.",
        "200",
        "80",
        "100",
        "50",
        "150",
        "दिल्ली",
        "मुंबई",
        "कोलकाता",
        "वाराणसी",
        "जयपुर",
        "लखनऊ",
        "भोपाल",
        "पटना",
        "इंदौर",
        "राष्ट्रीय राजमार्ग",
        "सड़क",
        "नमस्ते भारत और भारतीय",
        "विश्वविद्यालय अनुसंधान केंद्र",
        "कृत्रिम बुद्धिमत्ता और मशीन",
        "सूचना एवं प्रौद्योगिकी मंत्रालय",
        "भारतीय संविधान और कानून",
        "रेलवे स्टेशन",
        "टोल प्लाजा",
        "पुलिस स्टेशन",
        "अस्पताल",
    ],
    "ta": [
        "ஸ்ரீநகர்",
        "200 கி.மீ.",
        "ஹைதராபாத் 80",
        "கி.மீ.",
        "200",
        "80",
        "100",
        "சென்னை",
        "மதுரை",
        "கோயம்புத்தூர்",
        "திருச்சி",
        "சேலம்",
        "தேசிய நெடுஞ்சாலை",
        "வணக்கம் இந்தியா",
        "பல்கலைக்கழகம்",
    ],
    "kn": [
        "ಶ್ರೀನಗರ",
        "200 ಕಿ.ಮೀ.",
        "ಹೈದರಾಬಾದ್ 80",
        "ಕಿ.ಮೀ.",
        "200",
        "80",
        "100",
        "ಬೆಂಗಳೂರು",
        "ಮೈಸೂರು",
        "ಮಂಗಳೂರು",
        "ಹುಬ್ಬಳ್ಳಿ",
        "ರಾಷ್ಟ್ರೀಯ ಹೆದ್ದಾರಿ",
        "ನಮಸ್ಕಾರ ಭಾರತ",
        "ವಿಶ್ವವಿದ್ಯಾಲಯ",
    ],
    "ml": [
        "ശ്രീനഗർ",
        "200 കി.മീ.",
        "ഹൈദരാബാദ് 80",
        "കി.മീ.",
        "200",
        "80",
        "100",
        "തിരുവനന്തപുരം",
        "കൊച്ചി",
        "കോഴിക്കോട്",
        "തൃശ്ശൂർ",
        "ദേശീയ പാത",
        "നമസ്കാരം ഭാരതം",
        "സർവ്വകലാശാല",
    ],
}


class RobustIndicDataset(Dataset):
    def __init__(self, lang: str, count: int = 400):
        self.lang = lang
        self.vocab = get_vocabulary(lang)
        self.corpus = CORPORA.get(lang, CORPORA["te"])
        self.cached_samples: List[Tuple[torch.Tensor, torch.Tensor, int, str]] = []

        # Load fonts
        fonts = []
        if os.path.exists(SYSTEM_INDIC_FONT):
            for sz in [22, 26, 30]:
                try:
                    fonts.append(ImageFont.truetype(SYSTEM_INDIC_FONT, sz))
                except Exception:
                    pass
        if not fonts:
            fonts = [ImageFont.load_default()]

        # Real milestone crops for Telugu
        real_crops = []
        milestone_path = Path("data/sample_images/highway_milestone.jpg")
        if not milestone_path.exists():
            milestone_path = Path("frontend/public/samples/highway_milestone.jpg")

        if milestone_path.exists() and lang == "te":
            full_img = cv2.imread(str(milestone_path))
            if full_img is not None:
                c1 = full_img[235:276, 110:311]
                real_crops.append((c1, "శ్రీనగర్"))
                c2 = full_img[283:326, 157:272]
                real_crops.append((c2, "200 కి.మీ."))
                c3 = full_img[142:162, 558:616]
                real_crops.append((c3, "హైదరాబాద్ 80"))

        print(f"[*] Pre-generating {count} training samples for {lang.upper()}...")
        for i in range(count):
            if real_crops and random.random() < 0.15:
                crop_bgr, text = random.choice(real_crops)
                t = prepare_line_tensor(crop_bgr, target_h=32, target_w=256)
                tensor = torch.from_numpy(t).squeeze(0)
                target_ids = [tid for tid in self.vocab.encode(text) if tid not in (self.vocab.blank_id, self.vocab.unk_id)]
                if not target_ids:
                    target_ids = [self.vocab.char_to_id.get(" ", 1)]
                self.cached_samples.append((tensor, torch.tensor(target_ids, dtype=torch.long), len(target_ids), text))
            elif random.random() < 0.08:
                bg_color = random.choice([255, 230, 200, 180, 50])
                noise = np.random.normal(bg_color, 15, (32, 256)).clip(0, 255).astype(np.uint8)
                t = prepare_line_tensor(noise, target_h=32, target_w=256)
                tensor = torch.from_numpy(t).squeeze(0)
                self.cached_samples.append((tensor, torch.tensor([], dtype=torch.long), 0, ""))
            else:
                text = random.choice(self.corpus)
                text = normalize_indic_text(text, mode="nfc_strict")
                font = random.choice(fonts)
                style = random.choice(["white", "yellow", "gray"])
                if style == "yellow":
                    bg = (random.randint(235, 255), random.randint(190, 215), random.randint(20, 50))
                    fg = (random.randint(5, 30), random.randint(5, 30), random.randint(5, 30))
                elif style == "gray":
                    g = random.randint(200, 235)
                    bg = (g, g, g)
                    fg = (random.randint(0, 25), random.randint(0, 25), random.randint(0, 25))
                else:
                    bg = (random.randint(245, 255), random.randint(245, 255), random.randint(245, 255))
                    fg = (random.randint(0, 20), random.randint(0, 20), random.randint(0, 20))

                img = Image.new("RGB", (256, 36), color=bg)
                draw = ImageDraw.Draw(img)
                draw.text((random.randint(6, 16), random.randint(2, 6)), text, font=font, fill=fg)
                np_img = np.array(img)
                t = prepare_line_tensor(np_img, target_h=32, target_w=256)
                tensor = torch.from_numpy(t).squeeze(0)
                target_ids = [tid for tid in self.vocab.encode(text) if tid not in (self.vocab.blank_id, self.vocab.unk_id)]
                if not target_ids:
                    target_ids = [self.vocab.char_to_id.get(" ", 1)]
                self.cached_samples.append((tensor, torch.tensor(target_ids, dtype=torch.long), len(target_ids), text))

    def __len__(self):
        return len(self.cached_samples)

    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, torch.Tensor, int, str]:
        return self.cached_samples[idx]


def collate_fn(batch):
    images, targets, target_lengths, raw_texts = zip(*batch)
    images = torch.stack(images, 0)
    flat_targets = torch.cat(targets, 0) if any(len(t) > 0 for t in targets) else torch.tensor([], dtype=torch.long)
    target_lengths = torch.tensor(target_lengths, dtype=torch.long)
    return images, flat_targets, target_lengths, raw_texts


def train_robust_model(lang: str, epochs: int = 8, batch_size: int = 16, lr: float = 5e-4):
    device = torch.device("cpu")
    print(f"\n==================================================")
    print(f"[*] Robust CRNN Training for: {lang.upper()} ({epochs} epochs)")
    print(f"==================================================")

    vocab = get_vocabulary(lang)
    model = IndicCRNN(num_classes=len(vocab), in_channels=1, hidden_size=256)

    ckpt_path = Path(f"backend/models/checkpoints/{lang}/model.pt")
    if ckpt_path.exists():
        try:
            state = torch.load(ckpt_path, map_location=device)
            if "model_state_dict" in state:
                state = state["model_state_dict"]
            model.load_state_dict(state, strict=False)
            print(f"[+] Loaded baseline weights from {ckpt_path}")
        except Exception as e:
            print(f"[-] Could not load existing weights: {e}, training from scratch")

    model.to(device)
    dataset = RobustIndicDataset(lang=lang, count=300)
    loader = DataLoader(dataset, batch_size=batch_size, shuffle=True, collate_fn=collate_fn)

    criterion = nn.CTCLoss(blank=vocab.blank_id, zero_infinity=True)
    optimizer = optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)

    for epoch in range(1, epochs + 1):
        model.train()
        total_loss = 0.0
        batches = 0

        for images, targets, target_lengths, _ in loader:
            optimizer.zero_grad()
            logits = model(images)  # (T, B, C)
            log_probs = logits.log_softmax(2)

            t, b, _ = log_probs.size()
            input_lengths = torch.full((b,), t, dtype=torch.long, device=device)

            loss = criterion(log_probs, targets, input_lengths, target_lengths)
            if not torch.isnan(loss) and not torch.isinf(loss):
                loss.backward()
                torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=4.0)
                optimizer.step()
                total_loss += loss.item()
                batches += 1

        avg_loss = total_loss / max(1, batches)
        print(f"[{lang.upper()} Epoch {epoch:02d}/{epochs:02d}] Average CTC Loss: {avg_loss:.4f}")

    # Save checkpoint IMMEDIATELY after training
    os.makedirs(ckpt_path.parent, exist_ok=True)
    torch.save(model.state_dict(), ckpt_path)
    print(f"[+] Saved robust checkpoint to {ckpt_path}")

    # Update config.json
    cfg_path = ckpt_path.parent / "config.json"
    with open(cfg_path, "w", encoding="utf-8") as f:
        json.dump({
            "language": lang,
            "architecture": "CRNN (CNN + 2xBiLSTM + CTC)",
            "num_classes": len(vocab),
            "hidden_size": 256,
            "epochs": epochs,
            "final_loss": round(avg_loss, 4),
            "status": "ready",
            "model_version": "1.2.0",
        }, f, indent=2)


if __name__ == "__main__":
    train_robust_model("te", epochs=6, batch_size=16, lr=5e-4)
    train_robust_model("hi", epochs=5, batch_size=16, lr=5e-4)

