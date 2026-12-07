"""Usage: crop.py <in.png> <out.png> X Y W H [scale] -- save a crop, optionally enlarged, with a 50px grid."""
import sys
from PIL import Image, ImageDraw
src, out, x, y, w, h = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7])
s = float(sys.argv[7]) if len(sys.argv) > 7 else 1
grid = int(sys.argv[8]) if len(sys.argv) > 8 else 0
im = Image.open(src).convert("RGB").crop((x, y, x + w, y + h))
im = im.resize((int(w * s), int(h * s)), Image.LANCZOS)
if grid:
    d = ImageDraw.Draw(im)
    for gx in range((x // grid + 1) * grid, x + w, grid):
        d.line([((gx - x) * s, 0), ((gx - x) * s, h * s)], fill=(0, 255, 255), width=1)
        d.text(((gx - x) * s + 2, 2), str(gx), fill=(255, 0, 255))
    for gy in range((y // grid + 1) * grid, y + h, grid):
        d.line([(0, (gy - y) * s), (w * s, (gy - y) * s)], fill=(0, 255, 255), width=1)
        d.text((2, (gy - y) * s + 2), str(gy), fill=(255, 0, 255))
im.save(out)
