# modules/02_char_segmentation/__init__.py
from .segmenter import CharSegmenter, CharImage, BoundingBox
from .projection import ProjectionSegmenter
from .contour import ContourSegmenter
from .auto import AutoSegmenter

SEGMENTERS = {
    "projection": ProjectionSegmenter,
    "contour": ContourSegmenter,
    "auto": AutoSegmenter,
}


def create_segmenter(segmenter_type: str = "auto", **kwargs):
    """Factory for creating segmenters."""
    if segmenter_type not in SEGMENTERS:
        raise ValueError(
            f"Unknown segmenter: {segmenter_type}. "
            f"Available: {list(SEGMENTERS.keys())}"
        )
    return SEGMENTERS[segmenter_type](**kwargs)
