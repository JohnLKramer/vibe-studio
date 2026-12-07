"""Straighten the front card out of reference.png into reference/cropped.png (654 x 1000).

Corners come from line fits (source/edges.py for left/right against the black
background, column probes for the top edge, flat bottom at y=1535):
  TL (113.8, 59.0)  TR (1061.8, 70.8)  BR (1069.1, 1535)  BL (94.9, 1535)
"""
import sys
import numpy as np
from PIL import Image

W, H = 654, 1000
SRC = [(113.8, 59.0), (1061.8, 70.8), (1069.1, 1535.0), (94.9, 1535.0)]
DST = [(0, 0), (W, 0), (W, H), (0, H)]


def coeffs(dst, src):
    # Solve for the 8 perspective coefficients that map output (dst) to input (src).
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    return np.linalg.solve(np.array(A, float), np.array(b, float)).tolist()


im = Image.open(sys.argv[1]).convert("RGB")
out = im.transform((W, H), Image.PERSPECTIVE, coeffs(DST, SRC), Image.BICUBIC)
out.save(sys.argv[2])
print(sys.argv[2], out.size)
