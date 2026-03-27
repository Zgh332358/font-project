# tests/test_modules/test_text_detection.py
import pytest
import numpy as np
from modules.text_detection import PaddleOCRDetector, BoundingBox


@pytest.fixture
def detector():
    """Create detector instance for tests."""
    try:
        return PaddleOCRDetector(use_gpu=False)
    except ImportError:
        pytest.skip("PaddleOCR not available")


def test_detector_initialization(detector):
    """Test detector initializes correctly."""
    assert detector is not None
    assert hasattr(detector, 'detect')


def test_detect_returns_bounding_boxes(detector):
    """Test detection returns list of BoundingBox."""
    # Create simple test image with text
    from PIL import Image, ImageDraw, ImageFont

    img = Image.new('RGB', (400, 200), color='white')
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 48)
    except:
        font = ImageFont.load_default()
    draw.text((50, 50), "Hello World", font=font, fill='black')

    img_np = np.array(img)

    boxes = detector.detect(img_np)

    assert isinstance(boxes, list)
    if len(boxes) > 0:
        assert all(isinstance(b, BoundingBox) for b in boxes)
        # Check bounding box properties
        for b in boxes:
            assert b.x >= 0 and b.y >= 0
            assert b.width > 0 and b.height > 0
            assert 0 <= b.confidence <= 1


def test_detect_batch(detector):
    """Test batch detection."""
    images = [np.zeros((100, 100, 3), dtype=np.uint8) for _ in range(3)]
    results = detector.detect_batch(images)
    assert len(results) == 3
    assert all(isinstance(r, list) for r in results)
