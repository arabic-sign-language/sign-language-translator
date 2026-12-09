"""
Helpers for live (streaming) prediction over WebSocket.

- LetterSmoother: a letter is "stable" when the same letter is predicted
  several frames in a row (so the UI doesn't flicker).
- WordBuffer: keeps the last few seconds of frames; when enough frames have
  hands it resamples them to SEQUENCE_LENGTH and asks the LSTM.
"""
import time
from collections import deque
from typing import Optional

import numpy as np

from app.config import (
    LETTER_STABLE_FRAMES,
    MIN_CONFIDENCE,
    SEQUENCE_LENGTH,
    WORD_MIN_HAND_RATIO,
    WORD_WINDOW_SECONDS,
)
from app.services.landmarks import frame_has_hand, resample_sequence, trim_empty_frames


class LetterSmoother:
    def __init__(self, needed: int = LETTER_STABLE_FRAMES):
        self.needed = needed
        self.last: Optional[str] = None
        self.count = 0

    def update(self, label: Optional[str], confidence: float) -> bool:
        """Return True when `label` has been seen `needed` frames in a row."""
        if label is None or confidence < MIN_CONFIDENCE:
            self.last, self.count = None, 0
            return False
        if label == self.last:
            self.count += 1
        else:
            self.last, self.count = label, 1
        return self.count >= self.needed

    def reset(self):
        self.last, self.count = None, 0


class WordBuffer:
    def __init__(self, window_seconds: float = WORD_WINDOW_SECONDS):
        self.window = window_seconds
        self.frames: deque = deque()  # items: (timestamp, features)

    def add(self, features: np.ndarray, now: Optional[float] = None):
        now = time.monotonic() if now is None else now
        self.frames.append((now, features))
        # drop frames older than the window
        while self.frames and now - self.frames[0][0] > self.window:
            self.frames.popleft()

    def hand_ratio(self) -> float:
        if not self.frames:
            return 0.0
        return sum(frame_has_hand(f) for _, f in self.frames) / len(self.frames)

    def ready(self) -> bool:
        """Enough frames, covering most of the window, and hands in most of them."""
        if len(self.frames) < SEQUENCE_LENGTH // 2:
            return False
        span = self.frames[-1][0] - self.frames[0][0]
        return span >= self.window * 0.8 and self.hand_ratio() >= WORD_MIN_HAND_RATIO

    def sequence(self) -> np.ndarray:
        frames = trim_empty_frames([f for _, f in self.frames])
        return resample_sequence(frames, SEQUENCE_LENGTH)

    def reset(self):
        self.frames.clear()
