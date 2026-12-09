"""
Shapes of the JSON the API receives and returns (checked by Pydantic).
"""
from typing import List, Optional, Union

from pydantic import BaseModel, Field

# One landmark can be [x, y, z] or {"x":..,"y":..,"z":..}; or a flat list of 63 numbers
Landmarks = Union[List[float], List[List[float]], List[dict]]


class Hand(BaseModel):
    landmarks: Landmarks = Field(..., description="21 hand landmarks from MediaPipe")
    handedness: Optional[str] = Field(None, description='"Right" or "Left"')


class LetterRequest(Hand):
    """One frame, one hand."""


class Frame(BaseModel):
    hands: List[Hand] = Field(default_factory=list, description="0, 1 or 2 hands")


class WordRequest(BaseModel):
    """A recorded sign: all frames from start to end (any number of frames)."""
    frames: List[Frame]


class Prediction(BaseModel):
    label: str        # class name, e.g. "bb"
    text: str         # Arabic text, e.g. "ب"
    confidence: float
    top: list         # top 3 guesses
    confident: bool   # confidence >= MIN_CONFIDENCE
