#!/usr/bin/env python3
"""
Proof of Concept: Single character image → OTF font

Steps:
1. Load character image
2. Vectorize with potrace
3. Build font with FontForge
4. Validate output
"""

import sys
import os
import subprocess
import tempfile
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

def vectorize_with_potrace(image_path, output_svg):
    """Convert PNG to SVG using potrace."""
    print(f"[1/3] Vectorizing {image_path} → {output_svg}...")

    # Convert to PBM (potrace format)
    import cv2
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    _, binary = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY_INV)

    pbm_path = output_svg.with_suffix('.pbm')
    cv2.imwrite(str(pbm_path), binary)

    # Run potrace
    cmd = ['potrace', str(pbm_path), '-s', '-o', str(output_svg)]
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"Potrace failed: {result.stderr}")
        raise RuntimeError("Vectorization failed")

    print(f"  ✓ Vectorization complete")
    return output_svg

def build_font_with_fontforge(svg_paths, output_otf, font_name="TestFont"):
    """Build OTF font from SVG files using FontForge."""
    print(f"[2/3] Building font with FontForge → {output_otf}...")

    # Create Python script for FontForge
    ff_script = f"""
import fontforge
import os

font = fontforge.font()
font.fontname = "{font_name}"
font.fullname = "{font_name} Regular"
font.familyname = "{font_name}"
font.weight = "Regular"
font.em = 1000
font.ascent = 800
font.descent = 200

# Import each SVG as a glyph
for svg_file in {svg_paths}:
    char = os.path.basename(svg_file).split('_')[1].split('.')[0]  # Extract "中" from char_中.svg
    if char == " ":
        continue
    unicode = ord(char)

    glyph = font.createChar(unicode, char)
    glyph.importOutlines(str(svg_file))
    glyph.width = 600

print(f"Creating font with {{len(font.glyphs())}} glyphs...")
font.generate("{output_otf}")
font.close()
"""

    # Write script to temp file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(ff_script)
        script_path = f.name

    # Run FontForge
    cmd = ['fontforge', '-script', script_path]
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"FontForge failed: {result.stderr}")
        raise RuntimeError("Font building failed")

    print(f"  ✓ Font built: {output_otf}")
    os.unlink(script_path)
    return output_otf

def validate_font(font_path):
    """Basic validation of generated font."""
    print(f"[3/3] Validating font...")

    from fontTools.ttLib import TTFont
    try:
        font = TTFont(font_path)
        glyph_count = len(font.getGlyphOrder())
        print(f"  ✓ Font loaded successfully")
        print(f"  ✓ Glyph count: {glyph_count}")
        print(f"  ✓ Format: {font.sfntVersion}")
        font.close()
        return True
    except Exception as e:
        print(f"  ✗ Validation failed: {e}")
        return False

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('images', nargs='+', help='Input character images')
    parser.add_argument('-o', '--output', default='output/test_font.otf', help='Output font path')
    parser.add_argument('-n', '--name', default='TestFont', help='Font family name')
    args = parser.parse_args()

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Create SVG for each image
    svg_paths = []
    for img_path in args.images:
        svg_path = output_path.parent / f"svg_{Path(img_path).stem}.svg"
        vectorize_with_potrace(img_path, svg_path)
        svg_paths.append(svg_path)

    # Build font
    build_font_with_fontforge(svg_paths, output_path, args.name)

    # Validate
    if validate_font(output_path):
        print("\n✅ PoC SUCCESS! Font generated at:", output_path)
        return 0
    else:
        print("\n❌ PoC FAILED")
        return 1

if __name__ == '__main__':
    sys.exit(main())
