# tests/test_modules/test_glyph_completion.py
import pytest
from modules.glyph_completion import (
    GlyphCompleter,
    StyleFeatures,
    GoogleFontsCompleter,
    StyleAnalyzer
)


def test_style_features_creation():
    """Test creating StyleFeatures."""
    style = StyleFeatures(
        is_serif=True,
        weight="Bold",
        width="Condensed",
        style="serif"
    )

    assert style.is_serif is True
    assert style.weight == "Bold"
    assert style.width == "Condensed"
    assert style.to_dict()["is_serif"] is True


def test_style_analyzer_initialization():
    """Test StyleAnalyzer exists."""
    assert StyleAnalyzer is not None


def test_analyze_empty_images():
    """Test analyzing empty character set."""
    analyzer = StyleAnalyzer()
    style = analyzer.analyze({})

    assert isinstance(style, StyleFeatures)
    assert style.weight == "Regular"  # Default


def test_analyze_with_mock_data():
    """Test style analysis with mock images."""
    analyzer = StyleAnalyzer()

    # Create mock images with different densities
    img1 = np.ones((50, 50), dtype=np.uint8) * 255  # White
    img1[10:40, 10:40] = 0  # Black square (high density)

    img2 = np.ones((50, 50), dtype=np.uint8) * 255
    img2[20:30, 20:30] = 0  # Smaller black square (lower density)

    char_images = {'A': img1, 'B': img2}

    style = analyzer.analyze(char_images)

    assert isinstance(style, StyleFeatures)
    assert style.weight in ["Light", "Regular", "Bold"]
