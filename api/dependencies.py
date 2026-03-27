# api/dependencies.py
from typing import Optional
from pathlib import Path
from core.config import settings
from storage.font_storage import FontStorage

# Global storage instance
_storage: Optional[FontStorage] = None


def get_storage() -> FontStorage:
    """Get or create storage instance."""
    global _storage
    if _storage is None:
        _storage = FontStorage(settings.output_path)
    return _storage


def get_pipeline():
    """Get pipeline instance."""
    from core.pipeline import FontGenerationPipeline
    return FontGenerationPipeline()
