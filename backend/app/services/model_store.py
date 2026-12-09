"""
Load the trained models from backend/models and run predictions.

If a model file is missing the server still starts; the endpoint for that
model just answers "model not trained yet". لو المودل مو موجود السيرفر يشتغل عادي.
"""
import json
import logging
from typing import Optional

import joblib
import numpy as np

from app.config import (
    LETTERS_MODEL_PATH,
    WORDS_LABELS_PATH,
    WORDS_MODEL_PATH,
)
from app.labels import to_arabic

log = logging.getLogger(__name__)


class ModelNotLoaded(Exception):
    """Raised when someone asks for a prediction from a model we don't have."""


def _top_k(probs: np.ndarray, labels: list, k: int = 3) -> list:
    """Return the k most likely classes as a list of dicts."""
    order = np.argsort(probs)[::-1][:k]
    return [
        {"label": labels[i], "text": to_arabic(labels[i]), "confidence": float(probs[i])}
        for i in order
    ]


class ModelStore:
    def __init__(self):
        self.letters_model = None
        self.letters_labels: list = []
        self.words_model = None
        self.words_labels: list = []
        self.words_seq_len: Optional[int] = None
        self.errors: dict = {}

    # ---------- loading ----------
    def load_all(self):
        self.errors = {}
        self._load_letters()
        self._load_words()

    def _load_letters(self):
        self.letters_model, self.letters_labels = None, []
        if not LETTERS_MODEL_PATH.exists():
            self.errors["letters"] = f"{LETTERS_MODEL_PATH.name} not found. Run: python -m ml.train_letters"
            log.warning(self.errors["letters"])
            return
        try:
            bundle = joblib.load(LETTERS_MODEL_PATH)  # saved by ml/train_letters.py
            self.letters_model = bundle["model"]
            self.letters_labels = list(bundle["labels"])
            log.info("Letters model loaded (%d classes)", len(self.letters_labels))
        except Exception as e:  # corrupted file, wrong sklearn version...
            self.errors["letters"] = f"Could not load letters model: {e}"
            log.exception("Could not load letters model")

    def _load_words(self):
        self.words_model, self.words_labels = None, []
        if not WORDS_MODEL_PATH.exists() or not WORDS_LABELS_PATH.exists():
            self.errors["words"] = f"{WORDS_MODEL_PATH.name} not found. Run: python -m ml.train_words"
            log.warning(self.errors["words"])
            return
        try:
            # TensorFlow is big and slow to import, so import it only when needed
            from tensorflow import keras

            self.words_model = keras.models.load_model(WORDS_MODEL_PATH)
            info = json.loads(WORDS_LABELS_PATH.read_text(encoding="utf-8"))
            self.words_labels = info["labels"]
            self.words_seq_len = info.get("sequence_length")
            log.info("Words model loaded (%d classes)", len(self.words_labels))
        except Exception as e:
            self.errors["words"] = f"Could not load words model: {e}"
            log.exception("Could not load words model")

    # ---------- status ----------
    def status(self) -> dict:
        return {
            "letters": {
                "loaded": self.letters_model is not None,
                "classes": [to_arabic(l) for l in self.letters_labels],
                "error": self.errors.get("letters"),
            },
            "words": {
                "loaded": self.words_model is not None,
                "classes": [to_arabic(l) for l in self.words_labels],
                "error": self.errors.get("words"),
            },
        }

    # ---------- predictions ----------
    def predict_letter(self, features: np.ndarray) -> dict:
        """features: 63 numbers from landmarks.letter_features()."""
        if self.letters_model is None:
            raise ModelNotLoaded(self.errors.get("letters", "Letters model not loaded"))
        probs = self.letters_model.predict_proba(features.reshape(1, -1))[0]
        # model.classes_ are indexes 0..N-1 (see train_letters.py)
        return self._result(probs, self.letters_labels)

    def predict_word(self, sequence: np.ndarray) -> dict:
        """sequence: (SEQUENCE_LENGTH, 130) from landmarks.word_frame_features()."""
        if self.words_model is None:
            raise ModelNotLoaded(self.errors.get("words", "Words model not loaded"))
        probs = self.words_model.predict(sequence[np.newaxis, ...], verbose=0)[0]
        return self._result(probs, self.words_labels)

    @staticmethod
    def _result(probs: np.ndarray, labels: list) -> dict:
        best = int(np.argmax(probs))
        return {
            "label": labels[best],
            "text": to_arabic(labels[best]),
            "confidence": float(probs[best]),
            "top": _top_k(probs, labels),
        }


# One shared instance for the whole app
store = ModelStore()
