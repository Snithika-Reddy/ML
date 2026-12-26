import sys, os
sys.path.insert(0, os.path.abspath("."))
import cv2, torch
from backend.app.ml.recognizer import IndicCRNN
from backend.app.ml.vocab import get_vocabulary
from backend.app.ml.preprocessor import prepare_line_tensor
from backend.app.services.model_registry import model_registry_service

model, vocab = model_registry_service.get_loaded_model('te')
img = cv2.imread('data/sample_images/highway_milestone.jpg')
if img is None:
    img = cv2.imread('frontend/public/samples/highway_milestone.jpg')

# Crop the milestone: approx y: 220 to 320, x: 140 to 260
milestone_crop = img[220:340, 140:260]
t = prepare_line_tensor(milestone_crop, 32, 256)
x = torch.from_numpy(t)

with torch.no_grad():
    logits = model(x)
    probs = torch.softmax(logits, dim=-1)
    max_p, preds = torch.max(probs, dim=-1)

with open('scratch_logits.txt', 'w', encoding='utf-8') as f:
    f.write(f"Logits shape: {logits.shape}\n")
    for time_step in range(min(20, logits.shape[0])):
        p_step = probs[time_step, 0]
        top_v, top_idx = torch.topk(p_step, 5)
        tok_strs = []
        for i, p in zip(top_idx, top_v):
            ch = vocab.id_to_char.get(i.item(), f"<{i.item()}>")
            tok_strs.append(f"{repr(ch)}: {p.item():.4f}")
        f.write(f"t={time_step:02d}: " + ", ".join(tok_strs) + "\n")

print("Wrote scratch_logits.txt")
