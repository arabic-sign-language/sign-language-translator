"""
Step 4: evaluate the trained models on the TEST set (data the model never saw).

Prints accuracy + a per-class report, and saves a confusion matrix image
to reports/ (rows = true class, columns = predicted class).

Run (from backend/):
    python -m ml.evaluate              # both models
    python -m ml.evaluate --task letters
"""
import argparse
import json

import joblib
import matplotlib
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

from app.config import (
    LETTERS_MODEL_PATH,
    REPORTS_DIR,
    TEST_DIR,
    WORDS_LABELS_PATH,
    WORDS_MODEL_PATH,
)
from app.labels import to_arabic

matplotlib.use("Agg")  # save images without opening a window
import matplotlib.pyplot as plt  # noqa: E402


def arabic_display(text: str) -> str:
    """matplotlib draws Arabic letters disconnected; fix it if the helper libs exist."""
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        return get_display(arabic_reshaper.reshape(text))
    except ImportError:
        return text


def report(name, y_true, y_pred, labels):
    acc = accuracy_score(y_true, y_pred)
    print(f"\n===== {name}: test accuracy = {acc:.3f} ({len(y_true)} samples) =====")
    idx = list(range(len(labels)))
    print(classification_report(y_true, y_pred, labels=idx, target_names=labels, zero_division=0))

    cm = confusion_matrix(y_true, y_pred, labels=idx)
    size = max(6, len(labels) * 0.35)
    fig, ax = plt.subplots(figsize=(size, size))
    ax.imshow(cm, cmap="Blues")
    ticks = [arabic_display(to_arabic(l)) for l in labels]
    ax.set_xticks(idx, ticks, rotation=90)
    ax.set_yticks(idx, ticks)
    ax.set_xlabel("Predicted")
    ax.set_ylabel("True")
    ax.set_title(f"{name} confusion matrix (accuracy {acc:.2%})")
    for i in idx:
        for j in idx:
            if cm[i, j]:
                ax.text(j, i, cm[i, j], ha="center", va="center", fontsize=7,
                        color="white" if cm[i, j] > cm.max() / 2 else "black")
    fig.tight_layout()
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    out = REPORTS_DIR / f"confusion_{name}.png"
    fig.savefig(out, dpi=120)
    plt.close(fig)
    print(f"Confusion matrix saved to {out}")


def evaluate_letters():
    if not LETTERS_MODEL_PATH.exists():
        print("[letters] no model, skipped")
        return
    bundle = joblib.load(LETTERS_MODEL_PATH)
    model, labels = bundle["model"], list(bundle["labels"])
    df = pd.read_csv(TEST_DIR / "letters.csv")
    df = df[df["label"].astype(str).isin(labels)]
    X = df.drop(columns=["label"]).to_numpy(np.float32)
    y = np.array([labels.index(str(n)) for n in df["label"]])
    report("letters", y, model.predict(X), labels)


def evaluate_words():
    if not WORDS_MODEL_PATH.exists():
        print("[words] no model, skipped")
        return
    from tensorflow import keras

    model = keras.models.load_model(WORDS_MODEL_PATH)
    labels = json.loads(WORDS_LABELS_PATH.read_text(encoding="utf-8"))["labels"]
    d = np.load(TEST_DIR / "words.npz")
    y_pred = np.argmax(model.predict(d["X"], verbose=0), axis=1)
    report("words", d["y"], y_pred, labels)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", choices=["letters", "words", "all"], default="all")
    args = parser.parse_args()
    if args.task in ("letters", "all"):
        evaluate_letters()
    if args.task in ("words", "all"):
        evaluate_words()
