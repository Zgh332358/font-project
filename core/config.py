# core/config.py
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    # Paths
    UPLOAD_DIR: str = Field(default="./data/uploads", description="Uploaded images storage")
    OUTPUT_DIR: str = Field(default="./data/fonts", description="Generated fonts storage")
    PREVIEW_DIR: str = Field(default="./data/previews", description="Preview images storage")
    CACHE_DIR: str = Field(default="./data/cache", description="Cache storage")

    # OCR Configuration
    OCR_ENGINE: str = Field(default="paddle", description="OCR engine: paddle, easy, or tesseract")
    PADDLE_MODEL_DIR: Optional[str] = Field(default=None, description="Custom PaddleOCR model directory")
    PADDLE_USE_GPU: bool = Field(default=False, description="Use GPU for PaddleOCR")

    # Vectorization
    VECTORIZATION_QUALITY: str = Field(
        default="balanced",
        description="Quality preset: high, balanced, fast"
    )
    POTRACE_TURD_SIZE: int = Field(default=2, ge=0, le=10, description="Potrace noise filter")
    POTRACE_OPT_TOLERANCE: float = Field(
        default=0.2,
        ge=0.0,
        le=1.0,
        description="Curve optimization tolerance"
    )

    # FontForge
    FONTFORGE_PATH: str = Field(default="/usr/bin/fontforge", description="FontForge executable path")
    FONT_EM_SIZE: int = Field(default=1000, description="EM square size for font")

    # Google Fonts
    GOOGLE_FONTS_API_KEY: Optional[str] = Field(default=None, description="API key for Google Fonts")

    # Default metrics (used when insufficient data)
    DEFAULT_ASCENT: int = Field(default=800, description="Default ascent value")
    DEFAULT_DESCENT: int = Field(default=200, description="Default descent value")
    DEFAULT_CHAR_WIDTH: int = Field(default=600, description="Default character width (monospace)")

    # Server
    HOST: str = Field(default="0.0.0.0", description="Server host")
    PORT: int = Field(default=8000, description="Server port")
    DEBUG: bool = Field(default=False, description="Debug mode")

    class Config:
        env_file = ".env"
        case_sensitive = True

    @property
    def upload_path(self) -> Path:
        from pathlib import Path
        return Path(self.UPLOAD_DIR)

    @property
    def output_path(self) -> Path:
        from pathlib import Path
        return Path(self.OUTPUT_DIR)

    @property
    def preview_path(self) -> Path:
        from pathlib import Path
        return Path(self.PREVIEW_DIR)

    @property
    def cache_path(self) -> Path:
        from pathlib import Path
        return Path(self.CACHE_DIR)


# Global settings instance
settings = Settings()
