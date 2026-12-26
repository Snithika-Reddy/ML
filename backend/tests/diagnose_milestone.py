import sys, os
sys.path.insert(0, os.path.abspath("."))
import cv2, torch
from backend.app.services.detection_service import detection_service
from backend.app.services.model_registry import model_registry_service
from backend.app.services.preprocessing_service import preprocessing_service
from backend.app.services.script_detection_service import script_detection_service
from backend.app.core.config import settings

img_path = 'data/sample_images/highway_milestone.jpg'
if not os.path.exists(img_path):
    img_path = 'frontend/public/samples/highway_milestone.jpg'
img = cv2.imread(img_path)
print("Image shape:", img.shape)

te_model, te_vocab = model_registry_service.get_loaded_model('te')
hi_model, hi_vocab = model_registry_service.get_loaded_model('hi')

boxes = detection_service.detect_text_lines(img)

with open('scratch_boxes_test.txt', 'w', encoding='utf-8') as f:
    for i, b in enumerate(boxes):
        px, py, pw, ph = b['pixel_box']
        crop = img[py:py+ph, px:px+pw]
        route = script_detection_service.resolve_region_script(crop, requested_language='auto')
        tensor = preprocessing_service.prepare_line_tensor(crop, 32, 256)
        x_t = torch.from_numpy(tensor).to(settings.DEVICE)
        
        with torch.no_grad():
            te_pred, te_c, _ = te_model.decode_greedy(x_t, te_vocab)[0]
            hi_pred, hi_c, _ = hi_model.decode_greedy(x_t, hi_vocab)[0]
        
        f.write(f"Box {i+1} pixel_box={b['pixel_box']} routed_to={route['language']} (conf={route['confidence']}):\n")
        f.write(f"   TE (conf={te_c:.3f}): {te_pred}\n")
        f.write(f"   HI (conf={hi_c:.3f}): {hi_pred}\n")

print("Done writing scratch_boxes_test.txt")
