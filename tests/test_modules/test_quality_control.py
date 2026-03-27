# tests/test_modules/test_quality_control.py
import pytest
from pathlib import Path
from modules.quality_control import FontValidator, PreviewGenerator, ValidationReport


def test_validator_initialization():
    """Test validator can be instantiated."""
    validator = FontValidator()
    assert validator is not None
    assert hasattr(validator, 'validate')


def test_validate_nonexistent_font():
    """Test validating a font that doesn't exist."""
    validator = FontValidator()
    report = validator.validate(Path("nonexistent.ttf"))

    assert isinstance(report, ValidationReport)
    assert not report.is_valid
    assert len(report.issues) > 0
    assert any(issue.severity == "error" for issue in report.issues)


def test_preview_generator_initialization():
    """Test preview generator can be instantiated."""
    generator = PreviewGenerator()
    assert generator is not None
    assert hasattr(generator, 'generate_sample_preview')


def test_preview_generator_with_mock_font():
    """Test preview generation (requires actual font file)."""
    # This test would need a real font file to work
    # For now, just test initialization
    generator = PreviewGenerator(preview_size=(800, 600))
    assert generator.preview_size == (800, 600)


def test_validation_report_has_errors():
    """Test ValidationReport helper methods."""
    issues = [
        ValidationIssue("error", "Test error"),
        ValidationIssue("warning", "Test warning"),
        ValidationIssue("info", "Test info")
    ]
    report = ValidationReport(is_valid=False, issues=issues, metrics={})

    assert report.has_errors() is True
    assert report.has_warnings() is True
