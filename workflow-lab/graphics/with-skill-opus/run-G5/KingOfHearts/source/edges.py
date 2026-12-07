"""Fit the front card's left and right edges against the black background (rows below the back deck)."""
import sys
import numpy as np
from PIL import Image
L = np.asarray(Image.open(sys.argv[1]).convert("L"), dtype=float)
ys = np.arange(850, 1450, 10)
lx, rx = [], []
for y in ys:
    row = L[y]
    left = np.argmax(row > 80)               # first bright pixel from the left
    right = len(row) - 1 - np.argmax(row[::-1] > 80)
    lx.append(left); rx.append(right)
pl = np.polyfit(ys, lx, 1); pr = np.polyfit(ys, rx, 1)
print("left x = %.4f*y + %.2f" % tuple(pl), "resid", np.abs(np.polyval(pl, ys) - lx).max())
print("right x = %.4f*y + %.2f" % tuple(pr), "resid", np.abs(np.polyval(pr, ys) - rx).max())
for y in (62, 300, 800, 1535):
    print(y, round(np.polyval(pl, y), 1), round(np.polyval(pr, y), 1))
