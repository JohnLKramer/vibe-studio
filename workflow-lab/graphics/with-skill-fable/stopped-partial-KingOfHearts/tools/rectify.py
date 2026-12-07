"""Straighten the photographed card into reference/cropped.png (900 x 1400).

Usage: bash tools/py.sh tools/rectify.py
The four corner points are the card's sharp corners in reference/reference.png,
read from enlarged crops (the rounded corners are extended to where the straight
edges meet). The photo is in slight perspective, so this is a four-point warp.
"""
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent.parent
CORNERS = [(126, 61), (1051, 71), (1069, 1536), (96, 1533)]  # TL, TR, BR, BL in the photo
OUT_W, OUT_H = 900, 1400


def coeffs(dst, src):
    """Coefficients mapping output (dst) points to input (src) points, as PIL wants."""
    rows, rhs = [], []
    for (x, y), (u, v) in zip(dst, src):
        rows.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); rhs.append(u)
        rows.append([0, 0, 0, x, y, 1, -v * x, -v * y]); rhs.append(v)
    return np.linalg.solve(np.array(rows, float), np.array(rhs, float))


if __name__ == "__main__":
    im = Image.open(HERE / "reference/reference.png").convert("RGB")
    dst = [(0, 0), (OUT_W, 0), (OUT_W, OUT_H), (0, OUT_H)]
    out = im.transform((OUT_W, OUT_H), Image.PERSPECTIVE, coeffs(dst, CORNERS), Image.BICUBIC)
    out.save(HERE / "reference/cropped.png")
    print(HERE / "reference/cropped.png", out.size)
