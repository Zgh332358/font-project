# tests/test_modules/test_vectorization.py
import pytest
import numpy as np
from modules.vectorization import PotraceWrapper, SVGPath


@pytest.fixture
def vectorizer():
    try:
        # Check if potrace exists
        import subprocess
        result = subprocess.run(['potrace', '--version'],
                              capture_output=True, text=True)
        if result.returncode != 0:
            pytest.skip("potrace not installed")
        return PotraceWrapper()
    except (FileNotFoundError, ImportError):
        pytest.skip("potrace not available")


def test_vectorizer_initialization(vectorizer):
    assert vectorizer is not None
    assert hasattr(vectorizer, 'vectorize')


def test_vectorize_simple_char(vectorizer):
    """Test vectorizing a simple character image."""
    from PIL import Image, ImageDraw, ImageFont

    # Create a simple "A" image
    img = Image.new('L', (100, 100), color=255)
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 80)
    except:
        font = ImageFont.load_default()
    draw.text((10, 10), "A", font=font, fill=0)

    img_np = np.array(img)

    svg_path = vectorizer.vectorize(img_np)

    assert isinstance(svg_path, SVGPath)
    assert svg_path.width > 0
    assert svg_path.height > 0
    assert len(svg_path.commands) > 0


def test_preprocess_function():
    """Test the preprocess utility."""
    from modules.vectorization.preprocess import preprocess_for_vectorization

    # Create simple black on white image
    img = np.ones((50, 50), dtype=np.uint8) * 255
    img[10:40, 10:40] = 0  # Black square

    binary = preprocess_for_vectorization(img)

    assert binary.dtype == np.uint8
    assert set(np.unique(binary)).issubset({0, 255})
    # Foreground should be non-zero
    assert (binary > 0).any()
