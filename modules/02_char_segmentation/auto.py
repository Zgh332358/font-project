# modules/02_char_segmentation/auto.py
import numpy as np
from typing import List
from .segmenter import CharSegmenter, CharImage, BoundingBox
from .projection import ProjectionSegmenter
from .contour import ContourSegmenter


class AutoSegmenter(CharSegmenter):
    """Automatically selects best segmentation algorithm based on image characteristics."""

    def __init__(self, projection_gap_threshold: float = 0.5,
                 contour_min_width: int = 5):
        self.projection = ProjectionSegmenter(gap_threshold=projection_gap_threshold)
        self.contour = ContourSegmenter(min_char_width=contour_min_width)

    def segment(self, image: np.ndarray, bbox: BoundingBox) -> List[CharImage]:
        x, y, w, h = bbox
        region = image[y:y+h, x:x+w]

        # Convert to grayscale and binarize
        if len(region.shape) == 3:
            gray = cv2.cvtColor(region, cv2.COLOR_RGB2GRAY)
        else:
            gray = region

        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV)

        # Analyze spacing
        projection = np.sum(binary, axis=0)
        if projection.max() > 0:
            projection = projection / projection.max()

        # Count number of gaps
        gap_threshold = 0.3
        gaps = 0
        in_gap = False
        for val in projection:
            if val < gap_threshold and not in_gap:
                gaps += 1
                in_gap = True
            elif val >= gap_threshold:
                in_gap = False

        # Estimate expected character count
        expected_chars = max(1, int(w / (h * 0.5)))

        # If gaps roughly match expected chars, use projection
        if abs(gaps - expected_chars + 1) <= 2:
            result = self.projection.segment(image, bbox)
            if len(result) >= expected_chars * 0.5:
                return result

        # Fall back to contour method
        return self.contour.segment(image, bbox)

    def segment_batch(self, images: List[np.ndarray], bboxes: List[BoundingBox]) -> List[List[CharImage]]:
        return [self.segment(img, bbox) for img, bbox in zip(images, bboxes)]
