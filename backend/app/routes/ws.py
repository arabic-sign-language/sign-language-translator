"""
WebSocket /ws/predict: the frontend streams one message per camera frame.

Message from the browser (JSON):
    {"mode": "letter" | "word",
     "hands": [{"handedness": "Right", "landmarks": [[x,y,z], ... 21 points]}]}
    or {"type": "reset"} to clear the buffers.

Replies (JSON):
    letter mode: {"type": "letter", "text": "ب", "confidence": 0.93, "stable": true, ...}
                 {"type": "no_hand"} when no hand is in the frame
    word mode:   {"type": "collecting", "frames": 12, "hand_ratio": 0.8}
                 {"type": "word", "text": "مرحبا", "confidence": 0.88, ...}
    errors:      {"type": "error", "detail": "..."}
"""
import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.config import MIN_CONFIDENCE
from app.services.landmarks import letter_features, word_frame_features
from app.services.model_store import ModelNotLoaded, store
from app.services.predictor import LetterSmoother, WordBuffer

router = APIRouter()
log = logging.getLogger(__name__)

# In word mode, run the LSTM every N frames (not every frame) to save CPU
WORD_PREDICT_EVERY = 5


@router.websocket("/ws/predict")
async def ws_predict(ws: WebSocket):
    await ws.accept()
    smoother = LetterSmoother()   # each connection has its own state
    buffer = WordBuffer()
    frame_count = 0

    try:
        while True:
            msg = await ws.receive_json()

            if msg.get("type") == "reset":
                smoother.reset()
                buffer.reset()
                await ws.send_json({"type": "reset"})
                continue

            mode = msg.get("mode", "letter")
            hands = msg.get("hands") or []
            try:
                if mode == "letter":
                    await ws.send_json(_letter_step(hands, smoother))
                elif mode == "word":
                    frame_count += 1
                    await ws.send_json(_word_step(hands, buffer, frame_count))
                else:
                    await ws.send_json({"type": "error", "detail": f"Unknown mode: {mode}"})
            except ModelNotLoaded as e:
                await ws.send_json({"type": "error", "detail": str(e)})
            except (ValueError, KeyError, TypeError) as e:
                await ws.send_json({"type": "error", "detail": f"Bad landmarks: {e}"})
    except WebSocketDisconnect:
        log.info("WebSocket client disconnected")


def _letter_step(hands: list, smoother: LetterSmoother) -> dict:
    if not hands:
        smoother.reset()
        return {"type": "no_hand"}
    hand = hands[0]  # letters use one hand
    result = store.predict_letter(letter_features(hand["landmarks"], hand.get("handedness")))
    stable = smoother.update(result["label"], result["confidence"])
    return {
        "type": "letter",
        **result,
        "confident": result["confidence"] >= MIN_CONFIDENCE,
        "stable": stable,
    }


def _word_step(hands: list, buffer: WordBuffer, frame_count: int) -> dict:
    buffer.add(word_frame_features(hands))
    if not buffer.ready() or frame_count % WORD_PREDICT_EVERY != 0:
        return {
            "type": "collecting",
            "frames": len(buffer.frames),
            "hand_ratio": round(buffer.hand_ratio(), 2),
        }
    result = store.predict_word(buffer.sequence())
    confident = result["confidence"] >= MIN_CONFIDENCE
    if confident:
        buffer.reset()  # start fresh for the next word
    return {"type": "word", **result, "confident": confident}
