"""Diagnostic: ink masks as compare.py defines them (luminance under the mean).
Writes an image: black = both ink, red = reference only, blue = render only."""
import sys
import numpy as np
from PIL import Image
ref = Image.open(sys.argv[1]).convert("RGB"); ren = Image.open(sys.argv[2]).convert("RGB")
ref = ref.resize(ren.size, Image.LANCZOS)
def ink(im):
    l = np.asarray(im.convert("L"), dtype=float); return l < l.mean()
a, b = ink(ref), ink(ren)
out = np.full(a.shape + (3,), 255, np.uint8)
out[a & b] = (0, 0, 0); out[a & ~b] = (230, 40, 40); out[~a & b] = (40, 80, 230)
Image.fromarray(out).save(sys.argv[3])
print("ref mean", np.asarray(ref.convert("L"), float).mean(), "ren mean", np.asarray(ren.convert("L"), float).mean())
