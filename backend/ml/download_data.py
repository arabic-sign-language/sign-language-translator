"""
Step 0 (letters): download the RGB Arabic alphabet dataset from Kaggle
and copy it into data/raw/letters/<letter>/ (one folder per letter).

Run (from backend/):
    python -m ml.download_data
    python -m ml.download_data --dataset <owner>/<dataset-name>   # another Kaggle dataset

kagglehub keeps a cached copy (~/.cache/kagglehub), so running it again is fast.
If Kaggle asks you to log in, see "Kaggle token" in the README.
"""
import argparse
import shutil
from pathlib import Path

from app.config import RAW_LETTERS_DIR

DEFAULT_DATASET = "muhammadalbrham/rgb-arabic-alphabets-sign-language-dataset"
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".bmp"}


def find_class_folders(root: Path) -> list:
    """Folders that directly contain images = one folder per letter."""
    return sorted(
        d for d in [root, *root.rglob("*")]
        if d.is_dir() and any(p.suffix.lower() in IMAGE_EXT for p in d.iterdir())
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", default=DEFAULT_DATASET)
    parser.add_argument("--output", default=str(RAW_LETTERS_DIR))
    args = parser.parse_args()

    import kagglehub  # pip install kagglehub

    path = Path(kagglehub.dataset_download(args.dataset))
    print("Downloaded to:", path)

    out = Path(args.output)
    class_dirs = find_class_folders(path)
    if not class_dirs:
        raise SystemExit(f"No image folders found inside {path}")

    for d in class_dirs:
        target = out / d.name
        target.mkdir(parents=True, exist_ok=True)
        # prefix with the parent folder name so files from e.g. train/ and test/ don't clash
        prefix = d.parent.name.replace(" ", "_")
        n = 0
        for img in d.iterdir():
            if img.suffix.lower() in IMAGE_EXT:
                dest = target / f"{prefix}_{img.name}"
                if not dest.exists():
                    shutil.copy2(img, dest)
                n += 1
        print(f"{d.name:>15}: {n} images")

    print(f"\nDone. {len(class_dirs)} folders copied to {out}")
    print("Next: python -m ml.process_letters")


if __name__ == "__main__":
    main()
