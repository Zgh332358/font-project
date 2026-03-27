# modules/05_font_construction/metrics.py
from typing import Dict, List
import numpy as np


def calculate_metrics(char_images: Dict[str, np.ndarray]) -> 'FontMetrics':
    """
    Calculate font metrics from character images.

    Args:
        char_images: Dictionary mapping characters to their images

    Returns:
        FontMetrics object
    """
    if not char_images:
        raise ValueError("No character images provided")

    max_ascent = 0
    max_descent = 0
    max_width = 0
    max_height = 0

    for char, img in char_images.items():
        if img is None or img.size == 0:
            continue

        h, w = img.shape[:2]

        # For baseline, assume character is centered vertically with
        # baseline at about 75% of height (typical for Latin/CJK)
        baseline = int(h * 0.75)

        ascent = baseline
        descent = h - baseline

        max_ascent = max(max_ascent, ascent)
        max_descent = max(max_descent, descent)
        max_width = max(max_width, w)
        max_height = max(max_height, h)

    # Add some padding
    max_ascent = int(max_ascent * 1.1)
    max_descent = int(max_descent * 1.1)

    line_gap = int(max_descent * 0.2)

    return FontMetrics(
        ascent=max_ascent,
        descent=max_descent,
        line_gap=line_gap,
        char_width=max_width
    )


class FontMetrics:
    """Font metric data class."""
    def __init__(self, ascent: int = 800, descent: int = 200,
                 line_gap: int = 200, char_width: int = 600):
        self.ascent = ascent
        self.descent = descent
        self.line_gap = line_gap
        self.char_width = char_width

    def to_dict(self):
        return {
            "ascent": self.ascent,
            "descent": self.descent,
            "line_gap": self.line_gap,
            "char_width": self.char_width
        }
