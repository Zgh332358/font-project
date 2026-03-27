# tests/test_modules/test_char_segmentation.py
import pytest
import numpy as np
from modules.char_segmentation import (
    ProjectionSegmenter,
    ContourSegmenter,
    AutoSegmenter,
    CharImage,
    BoundingBox
)


def create_test_image_with_text(text="AB", img_size=(200, 100), font_size=60):
    """Helper: create image with text."""
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new('L', img_size, color=255)
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", font_size)
    except:
        font = ImageFont.load_default()
    draw.text((20, 10), text, font=font, fill=0)
    return np.array(img)


@pytest.fixture
def projection_segmenter():
    return ProjectionSegmenter()


@pytest.fixture
def contour_segmenter():
    return ContourSegmenter()


@pytest.fixture
def auto_segmenter():
    return AutoSegmenter()


class TestProjectionSegmenter:
    def test_segment_two_chars(self, projection_segmenter):
        img = create_test_image_with_text("AB")
        bbox = BoundingBox(0, 0, img.shape[1], img.shape[0])

        chars = projection_segmenter.segment(img, bbox)

        assert len(chars) >= 2  # Should detect at least 2 characters
        assert all(isinstance(c, CharImage) for c in chars)
        # Check order (left to right)
        for i in range(len(chars) - 1):
            assert chars[i].bbox.x <= chars[i+1].bbox.x

    def test_segment_empty_region(self, projection_segmenter):
        img = np.ones((100, 200), dtype=np.uint8) * 255  # White image
        bbox = BoundingBox(0, 0, 200, 100)

        chars = projection_segmenter.segment(img, bbox)
        assert len(chars) == 0


class TestContourSegmenter:
    def test_segment_two_chars(self, contour_segmenter):
        img = create_test_image_with_text("AB")
        bbox = BoundingBox(0, 0, img.shape[1], img.shape[0])

        chars = contour_segmenter.segment(img, bbox)

        assert len(chars) >= 2
        assert all(isinstance(c, CharImage) for c in chars)

    def test_removes_small_noise(self, contour_segmenter):
        # Image with small noise
        img = np.ones((100, 200), dtype=np.uint8) * 255
        img[10:15, 10:15] = 0  # Small black square (should be filtered)
        bbox = BoundingBox(0, 0, 200, 100)

        chars = contour_segmenter.segment(img, bbox)
        # Should not include tiny noise
        assert all(c.bbox.width >= 5 and c.bbox.height >= 5 for c in chars)


class TestAutoSegmenter:
    def test_chooses_appropriate_method(self, auto_segmenter):
        img = create_test_image_with_text("AB")
        bbox = BoundingBox(0, 0, img.shape[1], img.shape[0])

        chars = auto_segmenter.segment(img, bbox)
        assert len(chars) >= 2  # Should detect characters regardless of method
