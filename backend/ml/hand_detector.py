"""
Small wrapper around MediaPipe HandLandmarker (the new "Tasks" API).

It is the same hand model the React frontend uses (@mediapipe/tasks-vision),
so landmarks from training images and from the live camera match.
The model file is downloaded once into backend/models/hand_landmarker.task.
"""
import urllib.request

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import BaseOptions
from mediapipe.tasks.python.vision import (
    HandLandmarker,
    HandLandmarkerOptions,
    RunningMode,
)

from app.config import HAND_LANDMARKER_PATH, HAND_LANDMARKER_URL


def ensure_model() -> str:
    if not HAND_LANDMARKER_PATH.exists():
        HAND_LANDMARKER_PATH.parent.mkdir(parents=True, exist_ok=True)
        print(f"Downloading MediaPipe hand model to {HAND_LANDMARKER_PATH} ...")
        urllib.request.urlretrieve(HAND_LANDMARKER_URL, HAND_LANDMARKER_PATH)
    return str(HAND_LANDMARKER_PATH)


class HandDetector:
    """
    video=False: every image is independent (dataset photos)
    video=True : frames of one video (faster + smoother tracking).
                 Create a NEW detector for each video.
    """

    def __init__(self, num_hands: int = 2, video: bool = False, min_confidence: float = 0.3):
        options = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=ensure_model()),
            running_mode=RunningMode.VIDEO if video else RunningMode.IMAGE,
            num_hands=num_hands,
            min_hand_detection_confidence=min_confidence,
            min_hand_presence_confidence=min_confidence,
            min_tracking_confidence=min_confidence,
        )
        self.video = video
        self.landmarker = HandLandmarker.create_from_options(options)

    def detect(self, bgr_image: np.ndarray, timestamp_ms: int = 0) -> list:
        """
        bgr_image: image from cv2 (BGR colors).
        Returns a list of hands: [{"handedness": "Right", "landmarks": (21, 3) array}, ...]
        """
        if bgr_image.ndim == 2:  # grayscale -> 3 channels
            bgr_image = cv2.cvtColor(bgr_image, cv2.COLOR_GRAY2BGR)
        rgb = cv2.cvtColor(bgr_image, cv2.COLOR_BGR2RGB)
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb))
        if self.video:
            result = self.landmarker.detect_for_video(image, timestamp_ms)
        else:
            result = self.landmarker.detect(image)

        hands = []
        for i, lms in enumerate(result.hand_landmarks):
            side = result.handedness[i][0].category_name if result.handedness else "Right"
            pts = np.array([[p.x, p.y, p.z] for p in lms], dtype=np.float32)
            hands.append({"handedness": side, "landmarks": pts})
        return hands

    def close(self):
        self.landmarker.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
