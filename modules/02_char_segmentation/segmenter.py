# modules/02_char_segmentation/segmenter.py
from abc import ABC, abstractmethod
from typing import List, NamedTuple
import numpy as np


class CharImage(NamedTuple):
    """Single character image with metadata."""
    image: np.ndarray
    bbox: 'BoundingBox'  # Forward reference
    order: int  # Reading order


class BoundingBox(NamedTuple):
    """Bounding box."""
    x: int
    y: int
    width: int
    height: int

    def to_dict(self):
        return {
            "x": self.x,
            "y": self.y,
            "width": self.width,
            "height": self.height
        }


class CharSegmenter(ABC):
    """Abstract base class for character segmentation."""

    @abstractmethod
    def segment(self, image: np.ndarray, bbox: BoundingBox) -> List[CharImage]:
        """
        Segment a text region into individual character images.

        Args:
            image: Full image (RGB or grayscale)
            bbox: BoundingBox defining the text region to segment

        Returns:
            List of CharImage objects, sorted left-to-right
        """
        pass

    @abstractmethod
    def segment_batch(self, images: List[np.ndarray], bboxes: List[BoundingBox]) -> List[List[CharImage]]:
        """Segment multiple regions."""
        pass
