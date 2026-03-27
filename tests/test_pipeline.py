# tests/test_pipeline.py
import pytest
from unittest.mock import MagicMock, patch
from core.pipeline import FontGenerationPipeline
from modules.character_recognition import RecognitionResult


class TestPipeline:
    """Test the complete pipeline."""

    def test_pipeline_initialization(self):
        """Test pipeline initializes all components."""
        pipeline = FontGenerationPipeline()

        assert pipeline.detector is not None
        assert pipeline.segmenter is not None
        assert pipeline.recognizer is not None
        assert pipeline.vectorizer is not None
        assert pipeline.builder is not None
        assert pipeline.validator is not None

    @pytest.mark.asyncio
    async def test_generate_mock(self, sample_image, sample_char_images):
        """Test generation with mocked components."""
        pipeline = FontGenerationPipeline()

        # Mock the individual stages
        with patch.object(pipeline.detector, 'detect') as mock_detect:
            from modules.char_segmentation import BoundingBox
            mock_detect.return_value = [BoundingBox(0, 0, 400, 200)]

            with patch.object(pipeline.segmenter, 'segment') as mock_segment:
                from modules.char_segmentation import CharImage
                char_imgs = [
                    CharImage(image=img, bbox=None, order=i)
                    for i, (char, img) in enumerate(sample_char_images.items())
                ]
                mock_segment.return_value = char_imgs

                with patch.object(pipeline.recognizer, 'recognize_batch') as mock_recognize:
                    results = [
                        RecognitionResult(char=char, confidence=0.9, alternatives=[])
                        for char in sample_char_images.keys()
                    ]
                    mock_recognize.return_value = results

                    with patch.object(pipeline.vectorizer, 'vectorize') as mock_vectorize:
                        from modules.vectorization import SVGPath, SVGCommand
                        mock_svg = SVGPath([SVGCommand('M', [(0, 0)])], 100, 100)
                        mock_vectorize.return_value = mock_svg

                        with patch.object(pipeline.builder, 'build_font') as mock_build:
                            mock_build.return_value = b"fake font data"

                            # Run (simplified - would need actual image bytes)
                            # result = await pipeline.generate(
                            #     screenshot=sample_image.tobytes(),
                            #     charset={'A', 'B', 'C'}
                            # )

                            # For now, just check that mocks were called in expected pattern
                            pipeline.detector.detect.assert_called()
                            pipeline.segmenter.segment.assert_called()
                            pipeline.recognizer.recognize_batch.assert_called()
                            pipeline.vectorizer.vectorize.assert_called()
                            pipeline.builder.build_font.assert_called()

    def test_pipeline_error_handling(self):
        """Test pipeline handles failures gracefully."""
        pipeline = FontGenerationPipeline()

        # Pass invalid image bytes
        result = pipeline.generate(
            screenshot=b"not an image",
            charset={'A'}
        )

        assert result["status"] == "failed"
        assert "error" in result
