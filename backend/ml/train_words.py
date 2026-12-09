"""
Step 3 (words): train an LSTM on landmark sequences.

An LSTM reads the 30 frames one after another and "remembers" the movement,
which is what makes a word different from a still letter.
Output: models/words_model.keras + models/words_labels.json

Run (from backend/):
    python -m ml.train_words
    python -m ml.train_words --epochs 150
"""
import argparse
import json

import numpy as np
from tensorflow import keras

from app.config import (
    SEQUENCE_LENGTH,
    TRAIN_DIR,
    VAL_DIR,
    WORD_FEATURES,
    WORDS_LABELS_PATH,
    WORDS_MODEL_PATH,
)


def load(folder):
    path = folder / "words.npz"
    if not path.exists():
        raise SystemExit(f"{path} not found. Run python -m ml.split_data first.")
    d = np.load(path)
    return d["X"].astype(np.float32), d["y"], [str(l) for l in d["labels"]]


def augment(X, y, copies=3, noise=0.01):
    """Make extra training samples by adding small random noise (helps with little data)."""
    Xs, ys = [X], [y]
    for _ in range(copies):
        jitter = np.random.normal(0, noise, X.shape).astype(np.float32)
        jitter[X == 0] = 0  # keep "no hand" frames as zeros
        Xs.append(X + jitter)
        ys.append(y)
    return np.concatenate(Xs), np.concatenate(ys)


def build_model(num_classes):
    model = keras.Sequential([
        keras.layers.Input(shape=(SEQUENCE_LENGTH, WORD_FEATURES)),
        keras.layers.LSTM(64, return_sequences=True),
        keras.layers.Dropout(0.3),
        keras.layers.LSTM(64),
        keras.layers.Dense(64, activation="relu"),
        keras.layers.Dropout(0.3),
        keras.layers.Dense(num_classes, activation="softmax"),
    ])
    model.compile(optimizer=keras.optimizers.Adam(1e-3),
                  loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    return model


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--batch-size", type=int, default=32)
    args = parser.parse_args()

    X_train, y_train, labels = load(TRAIN_DIR)
    X_val, y_val, _ = load(VAL_DIR)
    print(f"Train: {len(X_train)} sequences, Val: {len(X_val)}, {len(labels)} words: {labels}")

    X_aug, y_aug = augment(X_train, y_train)
    model = build_model(len(labels))
    model.summary()

    callbacks = [
        # stop when validation stops improving, and keep the best weights
        keras.callbacks.EarlyStopping(monitor="val_accuracy", patience=15,
                                      restore_best_weights=True),
        keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=5),
    ]
    model.fit(X_aug, y_aug, validation_data=(X_val, y_val), epochs=args.epochs,
              batch_size=args.batch_size, callbacks=callbacks, verbose=2)

    _, val_acc = model.evaluate(X_val, y_val, verbose=0)
    WORDS_MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    model.save(WORDS_MODEL_PATH)
    WORDS_LABELS_PATH.write_text(
        json.dumps({"labels": labels, "sequence_length": SEQUENCE_LENGTH,
                    "num_features": WORD_FEATURES}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"\nValidation accuracy: {val_acc:.3f}")
    print(f"Saved {WORDS_MODEL_PATH} and {WORDS_LABELS_PATH}")


if __name__ == "__main__":
    main()
