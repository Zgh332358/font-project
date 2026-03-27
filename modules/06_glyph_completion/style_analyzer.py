# modules/06_glyph_completion/style_analyzer.py
from typing import Set, Optional
from PIL import Image
import numpy as np
from .completer import StyleFeatures


class StyleAnalyzer:
    """Analyze font style from character images."""

    @staticmethod
    def analyze(char_images: Dict[str, np.ndarray]) -> StyleFeatures:
        """
        Analyze font style characteristics from character images.

        Args:
            char_images: Dictionary of character images

        Returns:
            StyleFeatures object
        """
        if not char_images:
            return StyleFeatures()

        # Features to analyze:
        # 1. Serif detection (based on edge complexity)
        # 2. Weight (based on black pixel ratio)
        # 3. Width (aspect ratio of characters)
        # 4. x-height vs cap-height ratio

        # Simplified analysis
        total_black_ratio = 0.0
        total_aspect_ratio = 0.0
        count = 0

        for char, img in char_images.items():
            if img is None or img.size == 0:
                continue

            h, w = img.shape[:2]
            if h == 0 or w == 0:
                continue

            # Black pixel ratio (density)
            black_pixels = np.sum(img < 128) if img.dtype == np.uint8 else 0
            total_pixels = img.size
            black_ratio = black_pixels / total_pixels
            total_black_ratio += black_ratio

            # Aspect ratio (w/h)
            aspect = w / h
            total_aspect_ratio += aspect

            count += 1

        if count == 0:
            return StyleFeatures()

        avg_black_ratio = total_black_ratio / count
        avg_aspect = total_aspect_ratio / count

        # Determine weight based on black ratio
        # Higher ratio = bolder
        if avg_black_ratio > 0.6:
            weight = "Bold"
        elif avg_black_ratio < 0.3:
            weight = "Light"
        else:
            weight = "Regular"

        # Determine if likely serif (heuristic: more edge complexity)
        # This is a placeholder - real serif detection needs stroke analysis
        is_serif = False  # Simplified

        # Determine width
        if avg_aspect > 0.7:
            width = "Expanded"
        elif avg_aspect < 0.5:
            width = "Condensed"
        else:
            width = "Normal"

        return StyleFeatures(
            is_serif=is_serif,
            weight=weight,
            width=width,
            style="sans-serif" if not is_serif else "serif"
        )


def estimate_character_density(char_image: np.ndarray) -> float:
    """Calculate the ink density of a character."""
    if len(char_image.shape) == 3:
        gray = np.mean(char_image, axis=2)
    else:
        gray = char_image

    # Assume black text on white background
    black = np.sum(gray < 128)
    total = gray.size

    return black / total if total > 0 else 0.0


def calculate_aspect_ratio(char_image: np.ndarray) -> float:
    """Get width/height ratio."""
    h, w = char_image.shape[:2]
    return w / h if h > 0 else 0.0
