# modules/04_vectorization/preprocess.py
import cv2
import numpy as np


def preprocess_for_vectorization(char_image: np.ndarray,
                                 denoise: bool = True,
                                 equalize_hist: bool = False) -> np.ndarray:
    """
    Preprocess character image for vectorization.

    Args:
        char_image: Input character image (grayscale or RGB)
        denoise: Apply median blur to remove noise
        equalize_hist: Apply histogram equalization

    Returns:
        Binary image (uint8, 0=background, 255=foreground)
    """
    # Convert to grayscale if needed
    if len(char_image.shape) == 3:
        gray = cv2.cvtColor(char_image, cv2.COLOR_RGB2GRAY)
    else:
        gray = char_image

    # Denoise
    if denoise:
        gray = cv2.medianBlur(gray, 3)

    # Histogram equalization (optional)
    if equalize_hist:
        gray = cv2.equalizeHist(gray)

    # Threshold (Otsu)
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    return binary


def calculate_skew_angle(image: np.ndarray) -> float:
    """
    Calculate skew angle of text (for deskewing).
    Simple implementation using Hough transform.
    """
    # Edge detection
    edges = cv2.Canny(image, 50, 150, apertureSize=3)

    # Hough lines
    lines = cv2.HoughLinesP(edges, 1, np.pi/180, 100,
                            minLineLength=100, maxLineGap=10)

    if lines is None or len(lines) == 0:
        return 0.0

    # Calculate angles
    angles = []
    for line in lines:
        x1, y1, x2, y2 = line[0]
        angle = np.degrees(np.arctan2(y2 - y1, x2 - x1))
        angles.append(angle)

    # Median angle
    median_angle = np.median(angles)

    return median_angle


def deskew(image: np.ndarray, angle: float = None) -> np.ndarray:
    """Rotate image to deskew."""
    if angle is None:
        angle = calculate_skew_angle(image)

    (h, w) = image.shape[:2]
    center = (w // 2, h // 2)

    M = cv2.getRotationMatrix2D(center, angle, 1.0)
    rotated = cv2.warpAffine(image, M, (w, h),
                              flags=cv2.INTER_CUBIC,
                              borderMode=cv2.BORDER_CONSTANT,
                              borderValue=255)

    return rotated
