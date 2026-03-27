# modules/06_glyph_completion/completer.py
from abc import ABC, abstractmethod
from typing import Set, Dict, Optional
from modules.04_vectorization import SVGPath


class StyleFeatures:
    """Font style characteristics."""
    def __init__(self, is_serif: bool = False, weight: str = "Regular",
                 width: str = "Normal", style: str = "sans-serif"):
        self.is_serif = is_serif
        self.weight = weight  # "Light", "Regular", "Bold", etc.
        self.width = width    # "Condensed", "Normal", "Extended"
        self.style = style    # "sans-serif", "serif", "monospace", etc.

    def to_dict(self):
        return {
            "is_serif": self.is_serif,
            "weight": self.weight,
            "width": self.width,
            "style": self.style
        }


class GlyphCompleter(ABC):
    """Abstract base for glyph completion."""

    @abstractmethod
    def complete(self, existing_chars: Set[str],
                 required_chars: Set[str],
                 style_hint: Optional[StyleFeatures] = None) -> Dict[str, SVGPath]:
        """
        Complete missing glyphs from external sources.

        Args:
            existing_chars: Characters already present in the font
            required_chars: All characters needed
            style_hint: Optional style features to match

        Returns:
            Dictionary mapping missing characters to their SVG paths
        """
        pass
