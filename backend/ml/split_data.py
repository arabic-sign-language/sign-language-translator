"""
Step 2: split processed data into train / val / test (70% / 15% / 15%).

Input : data/processed/letters.csv and/or data/processed/words.npz
Output: data/train/letters.csv, data/val/letters.csv, data/test/letters.csv
        data/train/words.npz,   data/val/words.npz,   data/test/words.npz

"Stratified" = every letter/word keeps the same share in each split.

Run (from backend/):
    python -m ml.split_data
"""
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from app.config import PROCESSED_DIR, TEST_DIR, TRAIN_DIR, VAL_DIR

SEED = 42  # same seed = same split every time


def split_70_15_15(indices, labels):
    """Return train, val, test index arrays."""
    def stratify_or_none(lbls):
        # stratify needs at least 2 samples per class
        _, counts = np.unique(lbls, return_counts=True)
        return lbls if counts.min() >= 2 else None

    train_idx, rest_idx = train_test_split(
        indices, test_size=0.30, random_state=SEED, stratify=stratify_or_none(labels)
    )
    rest_labels = labels[rest_idx]
    val_idx, test_idx = train_test_split(
        rest_idx, test_size=0.50, random_state=SEED, stratify=stratify_or_none(rest_labels)
    )
    return train_idx, val_idx, test_idx


def split_letters():
    src = PROCESSED_DIR / "letters.csv"
    if not src.exists():
        print(f"[letters] {src} not found, skipped (run python -m ml.process_letters)")
        return
    df = pd.read_csv(src)
    labels = df["label"].to_numpy()
    parts = split_70_15_15(np.arange(len(df)), labels)
    for folder, idx in zip((TRAIN_DIR, VAL_DIR, TEST_DIR), parts):
        folder.mkdir(parents=True, exist_ok=True)
        df.iloc[idx].to_csv(folder / "letters.csv", index=False)
        print(f"[letters] {folder.name:>5}: {len(idx)} samples")


def split_words():
    src = PROCESSED_DIR / "words.npz"
    if not src.exists():
        print(f"[words] {src} not found, skipped (run python -m ml.process_words)")
        return
    data = np.load(src)
    X, y, labels = data["X"], data["y"], data["labels"]
    parts = split_70_15_15(np.arange(len(X)), y)
    for folder, idx in zip((TRAIN_DIR, VAL_DIR, TEST_DIR), parts):
        folder.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(folder / "words.npz", X=X[idx], y=y[idx], labels=labels)
        print(f"[words]   {folder.name:>5}: {len(idx)} sequences")


if __name__ == "__main__":
    split_letters()
    split_words()
