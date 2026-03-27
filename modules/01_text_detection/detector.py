# modules/01_text_detection/detector.py
from abc import ABC, abstractmethod
from typing import List, NamedTuple
import numpy as np


class BoundingBox(NamedTuple):
    """Represents a rectangular region containing text."""
    x: int
    y: int
    width: int
    height: int
    confidence: float

    def to_dict(self):
        return {
            "x": self.x,
            "y": self.y,
            "width": self.width,
            "height": self.height,
            "confidence": self.confidence
        }


class TextDetector(ABC):
    """Abstract base class for text detection."""

    @abstractmethod
    def detect(self, image: np.ndarray) -> List[BoundingBox]:
        """
        Detect text regions in an image.

        Args:
            image: RGB image as numpy array (H, W, 3)

        Returns:
            List of BoundingBox objects, ordered by position (left-to-right, top-to-bottom)
        """
        pass

    @abstractmethod
    def detect_batch(self, images: List[np.ndarray]) -> List[List[BoundingBox]]:
        """Detect text in multiple images (can be optimized for batching)."""
        pass
