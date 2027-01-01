# chatgpt coded


from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import torch
import joblib
import pytesseract

from PIL import Image

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder, normalize
from sklearn.svm import LinearSVC
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score

from torchvision.models import (
    mobilenet_v3_small,
    MobileNet_V3_Small_Weights
)


# ==========================================
# CONFIGURATION
# ==========================================

ROOT = Path.cwd()

# DATASET_PATH = ROOT / "data_set.csv"
MODEL_PATH = ROOT / "activity_classifier.joblib"
ROOT = Path(__file__).resolve().parent.parent
CLASSIFICATION_DIR = ROOT / "classification"
DATASET_PATH = CLASSIFICATION_DIR / "data_set.csv"

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

print("Using device:", DEVICE)


# ==========================================
# LOAD DATASET
# ==========================================

df = pd.read_csv(DATASET_PATH)

print("Initial rows:", len(df))
print("Columns:", df.columns.tolist())


required = {
    "ScreenshotFilename",
    "WindowTitle",
    "Process",
    "Mode",
    "Activity"
}

assert required.issubset(df.columns), (
    f"Missing columns: {required - set(df.columns)}"
)

df = df.dropna(
    subset=[
        "ScreenshotFilename",
        "WindowTitle",
        "Process",
        "Activity",
        "Mode"
    ]
).reset_index(drop=True)
print("After dropna:", len(df))

# Resolve image paths

df["image_path"] = df["ScreenshotFilename"].map(
    lambda p: (ROOT / str(p)).resolve()
)

# Keep existing images

df["image_path"] = df["ScreenshotFilename"].map(
    lambda p: (CLASSIFICATION_DIR / str(p)).resolve()
)

print("After checking image paths:", len(df))
# ==========================================
# LOAD IMAGES
# ==========================================

def load_image(path):

    try:
        with Image.open(path) as im:
            return im.convert("RGB")

    except Exception as e:
        warnings.warn(f"Could not load {path}: {e}")
        return None


df["image"] = df["image_path"].map(load_image)

df = df.dropna(subset=["image"]).reset_index(drop=True)

print("After loading images:", len(df))
print("Usable rows:", len(df))


# ==========================================
# MOBILE NET FEATURE EXTRACTION
# ==========================================

weights = MobileNet_V3_Small_Weights.DEFAULT

backbone = mobilenet_v3_small(
    weights=weights
).to(DEVICE).eval()

transform = weights.transforms()


def image_embedding(im):

    try:

        if not isinstance(im, Image.Image):
            with Image.open(im) as opened:
                im = opened.convert("RGB")

        im = im.convert("RGB")

        x = transform(im).unsqueeze(0).to(DEVICE)

        with torch.inference_mode():

            embedding = backbone.features(x).mean((2, 3))

        return embedding.squeeze().cpu().numpy()

    except Exception as e:

        warnings.warn(f"Image error: {e}")

        return np.zeros(576, dtype=np.float32)


print("Extracting image features...")

imgs = normalize(
    np.vstack([
        image_embedding(im) for im in df["image"]
    ])
)


# ==========================================
# OCR FEATURE EXTRACTION
# ==========================================

def get_ocr(im):

    try:

        im = im.convert("RGB")

        max_width = 960

        if im.width > max_width:

            ratio = max_width / im.width

            new_size = (
                max_width,
                int(im.height * ratio)
            )

            im = im.resize(
                new_size,
                Image.Resampling.LANCZOS
            )

        return pytesseract.image_to_string(
            im,
            config="--psm 11"
        )

    except Exception as e:

        warnings.warn(f"OCR error: {e}")

        return ""


print("Extracting OCR text...")

ocr = [
    get_ocr(im) for im in df["image"]
]


# ==========================================
# TEXT FEATURES
# ==========================================

texts = (
    df["WindowTitle"].fillna("").astype(str)
    + " "
    + df["Process"].fillna("").astype(str)
    + " "
    + pd.Series(ocr).fillna("").astype(str)
).tolist()


# ==========================================
# TRAINING AND EVALUATION
# ==========================================

def fit_target(column, imgs, texts):

    y = df[column].astype(str).to_numpy()

    enc = LabelEncoder()
    z = enc.fit_transform(y)

    counts = pd.Series(y).value_counts()

    print(f"\n{'=' * 50}")
    print(f"Training: {column}")
    print(f"Classes: {len(enc.classes_)}")
    print(f"Samples: {len(y)}")

    # Split raw text and image features together.
    # TF-IDF is fitted only on training text.

    if len(enc.classes_) > 1 and counts.min() >= 2 and len(y) >= 5:

        indices = np.arange(len(y))

        train_idx, test_idx = train_test_split(
            indices,
            test_size=0.2,
            random_state=42,
            stratify=z
        )

        temp_vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            max_features=12000,
            sublinear_tf=True
        )

        try:

            txt_train = temp_vectorizer.fit_transform(
                [texts[i] for i in train_idx]
            )

            txt_test = temp_vectorizer.transform(
                [texts[i] for i in test_idx]
            )

            txt_train = normalize(
                txt_train.toarray().astype(np.float32)
            )

            txt_test = normalize(
                txt_test.toarray().astype(np.float32)
            )

            X_train = np.hstack([
                imgs[train_idx],
                txt_train
            ])

            X_test = np.hstack([
                imgs[test_idx],
                txt_test
            ])

            temp = LinearSVC(
                class_weight="balanced",
                random_state=42,
                max_iter=10000
            )

            temp.fit(X_train, z[train_idx])

            pred = temp.predict(X_test)

            print(
                f"\n{column} accuracy: "
                f"{accuracy_score(z[test_idx], pred):.4f}"
            )

            print(
                classification_report(
                    z[test_idx],
                    pred,
                    labels=np.arange(len(enc.classes_)),
                    target_names=enc.classes_,
                    zero_division=0
                )
            )

        except ValueError as e:

            print("Evaluation unavailable:", e)

    else:

        print(
            "Insufficient samples for reliable "
            "holdout evaluation."
        )


    # ======================================
    # FIT FINAL MODEL ON ALL DATA
    # ======================================

    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=12000,
        sublinear_tf=True
    )

    txt = normalize(
        vectorizer.fit_transform(texts)
        .toarray()
        .astype(np.float32)
    )

    X = np.hstack([
        imgs,
        txt
    ])

    model = LinearSVC(
        class_weight="balanced",
        random_state=42,
        max_iter=10000
    )

    model.fit(X, z)

    return model, enc, vectorizer


# ==========================================
# TRAIN ACTIVITY CLASSIFIER
# ==========================================

activity_model, activity_encoder, vectorizer = fit_target(
    "Activity",
    imgs,
    texts
)


# ==========================================
# TRAIN MODE CLASSIFIER
# ==========================================

mode_model, mode_encoder, _ = fit_target(
    "Mode",
    imgs,
    texts
)


# ==========================================
# PREDICTION FUNCTION
# ==========================================

def predict_activity(im, window_title, process_name):

    im = im.convert("RGB")

    # Image features

    img = image_embedding(im).reshape(1, -1)

    img = normalize(img)

    # Text features

    t = (
        f"{window_title or ''} "
        f"{process_name or ''} "
        f"{get_ocr(im)}"
    )

    tx = vectorizer.transform([t])

    tx = normalize(
        tx.toarray().astype(np.float32)
    )

    # Combine features

    features = np.hstack([
        img,
        tx
    ])

    # Predict

    activity = activity_encoder.inverse_transform(
        activity_model.predict(features)
    )[0]

    mode = mode_encoder.inverse_transform(
        mode_model.predict(features)
    )[0]

    return {
        "activity": activity,
        "mode": mode
    }


# ==========================================
# SAVE MODEL
# ==========================================

joblib.dump(
    {
        "activity_model": activity_model,
        "activity_encoder": activity_encoder,

        "mode_model": mode_model,
        "mode_encoder": mode_encoder,

        "vectorizer": vectorizer,

        "backbone_weights": "MobileNet_V3_Small_Weights.DEFAULT",
        "feature_dimension": 576
    },
    MODEL_PATH
)

print("\nSaved:", MODEL_PATH)
print("Training completed!")
