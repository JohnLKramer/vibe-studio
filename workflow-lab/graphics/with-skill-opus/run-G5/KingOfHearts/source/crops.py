"""Save enlarged crops of the reference for reading: crops.py <img> <out> x y w h scale"""
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert("RGB")
x, y, w, h, s = map(int, sys.argv[3:8])
c = im.crop((x, y, x + w, y + h))
c.resize((w * s, h * s), Image.NEAREST).save(sys.argv[2])
