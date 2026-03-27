# modules/03_character_recognition/recognizer.py
from abc import ABC, abstractmethod
from typing import List, Tuple, Optional
import numpy as np


class RecognitionResult(NamedTuple):
    """Result of character recognition."""
    char: str
    confidence: float
    alternatives: List[Tuple[str, float]]  # (char, confidence) sorted by confidence

    def to_dict(self):
        return {
            "char": self.char,
            "confidence": self.confidence,
            "alternatives": self.alternatives
        }


class CharRecognizer(ABC):
    """Abstract base for character recognition."""

    @abstractmethod
    def recognize(self, char_image: np.ndarray) -> RecognitionResult:
        """Recognize a single character."""
        pass

    @abstractmethod
    def recognize_batch(self, char_images: List[np.ndarray]) -> List[RecognitionResult]:
        """Recognize multiple characters (can be optimized)."""
        pass

    @abstractmethod
    def get_supported_charset(self) -> List[str]:
        """Return list of supported characters (optional, for validation)."""
        pass
