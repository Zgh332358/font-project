# modules/04_vectorization/potrace_wrapper.py
import numpy as np
import cv2
import subprocess
import tempfile
from pathlib import Path
from typing import List
from .vectorizer import Vectorizer, SVGPath, SVGCommand


class PotraceWrapper(Vectorizer):
    """Vectorization using potrace command-line tool."""

    def __init__(self, turd_size: int = 2, opt_tolerance: float = 0.2,
                 potrace_path: str = "potrace"):
        """
        Args:
            turd_size: Ignore patches smaller than this (pixels)
            opt_tolerance: Curve optimization tolerance (0-1)
            potrace_path: Path to potrace executable
        """
        self.turd_size = turd_size
        self.opt_tolerance = opt_tolerance
        self.potrace_path = potrace_path

    def vectorize(self, char_image: np.ndarray) -> SVGPath:
        """Convert single character image to SVG path."""
        # Preprocess
        binary = self._preprocess(char_image)

        # Save as PBM (potrace format)
        with tempfile.NamedTemporaryFile(suffix='.pbm', delete=False) as pbm_file:
            pbm_path = Path(pbm_file.name)
            cv2.imwrite(str(pbm_path), binary)

        # Output SVG
        with tempfile.NamedTemporaryFile(suffix='.svg', delete=False) as svg_file:
            svg_path = Path(svg_file.name)

        try:
            # Run potrace
            cmd = [
                self.potrace_path,
                str(pbm_path),
                '-s',  # SVG output
                '-o', str(svg_path),
                '-t', str(self.turd_size),
                '-a', str(self.opt_tolerance)
            ]
            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode != 0:
                raise RuntimeError(f"Potrace failed: {result.stderr}")

            # Parse SVG
            svg_path_obj = self._parse_svg(svg_path, char_image.shape)

        finally:
            # Cleanup temp files
            pbm_path.unlink(missing_ok=True)
            svg_path.unlink(missing_ok=True)

        return svg_path_obj

    def vectorize_batch(self, char_images: List[np.ndarray]) -> List[SVGPath]:
        return [self.vectorize(img) for img in char_images]

    def _preprocess(self, image: np.ndarray) -> np.ndarray:
        """Preprocess image for potrace."""
        # Ensure binary
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        else:
            gray = image

        # Otsu thresholding (invert: black text on white)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

        # Ensure proper type
        binary = binary.astype(np.uint8)

        return binary

    def _parse_svg(self, svg_path: Path, original_shape: tuple) -> SVGPath:
        """Parse SVG file and extract path commands."""
        import xml.etree.ElementTree as ET

        tree = ET.parse(svg_path)
        root = tree.getroot()

        # SVG namespace
        ns = {'svg': 'http://www.w3.org/2000/svg'}

        # Find path element
        path_elem = root.find('.//svg:path', ns)
        if path_elem is None:
            # Try without namespace
            path_elem = root.find('.//path')

        if path_elem is None:
            raise ValueError("No path element found in SVG")

        d = path_elem.get('d', '')

        # Parse path data (simplified)
        commands = self._parse_path_data(d)

        # Get viewBox or width/height to determine scale
        viewbox = root.get('viewBox')
        if viewbox:
            _, _, w, h = map(float, viewbox.split())
        else:
            h, w = original_shape[:2]

        return SVGPath(commands, int(w), int(h))

    def _parse_path_data(self, d: str) -> List[SVGCommand]:
        """Parse SVG path data string into commands."""
        import re

        commands = []
        # Simple regex to split into commands
        # Pattern: command letter followed by numbers
        pattern = r'([MmLlCcQqZz])\s*([^MmLlCcQqZz]*)'

        for match in re.finditer(pattern, d):
            cmd_type = match.group(1)
            args_str = match.group(2).strip()

            # Parse coordinates
            if args_str:
                nums = [float(n) for n in re.split(r'[,\s]+', args_str) if n]
                points = list(zip(nums[::2], nums[1::2]))
            else:
                points = []

            commands.append(SVGCommand(cmd_type, points))

        return commands
