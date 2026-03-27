# api/models/schemas.py
from pydantic import BaseModel, Field
from typing import Set, Optional, List, Dict, Any
from datetime import datetime


class FontGenerateRequest(BaseModel):
    """Request to generate a font."""
    charset: str = Field("common", description="Character set type: common, all, custom")
    custom_chars: Optional[Set[str]] = Field(None, description="Custom character set")
    format: str = Field("otf", description="Output format: otf or ttf")
    auto_complete: bool = Field(True, description="Auto-complete missing characters")
    vectorization_quality: str = Field("balanced", description="Quality: high, balanced, fast")
    async: bool = Field(False, description="Process asynchronously")
    font_name: Optional[str] = Field(None, description="Custom font name")


class FontGenerateResponse(BaseModel):
    """Response from font generation."""
    task_id: str
    status: str
    font_name: str
    font_url: Optional[str] = None
    preview_url: Optional[str] = None
    stats: Optional[Dict[str, Any]] = None
    validation: Optional[Dict[str, Any]] = None


class TaskStatusResponse(BaseModel):
    """Task status response."""
    task_id: str
    status: str  # pending, processing, completed, failed
    created_at: datetime
    completed_at: Optional[datetime] = None
    progress: Optional[Dict[str, Any]] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class ValidationReport(BaseModel):
    """Validation report."""
    is_valid: bool
    issues: List[Dict[str, Any]]
    total_glyphs: int
    missing_glyphs: int


class ErrorResponse(BaseModel):
    """Error response."""
    error: str
    message: str
    details: Optional[Dict[str, Any]] = None
