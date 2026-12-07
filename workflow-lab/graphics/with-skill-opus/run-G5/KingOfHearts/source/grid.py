"""Write an enlarged crop with a labelled coordinate grid: grid.py <img> <out> x y w h scale step"""
import sys
from PIL import Image, ImageDraw
im = Image.open(sys.argv[1]).convert("RGB")
x, y, w, h, s, step = map(int, sys.argv[3:9])
c = im.crop((x, y, x + w, y + h)).resize((w * s, h * s), Image.LANCZOS)
d = ImageDraw.Draw(c)
for gx in range((x // step + 1) * step, x + w, step):
    d.line([((gx - x) * s, 0), ((gx - x) * s, h * s)], fill=(0, 200, 255), width=1)
    d.text(((gx - x) * s + 2, 2), str(gx), fill=(0, 0, 255))
for gy in range((y // step + 1) * step, y + h, step):
    d.line([(0, (gy - y) * s), (w * s, (gy - y) * s)], fill=(0, 200, 255), width=1)
    d.text((2, (gy - y) * s + 2), str(gy), fill=(0, 0, 255))
c.save(sys.argv[2])
