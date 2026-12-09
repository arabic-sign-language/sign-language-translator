"""
Step 1 (words): sign videos -> sequences of hand landmarks.

Input : data/raw/words/<word>/*.mp4   (one folder per word, many videos)
        A sub-folder full of frame images (KArSL "RGB frames") also works:
        data/raw/words/<word>/<sample_folder>/*.jpg
Output: data/processed/words.npz with
        X: (num_videos, SEQUENCE_LENGTH, 130)   y: word index   labels: word names

Run (from backend/):
    python -m ml.process_words
"""
import argparse
from pathlib import Path

import cv2
import numpy as np
from tqdm import tqdm

from app.config import PROCESSED_DIR, RAW_WORDS_DIR, SEQUENCE_LENGTH
from app.services.landmarks import (
    frame_has_hand,
    resample_sequence,
    trim_empty_frames,
    word_frame_features,
)
from ml.hand_detector import HandDetector

VIDEO_EXT = {".mp4", ".avi", ".mov", ".mkv", ".webm"}
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".bmp"}
MIN_HAND_RATIO = 0.3  # skip videos where hands are found in < 30% of frames


def read_frames(sample: Path):
    """Yield (bgr_frame, timestamp_ms) from a video file or a folder of images."""
    if sample.is_dir():
        for i, p in enumerate(sorted(p for p in sample.iterdir() if p.suffix.lower() in IMAGE_EXT)):
            img = cv2.imread(str(p))
            if img is not None:
                yield img, i * 33  # pretend 30 fps
        return
    cap = cv2.VideoCapture(str(sample))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    i = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        yield frame, int(i * 1000 / fps)
        i += 1
    cap.release()


def video_to_sequence(sample: Path):
    """Return (SEQUENCE_LENGTH, 130) array, or None if the video is unusable."""
    frames = []
    with HandDetector(num_hands=2, video=True) as detector:  # new detector per video
        for img, ts in read_frames(sample):
            frames.append(word_frame_features(detector.detect(img, ts)))
    if not frames:
        return None
    ratio = sum(frame_has_hand(f) for f in frames) / len(frames)
    frames = trim_empty_frames(frames)  # remove the still parts before/after the sign
    if ratio < MIN_HAND_RATIO or len(frames) < 5:
        return None
    return resample_sequence(frames, SEQUENCE_LENGTH)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=str(RAW_WORDS_DIR))
    parser.add_argument("--output", default=str(PROCESSED_DIR / "words.npz"))
    args = parser.parse_args()

    in_dir = Path(args.input)
    word_dirs = sorted(d for d in in_dir.iterdir() if d.is_dir()) if in_dir.exists() else []
    if not word_dirs:
        raise SystemExit(f"No word folders found in {in_dir}. Expected {in_dir}/<word>/*.mp4")

    X, y, labels = [], [], []
    for word_dir in word_dirs:
        samples = sorted(
            p for p in word_dir.iterdir()
            if (p.is_file() and p.suffix.lower() in VIDEO_EXT) or p.is_dir()
        )
        if not samples:
            print(f"{word_dir.name}: no videos, skipped")
            continue
        label_idx = len(labels)
        labels.append(word_dir.name)
        ok = 0
        for sample in tqdm(samples, desc=word_dir.name, leave=False):
            seq = video_to_sequence(sample)
            if seq is not None:
                X.append(seq)
                y.append(label_idx)
                ok += 1
        print(f"{word_dir.name:>15}: {ok}/{len(samples)} videos usable")

    if not X:
        raise SystemExit("No usable videos found.")
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out, X=np.stack(X), y=np.array(y), labels=np.array(labels))
    print(f"\nSaved {len(X)} sequences, {len(labels)} words -> {out}")


if __name__ == "__main__":
    main()
