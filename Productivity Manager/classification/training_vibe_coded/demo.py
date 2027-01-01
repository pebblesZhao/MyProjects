"""Demo inference for the activity classifier trained by train_model.ipynb.

Run the notebook first to create activity_classifier.joblib.
"""
from pathlib import Path
import shutil
import subprocess
import tempfile

import numpy as np
import torch
from PIL import Image
from sklearn.preprocessing import normalize
from torchvision.models import mobilenet_v3_small, MobileNet_V3_Small_Weights
import joblib

from time import sleep, perf_counter
import mss

MODEL_PATH = Path(__file__).with_name("activity_classifier.joblib")

# Recreate the same pretrained image encoder and preprocessing used during training.
_device = "cuda" if torch.cuda.is_available() else "cpu"
_weights = MobileNet_V3_Small_Weights.DEFAULT
_backbone = mobilenet_v3_small(weights=_weights).to(_device).eval()
_transform = _weights.transforms()

try:
    import pytesseract
except ImportError:
    pytesseract = None

_TESSERACT = shutil.which("tesseract")
if pytesseract is not None and _TESSERACT:
    pytesseract.pytesseract.tesseract_cmd = _TESSERACT

def _ocr(image: Image.Image) -> str:
    """Read screenshot text, using pytesseract or the Tesseract CLI."""
    rgb = image.convert("RGB")
    if pytesseract is not None:
        return pytesseract.image_to_string(rgb)
    if _TESSERACT is None:
        raise RuntimeError(
            "OCR needs Tesseract (installed) and either pytesseract or CLI access. "
            "Install pytesseract with this Python: python -m pip install pytesseract"
        )
    with tempfile.TemporaryDirectory() as temp_dir:
        image_path = Path(temp_dir) / "input.png"
        rgb.save(image_path)
        result = subprocess.run(
            [_TESSERACT, str(image_path), "stdout"], capture_output=True, text=True, check=True
        )
        return result.stdout

if not MODEL_PATH.exists():
    raise FileNotFoundError(f"{MODEL_PATH} not found. Run train_model.ipynb first.")
_artifact = joblib.load(MODEL_PATH)

def _image_embedding(image: Image.Image) -> np.ndarray:
    x = _transform(image.convert("RGB")).unsqueeze(0).to(_device)
    with torch.inference_mode():
        return _backbone.features(x).mean((2, 3)).squeeze().cpu().numpy()

def predict_activity(
    image: Image.Image, foreground_window_title: str, process_name: str
) -> dict[str, str]:
    """Predict activity and mode from a PIL image and foreground app context."""
    if not isinstance(image, Image.Image):
        raise TypeError("image must be a PIL.Image.Image")
    visual = normalize(_image_embedding(image).reshape(1, -1))
    ocr_text = _ocr(image)
    text = f"{foreground_window_title or ''} {process_name or ''} {ocr_text}"
    text_features = normalize(
        _artifact["vectorizer"].transform([text]).toarray().astype(np.float32)
    )
    features = np.hstack([visual, text_features])
    activity = _artifact["activity_encoder"].inverse_transform(
        _artifact["activity_model"].predict(features)
    )[0]
    mode = _artifact["mode_encoder"].inverse_transform(
        _artifact["mode_model"].predict(features)
    )[0]
    return {"Mode": mode, 
            "Activity": activity}

if __name__ == "__main__":
    time1 = perf_counter()
    # sleep(2)
    # sample = Image.open(Path(__file__).parent / "screenshots" / "Screenshot_1.png")
    sct = mss.MSS() # creates an instace of the mss class
    sc1 = sct.grab(sct.monitors[1]) # screncapture from primary monitor

    # sc1 are raw pixel files, not image files
    sample = Image.frombytes(
        "RGB", # color mode
        sc1.size, # image size
        sc1.rgb # actual rgb data
    )
    time2 = perf_counter()
    print(time2-time1)
    print(predict_activity(sample, "Example window title", "brave.exe"))
    print(perf_counter()-time2)

