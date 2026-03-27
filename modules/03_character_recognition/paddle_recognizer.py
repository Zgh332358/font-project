# modules/03_character_recognition/paddle_recognizer.py
import numpy as np
from typing import List, Tuple
from .recognizer import CharRecognizer, RecognitionResult

try:
    from paddleocr import PaddleOCR
    PADDLE_AVAILABLE = True
except ImportError:
    PADDLE_AVAILABLE = False


class PaddleOCRRecognizer(CharRecognizer):
    """Character recognition using PaddleOCR."""

    def __init__(self, use_gpu: bool = False, lang: str = "ch"):
        if not PADDLE_AVAILABLE:
            raise ImportError("PaddleOCR not installed")

        self.ocr = PaddleOCR(
            det=False,  # We already have detected characters
            rec=True,
            use_angle_cls=False,  # Characters are already upright
            lang=lang,
            use_gpu=use_gpu,
            show_log=False
        )

    def recognize(self, char_image: np.ndarray) -> RecognitionResult:
        # PaddleOCR expects RGB or BGR
        if len(char_image.shape) == 2:
            # Grayscale to RGB
            char_image = np.stack([char_image]*3, axis=-1)

        # PaddleOCR works better with some padding
        h, w = char_image.shape[:2]
        pad = 10
        padded = np.pad(char_image, ((pad, pad), (pad, pad), (0, 0)), mode='constant', constant_values=255)

        # Run OCR
        result = self.ocr.ocr(padded, cls=False)

        if not result or len(result) == 0 or len(result[0]) == 0:
            return RecognitionResult(char="?", confidence=0.0, alternatives=[])

        # result[0] is list of (text, confidence) for each line
        # We expect single character, so take first
        text, confidence = result[0][0]

        # Clean up: remove spaces, take first char if multiple
        text = text.strip()
        if len(text) == 0:
            return RecognitionResult(char="?", confidence=0.0, alternatives=[])

        char = text[0]  # Take first character

        # Build alternatives (if available)
        alternatives = []
        if len(result[0]) > 1:
            for alt_text, alt_conf in result[0][1:4]:  # Top 3 alternatives
                if alt_text and len(alt_text) > 0:
                    alternatives.append((alt_text[0], float(alt_conf)))

        return RecognitionResult(
            char=char,
            confidence=float(confidence),
            alternatives=alternatives
        )

    def recognize_batch(self, char_images: List[np.ndarray]) -> List[RecognitionResult]:
        return [self.recognize(img) for img in char_images]

    def get_supported_charset(self) -> List[str]:
        # PaddleOCR supports many characters, return None to indicate unknown
        return []
