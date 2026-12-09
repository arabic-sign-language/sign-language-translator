"""
Step 3 (letters): train a classifier on the landmark CSVs.

We try two simple models and keep the one that is better on the validation set:
  - Random Forest   (many decision trees voting)
  - MLP             (small neural network)
Output: models/letters_model.pkl  (the API loads this file)

Run (from backend/):
    python -m ml.train_letters
"""
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from app.config import LETTERS_MODEL_PATH, TRAIN_DIR, VAL_DIR


def load(folder):
    path = folder / "letters.csv"
    if not path.exists():
        raise SystemExit(f"{path} not found. Run python -m ml.split_data first.")
    df = pd.read_csv(path)
    return df.drop(columns=["label"]).to_numpy(np.float32), df["label"].astype(str).to_numpy()


def main():
    X_train, y_train_names = load(TRAIN_DIR)
    X_val, y_val_names = load(VAL_DIR)

    # Turn names ("bb", "taa", ...) into numbers 0..N-1
    labels = sorted(set(y_train_names))
    to_idx = {name: i for i, name in enumerate(labels)}
    y_train = np.array([to_idx[n] for n in y_train_names])
    keep = np.array([n in to_idx for n in y_val_names])  # ignore unseen classes
    X_val, y_val = X_val[keep], np.array([to_idx[n] for n in y_val_names[keep]])
    print(f"Train: {len(X_train)} samples, Val: {len(X_val)} samples, {len(labels)} letters")

    candidates = {
        "random_forest": RandomForestClassifier(n_estimators=150, max_depth=25, n_jobs=-1, random_state=42),
        "mlp": make_pipeline(
            StandardScaler(),
            MLPClassifier(hidden_layer_sizes=(256, 128), max_iter=500,
                          early_stopping=True, random_state=42),
        ),
    }

    best_name, best_model, best_acc = None, None, -1.0
    for name, model in candidates.items():
        print(f"Training {name} ...")
        model.fit(X_train, y_train)
        acc = accuracy_score(y_val, model.predict(X_val))
        print(f"  validation accuracy: {acc:.3f}")
        if acc > best_acc:
            best_name, best_model, best_acc = name, model, acc

    LETTERS_MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    # compress=3 keeps the file small enough to commit to GitHub
    joblib.dump({"model": best_model, "labels": labels, "type": best_name},
                LETTERS_MODEL_PATH, compress=3)
    size_mb = LETTERS_MODEL_PATH.stat().st_size / 1e6
    print(f"\nBest: {best_name} ({best_acc:.3f}) -> saved to {LETTERS_MODEL_PATH} ({size_mb:.1f} MB)")


if __name__ == "__main__":
    main()
