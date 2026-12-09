"""
Central settings for the backend.
كل الإعدادات والمسارات في مكان واحد عشان ما نكررها في كل ملف.
"""
import os
from pathlib import Path

# backend/ folder (this file is backend/app/config.py)
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
RAW_LETTERS_DIR = RAW_DIR / "letters"   # data/raw/letters/<letter>/*.jpg
RAW_WORDS_DIR = RAW_DIR / "words"       # data/raw/words/<word>/*.mp4
PROCESSED_DIR = DATA_DIR / "processed"  # landmarks extracted by MediaPipe
TRAIN_DIR = DATA_DIR / "train"
VAL_DIR = DATA_DIR / "val"
TEST_DIR = DATA_DIR / "test"

MODELS_DIR = BASE_DIR / "models"
REPORTS_DIR = BASE_DIR / "reports"      # confusion matrices etc.

# Trained model files
LETTERS_MODEL_PATH = MODELS_DIR / "letters_model.pkl"
WORDS_MODEL_PATH = MODELS_DIR / "words_model.keras"
WORDS_LABELS_PATH = MODELS_DIR / "words_labels.json"

# MediaPipe hand model (downloaded automatically by the ml scripts)
HAND_LANDMARKER_PATH = MODELS_DIR / "hand_landmarker.task"
HAND_LANDMARKER_URL = (
    "https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
    "hand_landmarker/float16/latest/hand_landmarker.task"
)

# Hand landmarks: MediaPipe gives 21 points, each (x, y, z)
NUM_LANDMARKS = 21
LETTER_FEATURES = NUM_LANDMARKS * 3            # 63 numbers per hand
# Words use both hands; per hand: wrist position (x, y) + 63 normalized numbers
HAND_WORD_FEATURES = 2 + LETTER_FEATURES       # 65
WORD_FEATURES = 2 * HAND_WORD_FEATURES         # 130 per frame (right + left)

# Word model looks at a fixed number of frames
SEQUENCE_LENGTH = 30
# Live mode: how many seconds of recent frames make one word
WORD_WINDOW_SECONDS = 2.5
# Minimum share of frames in the window that must contain a hand
WORD_MIN_HAND_RATIO = 0.5

# Below this confidence the API says "not sure"
MIN_CONFIDENCE = 0.5
# Letter must stay the same for this many frames to be "stable" (WebSocket)
LETTER_STABLE_FRAMES = 5

# Frontend addresses allowed to call the API.
# المحلي (Vite) مسموح دايماً. على Render نضيف رابط موقعنا في متغير البيئة CORS_ORIGINS،
# ولو أكثر من رابط نفصلهم بفاصلة: https://signverse.vercel.app,https://xxx.vercel.app
CORS_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
] + [o.strip().rstrip("/") for o in os.environ.get("CORS_ORIGINS", "").split(",") if o.strip()]
