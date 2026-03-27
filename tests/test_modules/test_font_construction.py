# tests/test_modules/test_font_construction.py
import pytest
import numpy as np
from modules.font_construction import FontForgeBuilder, FontMetrics, calculate_metrics


@pytest.fixture
def builder():
    try:
        # Check if fontforge exists
        import subprocess
        result = subprocess.run(['fontforge', '--version'],
                              capture_output=True, text=True)
        if result.returncode != 0:
            pytest.skip("fontforge not installed")
        return FontForgeBuilder()
    except (FileNotFoundError, ImportError):
        pytest.skip("fontforge not available")


def test_builder_initialization(builder):
    assert builder is not None
    assert hasattr(builder, 'build_font')


def test_calculate_metrics():
    """Test metrics calculation from character images."""
    # Create mock character images
    char_images = {
        'A': np.ones((100, 80), dtype=np.uint8) * 255,
        'B': np.ones((100, 90), dtype=np.uint8) * 255,
        '中': np.ones((120, 100), dtype=np.uint8) * 255,
    }

    metrics = calculate_metrics(char_images)

    assert metrics.ascent > 0
    assert metrics.descent > 0
    assert metrics.char_width > 0
    # ascent should be larger than descent for typical fonts
    assert metrics.ascent >= metrics.descent


def test_font_metrics_creation():
    """Test FontMetrics creation."""
    metrics = FontMetrics(ascent=800, descent=200, line_gap=100, char_width=600)

    assert metrics.ascent == 800
    assert metrics.descent == 200
    assert metrics.line_gap == 100
    assert metrics.char_width == 600

    assert metrics.to_dict() == {
        "ascent": 800,
        "descent": 200,
        "line_gap": 100,
        "char_width": 600
    }
