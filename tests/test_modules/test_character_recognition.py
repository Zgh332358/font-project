# tests/test_modules/test_character_recognition.py
import pytest
import numpy as np
from modules.character_recognition import PaddleOCRRecognizer, RecognitionResult


@pytest.fixture
def recognizer():
    try:
        return PaddleOCRRecognizer(use_gpu=False)
    except ImportError:
        pytest.skip("PaddleOCR not available")


def test_recognizer_initialization(recognizer):
    assert recognizer is not None
    assert hasattr(recognizer, 'recognize')


def test_recognize_single_character(recognizer):
    """Test recognizing a clear single character."""
    from PIL import Image, ImageDraw, ImageFont

    # Create image with known character
    img = Image.new('L', (100, 100), color=255)
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 72)
    except:
        font = ImageFont.load_default()
    draw.text((10, 10), "A", font=font, fill=0)

    result = recognizer.recognize(np.array(img))

    assert isinstance(result, RecognitionResult)
    assert result.char == "A"  # Should recognize 'A'
    assert 0 <= result.confidence <= 1


def test_recognize_batch(recognizer):
    """Test batch recognition."""
    images = [np.ones((50, 50), dtype=np.uint8) * 255 for _ in range(3)]
    results = recognizer.recognize_batch(images)

    assert len(results) == 3
    assert all(isinstance(r, RecognitionResult) for r in results)
