# modules/02_char_segmentation/contour.py
import numpy as np
import cv2
from typing import List
from .segmenter import CharSegmenter, CharImage, BoundingBox


class ContourSegmenter(CharSegmenter):
    """Segment using contour detection."""

    def __init__(self, min_char_width: int = 5, max_char_width_ratio: float = 0.5):
        """
        Args:
            min_char_width: Minimum character width in pixels
            max_char_width_ratio: Maximum char width as ratio of region width
        """
        self.min_char_width = min_char_width
        self.max_char_width_ratio = max_char_width_ratio

    def segment(self, image: np.ndarray, bbox: BoundingBox) -> List[CharImage]:
        x, y, w, h = bbox
        region = image[y:y+h, x:x+w]

        # Preprocess
        if len(region.shape) == 3:
            gray = cv2.cvtColor(region, cv2.COLOR_RGB2GRAY)
        else:
            gray = region

        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV)

        # Find contours
        contours, _ = cv2.findContours(
            binary,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

        # Get bounding boxes
        char_boxes = []
        for contour in contours:
            cx, cy, cw, ch = cv2.boundingRect(contour)

            # Filter tiny contours (noise)
            if cw < self.min_char_width or ch < self.min_char_width:
                continue

            # Filter unusually wide contours (might be multiple chars)
            if cw > w * self.max_char_width_ratio:
                continue

            char_boxes.append((cx, cy, cw, ch))

        # Sort by x position
        char_boxes.sort(key=lambda b: b[0])

        # Create CharImage objects
        chars = []
        for idx, (cx, cy, cw, ch) in enumerate(char_boxes):
            char_img = region[cy:cy+ch, cx:cx+cw]
            char_bbox = BoundingBox(x + cx, y + cy, cw, ch)
            chars.append(CharImage(image=char_img, bbox=char_bbox, order=idx))

        return chars

    def segment_batch(self, images: List[np.ndarray], bboxes: List[BoundingBox]) -> List[List[CharImage]]:
        return [self.segment(img, bbox) for img, bbox in zip(images, bboxes)]
