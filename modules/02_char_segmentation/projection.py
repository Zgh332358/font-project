# modules/02_char_segmentation/projection.py
import numpy as np
import cv2
from typing import List
from .segmenter import CharSegmenter, CharImage, BoundingBox


class ProjectionSegmenter(CharSegmenter):
    """Segment using vertical projection (works for evenly-spaced characters)."""

    def __init__(self, gap_threshold: float = 0.5):
        """
        Args:
            gap_threshold: Threshold for detecting gaps (0-1, relative to char width)
        """
        self.gap_threshold = gap_threshold

    def segment(self, image: np.ndarray, bbox: BoundingBox) -> List[CharImage]:
        # Crop region
        x, y, w, h = bbox
        region = image[y:y+h, x:x+w]

        # Convert to grayscale if needed
        if len(region.shape) == 3:
            gray = cv2.cvtColor(region, cv2.COLOR_RGB2GRAY)
        else:
            gray = region

        # Binarize
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV)

        # Vertical projection (sum of black pixels per column)
        projection = np.sum(binary, axis=0)

        # Normalize
        if projection.max() > 0:
            projection = projection / projection.max()

        # Find gaps (where projection is near zero)
        threshold = self.gap_threshold
        in_char = False
        char_bounds = []

        for i, val in enumerate(projection):
            if val > threshold and not in_char:
                # Start of character
                start = i
                in_char = True
            elif val <= threshold and in_char:
                # End of character
                end = i
                char_bounds.append((start, end))
                in_char = False

        # Handle character at end
        if in_char:
            char_bounds.append((start, len(projection)))

        # Extract character images
        chars = []
        for idx, (start, end) in enumerate(char_bounds):
            char_img = region[:, start:end]
            char_bbox = BoundingBox(x + start, y, end - start, h)
            chars.append(CharImage(image=char_img, bbox=char_bbox, order=idx))

        return chars

    def segment_batch(self, images: List[np.ndarray], bboxes: List[BoundingBox]) -> List[List[CharImage]]:
        return [self.segment(img, bbox) for img, bbox in zip(images, bboxes)]
