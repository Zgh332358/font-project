# tests/conftest.py
import pytest
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import tempfile
import uuid


@pytest.fixture
def temp_dir():
    """Provide a temporary directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def sample_image():
    """Create a sample test image with text."""
    img = Image.new('RGB', (400, 200), color='white')
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 48)
    except:
        font = ImageFont.load_default()
    draw.text((50, 50), "Test", font=font, fill='black')
    return np.array(img)


@pytest.fixture
def sample_char_images():
    """Create sample character images."""
    chars = ['A', 'B', 'C']
    images = {}
    for char in chars:
        img = Image.new('L', (100, 100), color=255)
        draw = ImageDraw.Draw(img)
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 72)
        except:
            font = ImageFont.load_default()
        draw.text((10, 10), char, font=font, fill=0)
        images[char] = np.array(img)
    return images


@pytest.fixture
def mock_task_id():
    """Generate a mock task ID."""
    return str(uuid.uuid4())
