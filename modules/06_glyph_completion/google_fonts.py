# modules/06_glyph_completion/google_fonts.py
import requests
import tempfile
from pathlib import Path
from typing import Set, Dict, Optional
from fontTools.ttLib import TTFont
from .completer import GlyphCompleter, StyleFeatures
from modules.04_vectorization.potrace_wrapper import PotraceWrapper


class GoogleFontsCompleter(GlyphCompleter):
    """Complete missing glyphs by downloading fonts from Google Fonts."""

    GOOGLE_FONTS_API_URL = "https://www.googleapis.com/webfonts/v1/webfonts"

    def __init__(self, api_key: str, cache_dir: Optional[Path] = None):
        """
        Args:
            api_key: Google Fonts API key
            cache_dir: Optional directory to cache downloaded fonts
        """
        self.api_key = api_key
        self.cache_dir = cache_dir or Path("./data/cache/google_fonts")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.vectorizer = PotraceWrapper()

    def complete(self, existing_chars: Set[str],
                 required_chars: Set[str],
                 style_hint: Optional[StyleFeatures] = None) -> Dict[str, SVGPath]:
        """Complete missing glyphs."""
        missing = required_chars - existing_chars
        if not missing:
            return {}

        # If no style hint, use simple defaults
        if style_hint is None:
            style_hint = StyleFeatures()

        # Find a suitable Google Font
        font_family = self._find_suitable_font(style_hint)

        if not font_family:
            print(f"Warning: No suitable Google Font found for style {style_hint.to_dict()}")
            return {}

        # Download or get cached font
        ttf_path = self._download_font(font_family)

        if not ttf_path or not ttf_path.exists():
            print(f"Warning: Could not download font {font_family}")
            return {}

        # Extract glyphs for missing characters
        glyphs = self._extract_glyphs(ttf_path, missing)

        # Convert to SVG paths
        svg_glyphs = {}
        for char, glyph_data in glyphs.items():
            svg_path = self._glyph_to_svg(glyph_data)
            if svg_path:
                svg_glyphs[char] = svg_path

        return svg_glyphs

    def _find_suitable_font(self, style: StyleFeatures) -> Optional[str]:
        """Find a Google Font that matches the style."""
        try:
            response = requests.get(
                self.GOOGLE_FONTS_API_URL,
                params={"key": self.api_key, "sort": "popularity"},
                timeout=10
            )

            if response.status_code != 200:
                return None

            fonts = response.json().get("items", [])

            # Simple matching heuristic
            for font in fonts:
                family = font["family"]
                category = font.get("category", "")

                # Check if font supports our criteria
                if self._matches_style(family, category, style):
                    return family

            # Fallback to a commonly available font
            return "Noto Sans"

        except Exception as e:
            print(f"Error querying Google Fonts: {e}")
            return None

    def _matches_style(self, family: str, category: str, style: StyleFeatures) -> bool:
        """Check if a font matches the style (simplified)."""
        # This is a simplified matching - in reality would need more sophisticated logic
        family_lower = family.lower()

        if style.is_serif:
            serif_keywords = ["serif", "times", "georgia", "merriweather"]
            if any(kw in family_lower for kw in serif_keywords):
                return True
        else:
            sans_keywords = ["sans", "roboto", "open sans", "helvetica", "arial"]
            if any(kw in family_lower for kw in sans_keywords):
                return True

        # Check weight (simplified)
        if style.weight == "Bold" and ("bold" in family_lower or "black" in family_lower):
            return True

        return False

    def _download_font(self, font_family: str) -> Optional[Path]:
        """Download a font from Google Fonts or get from cache."""
        cache_file = self.cache_dir / f"{font_family.replace(' ', '_')}.ttf"

        if cache_file.exists():
            return cache_file

        # Download from Google Fonts (simplified - actual download URL differs)
        try:
            # For demo purposes, we'd need to construct proper download URL
            # Google Fonts CSS API: https://fonts.googleapis.com/css2?family=...
            # This is placeholder - real implementation needs to fetch actual TTF
            print(f"Font download not implemented for {font_family}")
            return None
        except Exception as e:
            print(f"Error downloading font: {e}")
            return None

    def _extract_glyphs(self, ttf_path: Path, chars: Set[str]) -> Dict[str, any]:
        """Extract glyphs for specified characters from TTF."""
        glyphs = {}

        try:
            font = TTFont(str(ttf_path))

            # Get character to glyph mapping
            cmap = font['cmap'].getBestCmap()

            for char in chars:
                code = ord(char)
                if code in cmap:
                    glyph_name = cmap[code]

                    # Get glyph data (for TrueType fonts)
                    if 'glyf' in font:
                        glyph_table = font['glyf']
                        if glyph_name in glyph_table:
                            glyph = glyph_table[glyph_name]
                            glyphs[char] = {
                                'glyph': glyph,
                                'glyph_name': glyph_name,
                                'font': font
                            }

            font.close()

        except Exception as e:
            print(f"Error extracting glyphs: {e}")

        return glyphs

    def _glyph_to_svg(self, glyph_data: Dict) -> Optional[SVGPath]:
        """Convert a glyph to SVG path (simplified)."""
        # This is a placeholder - actual glyph-to-SVG conversion is complex
        # Would need to:
        # 1. Extract glyph outlines from glyf table
        # 2. Convert to Bezier curves
        # 3. Format as SVG path

        print("Glyph to SVG conversion not fully implemented")
        return None
