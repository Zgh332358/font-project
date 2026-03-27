# modules/04_vectorization/vectorizer.py
from abc import ABC, abstractmethod
from typing import List, NamedTuple
import numpy as np


class SVGCommand(NamedTuple):
    """SVG path command."""
    type: str  # M, L, C, Q, Z
    points: List[Tuple[float, float]]


class SVGPath:
    """Represents an SVG path."""
    def __init__(self, commands: List[SVGCommand], width: int, height: int):
        self.commands = commands
        self.width = width
        self.height = height

    def to_svg_string(self) -> str:
        """Convert to SVG path data string."""
        parts = []
        for cmd in self.commands:
            points_str = " ".join(f"{x},{y}" for x, y in cmd.points)
            parts.append(f"{cmd.type} {points_str}")
        return " ".join(parts)


class Vectorizer(ABC):
    """Abstract base for vectorization."""

    @abstractmethod
    def vectorize(self, char_image: np.ndarray) -> SVGPath:
        """Convert bitmap to vector."""
        pass

    @abstractmethod
    def vectorize_batch(self, char_images: List[np.ndarray]) -> List[SVGPath]:
        """Vectorize multiple images."""
        pass
