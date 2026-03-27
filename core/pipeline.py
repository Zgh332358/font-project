# core/pipeline.py
from typing import Dict, Set, Optional, List
from pathlib import Path
import uuid
from datetime import datetime
import asyncio

from .config import settings
from .exceptions import FontGenerationError
from modules.text_detection import create_detector, BoundingBox as DetectorBBox
from modules.char_segmentation import create_segmenter, BoundingBox as SegBBox, CharImage
from modules.character_recognition import create_recognizer, RecognitionResult
from modules.vectorization import create_vectorizer, SVGPath
from modules.font_construction import create_builder, FontBuilder, FontMetrics
from modules.glyph_completion import create_completer, GlyphCompleter, StyleFeatures
from modules.quality_control import FontValidator, PreviewGenerator


class FontGenerationPipeline:
    """
    Orchestrates the font generation pipeline.

    Flow:
    1. Text Detection → 2. Char Segmentation → 3. OCR →
    4. Vectorization → 5. Font Building → [6. Glyph Completion] → 7. Validation
    """

    def __init__(self, config=None):
        self.config = config or settings

        # Initialize components
        self.detector = create_detector(
            detector_type=self.config.OCR_ENGINE,
            use_gpu=getattr(self.config, 'PADDLE_USE_GPU', False)
        )
        self.segmenter = create_segmenter(segmenter_type="auto")
        self.recognizer = create_recognizer(
            recognizer_type=self.config.OCR_ENGINE,
            use_gpu=getattr(self.config, 'PADDLE_USE_GPU', False)
        )
        self.vectorizer = create_vectorizer(
            vectorizer_type="potrace",
            turd_size=getattr(self.config, 'POTRACE_TURD_SIZE', 2),
            opt_tolerance=getattr(self.config, 'POTRACE_OPT_TOLERANCE', 0.2)
        )
        self.builder = create_builder(
            builder_type="fontforge",
            fontforge_path=getattr(self.config, 'FONTFORGE_PATH', 'fontforge')
        )
        self.validator = FontValidator()
        self.preview_generator = PreviewGenerator()

        # Optional completer (only if API key available)
        self.completer: Optional[GlyphCompleter] = None
        if getattr(self.config, 'GOOGLE_FONTS_API_KEY', None):
            self.completer = create_completer(
                completer_type="google_fonts",
                api_key=self.config.GOOGLE_FONTS_API_KEY,
                cache_dir=self.config.cache_path / "google_fonts"
            )

    async def generate(self,
                       screenshot: bytes,
                       charset: Set[str],
                       font_name: str = "GeneratedFont",
                       output_format: str = "otf",
                       auto_complete: bool = True,
                       task_id: Optional[str] = None) -> Dict:
        """
        Generate font from screenshot.

        Args:
            screenshot: Image file bytes
            charset: Set of required characters
            font_name: Name for the generated font
            output_format: "otf" or "ttf"
            auto_complete: Whether to auto-complete missing chars
            task_id: Optional task ID (generated if not provided)

        Returns:
            Dictionary with results including font_path, report, stats
        """
        import cv2
        import numpy as np
        from io import BytesIO

        task_id = task_id or str(uuid.uuid4())
        start_time = datetime.now()

        try:
            # Load image
            nparr = np.frombuffer(screenshot, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            if image is None:
                raise FontGenerationError("Failed to decode image")

            # Step 1: Text Detection
            regions = self.detector.detect(image)

            # Step 2: Character Segmentation
            all_chars: List[CharImage] = []
            for region in regions:
                chars = self.segmenter.segment(image, region)
                all_chars.extend(chars)

            # Step 3: Character Recognition
            char_images = [char.image for char in all_chars]
            recognition_results = self.recognizer.recognize_batch(char_images)

            # Map recognized characters to images
            char_map: Dict[str, np.ndarray] = {}
            for char_img, result in zip(all_chars, recognition_results):
                if result.char != "?" and result.confidence > 0.5:
                    char_map[result.char] = char_img.image

            # Step 4: Vectorization
            svg_glyphs: Dict[str, SVGPath] = {}
            for char, char_img in char_map.items():
                svg_path = self.vectorizer.vectorize(char_img)
                svg_glyphs[char] = svg_path

            # Step 5: Calculate Metrics
            metrics = FontMetrics()
            if char_map:
                from modules.font_construction.metrics import calculate_metrics
                metrics = calculate_metrics(char_map)

            # Step 6: Glyph Completion (if needed)
            if auto_complete and self.completer:
                existing = set(svg_glyphs.keys())
                missing = charset - existing
                if missing:
                    # Analyze style from existing chars
                    style = StyleFeatures()  # TODO: extract from char_map
                    additional = self.completer.complete(existing, charset, style)
                    svg_glyphs.update(additional)

            # Step 7: Build Font
            # Convert SVGPath to strings for FontForge builder
            glyph_data = {}
            for char, svg_path in svg_glyphs.items():
                # For simplicity, store path data as string
                glyph_data[char] = svg_path.to_svg_string()

            font_bytes = self.builder.build_font(
                glyphs=glyph_data,
                metrics=metrics,
                output_format=output_format,
                font_name=font_name
            )

            # Step 8: Validation
            # Save temporarily for validation
            temp_font_path = Path(f"/tmp/{task_id}.{output_format}")
            temp_font_path.write_bytes(font_bytes)

            report = self.validator.validate(temp_font_path, charset)

            # Generate preview
            preview_path = Path(f"/tmp/{task_id}_preview.png")
            self.preview_generator.generate_sample_preview(
                temp_font_path, preview_path
            )

            # Cleanup temp files
            temp_font_path.unlink(missing_ok=True)
            preview_path.unlink(missing_ok=True)

            # Calculate stats
            elapsed = (datetime.now() - start_time).total_seconds()
            stats = {
                "total_chars": len(charset),
                "recognized_chars": len(char_map),
                "final_glyphs": len(svg_glyphs),
                "processing_time": elapsed
            }

            return {
                "task_id": task_id,
                "status": "completed",
                "font_name": font_name,
                "font_data": font_bytes,
                "validation": report,
                "preview_data": None,  # Would generate and return
                "stats": stats
            }

        except Exception as e:
            return {
                "task_id": task_id,
                "status": "failed",
                "error": str(e)
            }
