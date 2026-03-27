# modules/05_font_construction/builder.py
from abc import ABC, abstractmethod
from typing import Dict, Optional
from pathlib import Path


class FontMetrics:
    """Font metric data."""
    def __init__(self, ascent: int = 800, descent: int = 200,
                 line_gap: int = 200, char_width: int = 600):
        self.ascent = ascent
        self.descent = descent
        self.line_gap = line_gap
        self.char_width = char_width  # For monospace; can be None for proportional


class FontBuilder(ABC):
    """Abstract base for font construction."""

    @abstractmethod
    def build_font(self, glyphs: Dict[str, str],  # char -> SVG path string or file path
                   metrics: FontMetrics,
                   output_format: str = "otf",
                   font_name: str = "GeneratedFont") -> bytes:
        """
        Build font file from glyphs.

        Args:
            glyphs: Mapping of character to SVG path (as string or file path)
            metrics: Font metrics
            output_format: "otf" or "ttf"
            font_name: Name for the font family

        Returns:
            Font file data as bytes
        """
        pass

    @abstractmethod
    def build_font_from_svg_files(self, svg_dir: Path, output_path: Path,
                                  metrics: FontMetrics, font_name: str):
        """Build font from directory of SVG files."""
        pass
