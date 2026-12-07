"""Probe the reference: print row/column profiles to find the card's edges."""
import sys
from PIL import Image
import numpy as np
im = Image.open(sys.argv[1]).convert("RGB")
a = np.asarray(im).astype(int)
print(im.size)
lum = a.sum(axis=2) / 3
# for selected rows, print first/last x where lum > 150
for y in list(range(40, 120, 10)) + list(range(150, 1600, 100)) + list(range(1460, 1560, 10)):
    xs = np.where(lum[y] > 150)[0]
    print("row", y, xs[:1], xs[-1:])
for x in range(150, 1100, 100):
    ys = np.where(lum[:, x] > 150)[0]
    print("col", x, ys[:1], ys[-1:], "black gaps", [int(v) for v in np.where(np.diff(ys) > 5)[0][:5]])
