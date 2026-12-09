"""
Step 1 (letters): images -> hand landmarks CSV.

Input : data/raw/letters/<letter_name>/*.jpg|png   (one folder per letter)
Output: data/processed/letters.csv  (columns: label, f0 ... f62)

Run (from backend/):
    python -m ml.process_letters
    python -m ml.process_letters --limit 300   # max 300 images per letter (faster test)
"""
import argparse
import csv

import cv2
from tqdm import tqdm

from app.config import LETTER_FEATURES, PROCESSED_DIR, RAW_LETTERS_DIR
from app.services.landmarks import letter_features
from ml.hand_detector import HandDetector

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".bmp"}


def load_image(path):
    img = cv2.imread(str(path))
    if img is None:
        return None
    # ArASL2018 images are tiny (64x64); MediaPipe finds hands better in bigger images
    h, w = img.shape[:2]
    if min(h, w) < 192:
        img = cv2.resize(img, (w * 4, h * 4), interpolation=cv2.INTER_CUBIC)
    return img


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=str(RAW_LETTERS_DIR))
    parser.add_argument("--output", default=str(PROCESSED_DIR / "letters.csv"))
    parser.add_argument("--limit", type=int, default=0, help="max images per letter (0 = all)")
    args = parser.parse_args()

    from pathlib import Path
    in_dir, out_path = Path(args.input), Path(args.output)
    class_dirs = sorted(d for d in in_dir.iterdir() if d.is_dir()) if in_dir.exists() else []
    if not class_dirs:
        raise SystemExit(f"No letter folders found in {in_dir}. Expected {in_dir}/<letter>/*.jpg")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    header = ["label"] + [f"f{i}" for i in range(LETTER_FEATURES)]
    total_ok = total = 0

    with HandDetector(num_hands=1) as detector, open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        for class_dir in class_dirs:
            images = sorted(p for p in class_dir.rglob("*") if p.suffix.lower() in IMAGE_EXT)
            if args.limit:
                images = images[: args.limit]
            ok = 0
            for path in tqdm(images, desc=class_dir.name, leave=False):
                img = load_image(path)
                if img is None:
                    continue
                hands = detector.detect(img)
                if not hands:
                    continue  # MediaPipe found no hand in this image -> skip it
                hand = hands[0]
                feats = letter_features(hand["landmarks"], hand["handedness"])
                writer.writerow([class_dir.name] + [f"{v:.6f}" for v in feats])
                ok += 1
            total_ok += ok
            total += len(images)
            rate = ok / len(images) * 100 if images else 0
            print(f"{class_dir.name:>10}: {ok}/{len(images)} images with a hand ({rate:.0f}%)")

    print(f"\nSaved {total_ok} samples ({total_ok / max(total, 1) * 100:.0f}% of images) -> {out_path}")


if __name__ == "__main__":
    main()
