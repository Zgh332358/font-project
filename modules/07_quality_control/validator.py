# modules/07_quality_control/validator.py
from typing import List, Optional
from pathlib import Path
from dataclasses import dataclass


@dataclass
class ValidationIssue:
    """A validation issue found."""
    severity: str  # "error", "warning", "info"
    message: str
    glyph: Optional[str] = None


@dataclass
class ValidationReport:
    """Validation report."""
    is_valid: bool
    issues: List[ValidationIssue]
    metrics: dict

    def has_errors(self) -> bool:
        """Check if report has any error-level issues."""
        return any(issue.severity == "error" for issue in self.issues)

    def has_warnings(self) -> bool:
        """Check if report has any warning-level issues."""
        return any(issue.severity == "warning" for issue in self.issues)


class FontValidator:
    """Validate generated fonts."""

    def validate(self, font_path: Path, charset: Optional[Set[str]] = None) -> ValidationReport:
        """
        Validate a font file.

        Args:
            font_path: Path to the font file (OTF/TTF)
            charset: Optional set of required characters

        Returns:
            ValidationReport
        """
        issues = []
        metrics = {}

        try:
            from fontTools.ttLib import TTFont

            font = TTFont(str(font_path))

            # Basic checks
            glyph_order = font.getGlyphOrder()
            metrics["glyph_count"] = len(glyph_order)

            # Check font format
            metrics["format"] = font.sfntVersion
            if font.sfntVersion not in ("\x00\x01\x00\x00", "OTTO", "true"):
                issues.append(ValidationIssue(
                    severity="error",
                    message=f"Unsupported font format: {font.sfntVersion}"
                ))

            # Check for required characters
            if charset:
                missing = []
                for char in charset:
                    if ord(char) not in font.getBestCmap().keys():
                        missing.append(char)

                if missing:
                    issues.append(ValidationIssue(
                        severity="error" if len(missing) > len(charset) * 0.1 else "warning",
                        message=f"Missing {len(missing)} required characters",
                        glyph=None
                    ))

            # Check glyph outlines (simplified)
            if 'glyf' in font:
                glyf_table = font['glyf']
                for glyph_name in glyph_order[:10]:  # Sample first 10
                    try:
                        glyph = glyf_table[glyph_name]
                        if glyph is None:
                            continue

                        # Check for self-intersection (basic check)
                        # In practice, this would need proper outline analysis
                        pass
                    except:
                        pass

            font.close()

        except Exception as e:
            issues.append(ValidationIssue(
                severity="error",
                message=f"Failed to load font: {str(e)}"
            ))

        is_valid = not any(issue.severity == "error" for issue in issues)

        return ValidationReport(
            is_valid=is_valid,
            issues=issues,
            metrics=metrics
        )
