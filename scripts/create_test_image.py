from PIL import Image, ImageDraw, ImageFont
import os

# Create a simple "中" character image
img = Image.new('L', (200, 200), color=255)
draw = ImageDraw.Draw(img)

# Try to use a system font (fallback to default if not available)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 150)
except:
    font = ImageFont.load_default()

draw.text((50, 30), "中", font=font, fill=0)
img.save("data/test_images/char_zhong.png")

# Create "文"
img2 = Image.new('L', (200, 200), color=255)
draw2 = ImageDraw.Draw(img2)
try:
    draw2.text((50, 30), "文", font=font, fill=0)
except:
    draw2.text((50, 30), "文", fill=0)
img2.save("data/test_images/char_wen.png")

print("Created test images in data/test_images/")
