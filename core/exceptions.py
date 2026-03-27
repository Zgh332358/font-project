# core/exceptions.py


class FontGenerationError(Exception):
    """Base exception for font generation errors."""
    pass


class ImageProcessingError(FontGenerationError):
    """Raised when image processing fails."""
    pass


class TextDetectionError(FontGenerationError):
    """Raised when text detection fails."""
    pass


class CharacterSegmentationError(FontGenerationError):
    """Raised when character segmentation fails."""
    pass


class OCRError(FontGenerationError):
    """Raised when OCR fails."""
    pass


class VectorizationError(FontGenerationError):
    """Raised when vectorization fails."""
    pass


class FontBuildError(FontGenerationError):
    """Raised when font building fails."""
    pass


class GlyphCompletionError(FontGenerationError):
    """Raised when glyph completion fails."""
    pass


class ValidationError(FontGenerationError):
    """Raised when font validation fails."""
    pass
