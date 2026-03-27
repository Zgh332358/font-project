# modules/05_font_construction/fontforge_builder.py
import subprocess
import tempfile
import os
from pathlib import Path
from typing import Dict
from .builder import FontBuilder, FontMetrics


class FontForgeBuilder(FontBuilder):
    """Font construction using FontForge."""

    def __init__(self, fontforge_path: str = "fontforge"):
        self.fontforge_path = fontforge_path

    def build_font(self, glyphs: Dict[str, str], metrics: FontMetrics,
                   output_format: str = "otf",
                   font_name: str = "GeneratedFont") -> bytes:
        """Build font using FontForge."""
        # Create temporary directory for SVGs and script
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            # Write SVG files
            svg_files = []
            for char, svg_data in glyphs.items():
                svg_path = tmp_path / f"char_{ord(char)}.svg"
                # svg_data can be string (path data) or file path
                if isinstance(svg_data, str) and svg_data.startswith('<'):
                    # It's SVG content
                    svg_path.write_text(svg_data)
                else:
                    # Assume it's a file path to copy
                    if isinstance(svg_data, (str, Path)):
                        import shutil
                        shutil.copy(svg_data, svg_path)
                svg_files.append(str(svg_path))

            # Generate font file path
            output_path = tmp_path / f"output.{output_format}"

            # Build font
            self.build_font_from_svg_files(
                tmp_path,
                output_path,
                metrics,
                font_name
            )

            # Read result
            if output_path.exists():
                return output_path.read_bytes()
            else:
                raise RuntimeError(f"Font generation failed: {output_path} not created")

    def build_font_from_svg_files(self, svg_dir: Path, output_path: Path,
                                  metrics: FontMetrics, font_name: str):
        """Build font from SVG files using FontForge script."""
        # Find SVG files
        svg_files = list(svg_dir.glob("*.svg"))
        if not svg_files:
            raise ValueError(f"No SVG files found in {svg_dir}")

        # Build FontForge Python script
        ff_script = f"""
import fontforge
import os

font = fontforge.font()
font.fontname = "{font_name}"
font.fullname = "{font_name} Regular"
font.familyname = "{font_name}"
font.weight = "Regular"
font.em = 1000
font.ascent = {metrics.ascent}
font.descent = {metrics.descent}

# Import each SVG as a glyph
svg_files = {str([str(f) for f in svg_files])}
for svg_file in svg_files:
    try:
        # Extract character from filename: char_XXXXX.svg or char_<char>.svg
        filename = os.path.basename(svg_file)
        # Try to extract unicode from pattern like char_中.svg or char_65.svg
        if '_' in filename:
            char_part = filename.split('_', 1)[1].split('.')[0]
            if char_part.isdigit():
                unicode = int(char_part)
                char = chr(unicode)
            else:
                char = char_part
                unicode = ord(char) if len(char) == 1 else 0
        else:
            char = '?'
            unicode = 0

        if unicode == 0:
            print(f"Skipping {{filename}}: cannot determine unicode")
            continue

        glyph = font.createChar(unicode, char)
        glyph.importOutlines(str(svg_file))
        glyph.width = {metrics.char_width}

        print(f"Added glyph {{char}} (U+{unicode:04X})")
    except Exception as e:
        print(f"Error processing {{svg_file}}: {{e}}")

print(f"Creating font with {{len(font.glyphs())}} glyphs...")
font.generate("{str(output_path)}")
font.close()
print("Font generated successfully")
"""

        # Write script to temp file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(ff_script)
            script_path = f.name

        try:
            # Run FontForge
            cmd = [self.fontforge_path, '-script', script_path, '-quiet']
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )

            if result.returncode != 0:
                raise RuntimeError(f"FontForge failed (exit {result.returncode}):\n{result.stderr}")

            # Check output was created
            if not output_path.exists():
                raise FileNotFoundError(f"FontForge did not create output file: {output_path}")

        finally:
            # Cleanup script
            os.unlink(script_path)
