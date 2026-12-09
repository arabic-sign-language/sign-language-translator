"""
REST endpoints: send landmarks, get back the predicted letter / word.
"""
import numpy as np
from fastapi import APIRouter, HTTPException

from app.config import MIN_CONFIDENCE, SEQUENCE_LENGTH
from app.schemas import LetterRequest, Prediction, WordRequest
from app.services.landmarks import (
    letter_features,
    resample_sequence,
    trim_empty_frames,
    word_frame_features,
)
from app.services.model_store import ModelNotLoaded, store

router = APIRouter(tags=["predict"])


def _with_flag(result: dict) -> dict:
    result["confident"] = result["confidence"] >= MIN_CONFIDENCE
    return result


@router.get("/models/status")
def models_status():
    """Which models are loaded (useful for the frontend and debugging)."""
    return store.status()


@router.post("/models/reload")
def models_reload():
    """Reload models from disk after training, without restarting the server."""
    store.load_all()
    return store.status()


@router.post("/predict/letter", response_model=Prediction)
def predict_letter(req: LetterRequest):
    """Predict an Arabic letter from ONE frame of hand landmarks."""
    try:
        feats = letter_features(req.landmarks, req.handedness)
    except (ValueError, KeyError, TypeError) as e:
        raise HTTPException(status_code=422, detail=str(e))
    try:
        return _with_flag(store.predict_letter(feats))
    except ModelNotLoaded as e:
        raise HTTPException(status_code=503, detail=str(e))


@router.post("/predict/word", response_model=Prediction)
def predict_word(req: WordRequest):
    """Predict an Arabic word from a list of frames (a recorded sign)."""
    try:
        frames = [word_frame_features([h.model_dump() for h in f.hands]) for f in req.frames]
    except (ValueError, KeyError, TypeError) as e:
        raise HTTPException(status_code=422, detail=str(e))
    frames = trim_empty_frames(frames)
    if len(frames) < 5:
        raise HTTPException(status_code=422, detail="Need at least 5 frames with a hand")
    seq = resample_sequence(np.stack(frames), SEQUENCE_LENGTH)
    try:
        return _with_flag(store.predict_word(seq))
    except ModelNotLoaded as e:
        raise HTTPException(status_code=503, detail=str(e))
