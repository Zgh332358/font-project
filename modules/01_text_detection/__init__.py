# modules/01_text_detection/__init__.py
from typing import Optional
from .detector import TextDetector, BoundingBox
from .paddle_ocr import PaddleOCRDetector

# Registry of available detectors
DETECTORS = {
    "paddle": PaddleOCRDetector,
}


def create_detector(detector_type: str = "paddle", **kwargs):
    """
    Factory function to create a text detector.

    Args:
        detector_type: Type of detector ("paddle", "easy", etc.)
        **kwargs: Additional arguments passed to detector constructor

    Returns:
        TextDetector instance

    Raises:
        ValueError: If detector_type is unknown
    """
    if detector_type not in DETECTORS:
        raise ValueError(
            f"Unknown detector: {detector_type}. "
            f"Available: {list(DETECTORS.keys())}"
        )

    return DETECTORS[detector_type](**kwargs)
