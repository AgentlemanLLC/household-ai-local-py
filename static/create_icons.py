from PIL import Image, ImageDraw, ImageFont

# Create 192x192 icon
img192 = Image.new('RGB', (192, 192), color='#667eea')
d = ImageDraw.Draw(img192)
d.text((96, 96), "🏠", fill='white', anchor="mm", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 100))
img192.save('icon-192.png')

# Create 512x512 icon
img512 = Image.new('RGB', (512, 512), color='#667eea')
d = ImageDraw.Draw(img512)
d.text((256, 256), "🏠", fill='white', anchor="mm", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 300))
img512.save('icon-512.png')

print("Icons created!")
