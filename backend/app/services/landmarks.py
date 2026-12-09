"""
Turn raw MediaPipe hand landmarks into the numbers our models use.

This file is used by BOTH the API and the training scripts (ml/),
so training data and live data are processed exactly the same way.
مهم: أي تعديل هنا لازم بعده نعيد استخراج الداتا والتدريب.
"""
from typing import Iterable, Optional, Sequence

import numpy as np

from app.config import (
    HAND_WORD_FEATURES,
    LETTER_FEATURES,
    NUM_LANDMARKS,
    WORD_FEATURES,
)

WRIST = 0  # landmark 0 is the wrist


def to_array(landmarks) -> np.ndarray:
    """
    Accept landmarks in any common shape and return a (21, 3) float array.

    Accepted inputs:
      - flat list of 63 numbers [x0, y0, z0, x1, y1, z1, ...]
      - list of 21 [x, y, z] lists
      - list of 21 dicts {"x": .., "y": .., "z": ..} (MediaPipe JS format)
    """
    if len(landmarks) > 0 and isinstance(landmarks[0], dict):
        landmarks = [[p["x"], p["y"], p.get("z", 0.0)] for p in landmarks]
    arr = np.asarray(landmarks, dtype=np.float32)
    if arr.size != NUM_LANDMARKS * 3:
        raise ValueError(
            f"Expected {NUM_LANDMARKS} landmarks x 3 = {NUM_LANDMARKS * 3} numbers, got {arr.size}"
        )
    return arr.reshape(NUM_LANDMARKS, 3)


def normalize_hand(points: np.ndarray) -> np.ndarray:
    """
    Make the hand shape independent of where the hand is and how big it looks.

    1. Move the wrist to (0, 0, 0)  -> position in the image doesn't matter
    2. Divide by the largest distance from the wrist -> hand size doesn't matter
    Returns 63 numbers.
    """
    pts = points - points[WRIST]
    scale = np.max(np.linalg.norm(pts[:, :2], axis=1))
    if scale > 1e-6:
        pts = pts / scale
    return pts.flatten().astype(np.float32)


def letter_features(landmarks, handedness: Optional[str] = None) -> np.ndarray:
    """
    Features for ONE frame of ONE hand (letters model): 63 numbers.

    A left hand is mirrored so it looks like a right hand. This way the model
    works for both hands even if the dataset only has right hands.
    """
    pts = to_array(landmarks).copy()
    if handedness and handedness.lower().startswith("l"):
        pts[:, 0] = -pts[:, 0]  # mirror x
    feats = normalize_hand(pts)
    assert feats.shape[0] == LETTER_FEATURES
    return feats


def word_frame_features(hands: Iterable[dict]) -> np.ndarray:
    """
    Features for ONE frame of the words model: 130 numbers.

    hands: list of {"handedness": "Right"/"Left", "landmarks": [...]}
    Layout: [right hand (65)] + [left hand (65)].
    Each hand = wrist (x, y) in the image (so we know where the hand moves)
              + 63 normalized numbers (the hand shape).
    A missing hand is all zeros.
    """
    frame = np.zeros(WORD_FEATURES, dtype=np.float32)
    used = set()
    for hand in hands:
        side = (hand.get("handedness") or "Right").lower()
        slot = 1 if side.startswith("l") else 0
        if slot in used:  # two hands labelled the same: put it in the free slot
            slot = 1 - slot
            if slot in used:
                continue
        used.add(slot)
        pts = to_array(hand["landmarks"])
        start = slot * HAND_WORD_FEATURES
        frame[start:start + 2] = pts[WRIST, :2]
        frame[start + 2:start + HAND_WORD_FEATURES] = normalize_hand(pts)
    return frame


def frame_has_hand(frame: np.ndarray) -> bool:
    return bool(np.any(frame != 0))


def resample_sequence(frames: Sequence[np.ndarray], length: int) -> np.ndarray:
    """
    Pick `length` frames spread evenly over the sequence.
    Videos have different lengths and speeds; the LSTM needs a fixed length.
    """
    frames = np.asarray(frames, dtype=np.float32)
    if len(frames) == 0:
        raise ValueError("Empty sequence")
    idx = np.linspace(0, len(frames) - 1, length).round().astype(int)
    return frames[idx]


def trim_empty_frames(frames: Sequence[np.ndarray]) -> list:
    """Remove frames without hands at the start and end of a sequence."""
    frames = list(frames)
    while frames and not frame_has_hand(frames[0]):
        frames.pop(0)
    while frames and not frame_has_hand(frames[-1]):
        frames.pop()
    return frames
