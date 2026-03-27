# modules/06_glyph_completion/__init__.py
from .completer import GlyphCompleter, StyleFeatures
from .google_fonts import GoogleFontsCompleter
from .style_analyzer import StyleAnalyzer

COMPLETERS = {
    "google_fonts": GoogleFontsCompleter,
}


def create_completer(completer_type: str = "google_fonts", **kwargs):
    """Factory for creating glyph completers."""
    if completer_type not in COMPLETERS:
        raise ValueError(
            f"Unknown completer: {completer_type}. "
            f"Available: {list(COMPLETERS.keys())}"
        )
    return COMPLETERS[completer_type](**kwargs)
