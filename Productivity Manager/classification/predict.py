



from pathlib import Path

import numpy as np
import torch
import joblib

from PIL import Image
from sklearn.preprocessing import normalize

from torchvision.models import (
    mobilenet_v3_small,
    MobileNet_V3_Small_Weights
)


# ==========================================
# CONFIGURATION
# ==========================================

ROOT = Path(__file__).resolve().parent

MODEL_PATH = ROOT / "activity_classifier.joblib"

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


# ==========================================
# LOAD TRAINED MODEL
# ==========================================

saved = joblib.load(MODEL_PATH)

activity_model = saved["activity_model"]
activity_encoder = saved["activity_encoder"]

mode_model = saved["mode_model"]
mode_encoder = saved["mode_encoder"]

vectorizer = saved["vectorizer"]


# ==========================================
# LOAD MOBILENET
# ==========================================

weights = MobileNet_V3_Small_Weights.DEFAULT

backbone = mobilenet_v3_small(
    weights=weights
).to(DEVICE).eval()

transform = weights.transforms()


# ==========================================
# FEATURE EXTRACTION
# ==========================================

def image_embedding(im: Image.Image):

    im = im.convert("RGB")

    x = transform(im).unsqueeze(0).to(DEVICE)

    with torch.inference_mode():

        embedding = backbone.features(x).mean((2, 3))

    return embedding.squeeze().cpu().numpy()


# ==========================================
# PREDICTION
# ==========================================

def predict(
    image: Image.Image,
    windows_title: str,
    process_name: str
):

    if not isinstance(image, Image.Image):
        raise TypeError("image must be a PIL Image")

    if not isinstance(windows_title, str):
        raise TypeError("windows_title must be a string")

    if not isinstance(process_name, str):
        raise TypeError("process_name must be a string")


    # Image features

    img_features = normalize(
        image_embedding(image).reshape(1, -1)
    )


    # Text features

    text = f"{windows_title} {process_name}"

    text_features = vectorizer.transform([text])


    # Combine features

    features = np.hstack([
        img_features,
        text_features.toarray()
    ])


    # Predict activity

    activity_prediction = activity_model.predict(features)

    activity = activity_encoder.inverse_transform(
        activity_prediction
    )[0]


    # Predict mode

    mode_prediction = mode_model.predict(features)

    mode = mode_encoder.inverse_transform(
        mode_prediction
    )[0]


    return {
        "Activity": activity,
        "Mode": mode
    }


