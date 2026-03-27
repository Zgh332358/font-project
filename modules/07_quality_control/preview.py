# modules/07_quality_control/preview.py
from pathlib import Path
from typing import List
from PIL import Image, ImageDraw, ImageFont
import numpy as np


class PreviewGenerator:
    """Generate font previews."""

    def __init__(self, preview_size: tuple = (1200, 400)):
        self.preview_size = preview_size

    def generate_sample_preview(self, font_path: Path, output_path: Path,
                                sample_text: str = None):
        """
        Generate a preview image showing the font in use.

        Args:
            font_path: Path to the font file
            output_path: Where to save the preview image
            sample_text: Text to render (if None, uses default sample)
        """
        try:
            from PIL import ImageFont

            font = ImageFont.truetype(str(font_path), size=48)

            img = Image.new('RGB', self.preview_size, color='white')
            draw = ImageDraw.Draw(img)

            # Default sample text if not provided
            if sample_text is None:
                sample_text = "ABCDEFGHIJKLMNOPQRSTUVWXYZ\nabcdefghijklmnopqrstuvwxyz\n0123456789\n中文字符测试"

            # Draw text
            draw.text((50, 50), sample_text, font=font, fill='black')

            # Save
            output_path.parent.mkdir(parents=True, exist_ok=True)
            img.save(str(output_path))

            return True

        except Exception as e:
            print(f"Error generating preview: {e}")
            return False

    def generate_gallery(self, font_path: Path, output_dir: Path,
                         char_set: List[str] = None):
        """
        Generate individual character gallery.

        Args:
            font_path: Path to font file
            output_dir: Directory to save character images
            char_set: List of characters to render (if None, renders first 100 glyphs)
        """
        try:
            from PIL import ImageFont

            font = ImageFont.truetype(str(font_path), size=100)
            output_dir.mkdir(parents=True, exist_ok=True)

            if char_set is None:
                # Get glyph order from font
                from fontTools.ttLib import TTFont
                ttf = TTFont(str(font_path))
                cmap = ttf.getBestCmap()
                char_set = [chr(code) for code in cmap.keys()][:100]
                ttf.close()

            for char in char_set:
                try:
                    # Create image for this character
                    bbox = font.getbbox(char)
                    w = bbox[2] - bbox[0] + 20
                    h = bbox[3] - bbox[1] + 20

                    img = Image.new('RGB', (w, h), color='white')
                    draw = ImageDraw.Draw(img)
                    draw.text((10, 10), char, font=font, fill='black')

                    # Save
                    safe_char = f"U{ord(char):04X}" if char.isprintable() else "char"
                    output_path = output_dir / f"{safe_char}.png"
                    img.save(str(output_path))

                except Exception as e:
                    print(f"Error rendering character '{char}': {e}")

            return True

        except Exception as e:
            print(f"Error generating gallery: {e}")
            return False
