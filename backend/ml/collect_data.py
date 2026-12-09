"""
Optional: record YOUR OWN samples with the webcam (adds to the dataset).

Letters: saves photos to data/raw/letters/<label>/
Words  : saves short videos to data/raw/words/<label>/
Then run process_letters / process_words as usual.
Recording your own hands helps a lot, because the model then sees real webcam data.

Run (from backend/):
    python -m ml.collect_data --mode letter --label bb
    python -m ml.collect_data --mode word --label مرحبا --seconds 2.5

Keys: SPACE = record, q = quit
"""
import argparse
import time

import cv2

from app.config import RAW_LETTERS_DIR, RAW_WORDS_DIR
from ml.hand_detector import HandDetector


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["letter", "word"], required=True)
    parser.add_argument("--label", required=True, help="letter folder name or the word")
    parser.add_argument("--burst", type=int, default=20, help="letter: photos per SPACE press")
    parser.add_argument("--seconds", type=float, default=2.5, help="word: video length")
    parser.add_argument("--camera", type=int, default=0)
    args = parser.parse_args()

    out_dir = (RAW_LETTERS_DIR if args.mode == "letter" else RAW_WORDS_DIR) / args.label
    out_dir.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(args.camera)
    detector = HandDetector(num_hands=2)
    saved = 0
    print(f"Saving to {out_dir}. SPACE = record, q = quit")

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        # show a mirrored preview (feels natural) but SAVE the original frame,
        # because the frontend sends landmarks of the original (not mirrored) image
        preview = cv2.flip(frame, 1)
        hands = detector.detect(frame)
        color = (0, 200, 0) if hands else (0, 0, 255)
        cv2.putText(preview, f"{args.label} | saved: {saved} | hands: {len(hands)}",
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
        cv2.imshow("collect", preview)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        if key != ord(" "):
            continue

        stamp = int(time.time() * 1000)
        if args.mode == "letter":
            for i in range(args.burst):
                ok, frame = cap.read()
                if ok:
                    cv2.imwrite(str(out_dir / f"webcam_{stamp}_{i}.jpg"), frame)
                    saved += 1
                cv2.waitKey(50)
        else:
            fps = cap.get(cv2.CAP_PROP_FPS) or 30
            h, w = frame.shape[:2]
            writer = cv2.VideoWriter(str(out_dir / f"webcam_{stamp}.mp4"),
                                     cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
            end = time.time() + args.seconds
            while time.time() < end:
                ok, frame = cap.read()
                if not ok:
                    break
                writer.write(frame)
                rec = cv2.flip(frame, 1)
                cv2.putText(rec, "REC", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                cv2.imshow("collect", rec)
                cv2.waitKey(1)
            writer.release()
            saved += 1

    cap.release()
    cv2.destroyAllWindows()
    detector.close()


if __name__ == "__main__":
    main()
