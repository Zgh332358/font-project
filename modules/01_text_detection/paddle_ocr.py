# modules/01_text_detection/paddle_ocr.py
import numpy as np
from typing import List
from .detector import TextDetector, BoundingBox

try:
    from paddleocr import PaddleOCR
    PADDLE_AVAILABLE = True
except ImportError:
    PADDLE_AVAILABLE = False


class PaddleOCRDetector(TextDetector):
    """Text detection using PaddleOCR."""

    def __init__(self, use_gpu: bool = False, lang: str = "ch"):
        if not PADDLE_AVAILABLE:
            raise ImportError(
                "PaddleOCR not installed. Install with: pip install paddleocr paddlepaddle"
            )

        self.ocr = PaddleOCR(
            det=True,
            rec=False,  # We only need detection
            use_angle_cls=True,
            lang=lang,
            use_gpu=use_gpu,
            show_log=False
        )

    def detect(self, image: np.ndarray) -> List[BoundingBox]:
        # PaddleOCR expects BGR or file path
        if len(image.shape) == 3 and image.shape[2] == 3:
            # Convert RGB to BGR for PaddleOCR
            image_bgr = image[:, :, ::-1]
        else:
            image_bgr = image

        result = self.ocr.det(image_bgr)

        boxes = []
        if result and len(result) > 0:
            for line in result:
                # Each line is [ [x1,y1], [x2,y2], [x3,y3], [x4,y4], confidence ]
                box_points = line[0]
                confidence = line[1]

                # Convert polygon to bounding rectangle
                xs = [p[0] for p in box_points]
                ys = [p[1] for p in box_points]
                x, y = int(min(xs)), int(min(ys))
                w, h = int(max(xs) - x), int(max(ys) - y)

                boxes.append(BoundingBox(x, y, w, h, float(confidence)))

        # Sort by position (top-to-bottom, then left-to-right)
        boxes.sort(key=lambda b: (b.y, b.x))

        return boxes

    def detect_batch(self, images: List[np.ndarray]) -> List[List[BoundingBox]]:
        # For simplicity, process one by one
        # Could be optimized with batch processing if needed
        return [self.detect(img) for img in images]
