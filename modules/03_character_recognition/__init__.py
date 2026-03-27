# modules/03_character_recognition/__init__.py
from typing import List
from .recognizer import CharRecognizer, RecognitionResult
from .paddle_recognizer import PaddleOCRRecognizer

RECOGNIZERS = {
    "paddle": PaddleOCRRecognizer,
}


def create_recognizer(recognizer_type: str = "paddle", **kwargs):
    """Factory for character recognizers."""
    if recognizer_type not in RECOGNIZERS:
        raise ValueError(
            f"Unknown recognizer: {recognizer_type}. "
            f"Available: {list(RECOGNIZERS.keys())}"
        )
    return RECOGNIZERS[recognizer_type](**kwargs)
