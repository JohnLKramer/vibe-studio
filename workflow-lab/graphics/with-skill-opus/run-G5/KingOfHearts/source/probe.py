"""Probe the reference: print luminance profiles along rows and columns to find the card edges."""
import sys
import numpy as np
from PIL import Image
im = np.asarray(Image.open(sys.argv[1]).convert("RGB"), dtype=int)
L = im.mean(axis=2)
mode = sys.argv[2]
if mode == "row":
    y = int(sys.argv[3]); xs = range(0, im.shape[1], int(sys.argv[4]) if len(sys.argv) > 4 else 4)
    print(" ".join(f"{x}:{int(L[y,x])}" for x in xs))
elif mode == "col":
    x = int(sys.argv[3]); ys = range(0, im.shape[0], int(sys.argv[4]) if len(sys.argv) > 4 else 4)
    print(" ".join(f"{y}:{int(L[y,x])}" for y in ys))
elif mode == "px":
    for p in sys.argv[3:]:
        x, y = map(int, p.split(","))
        r, g, b = im[max(0,y-2):y+3, max(0,x-2):x+3].reshape(-1, 3).mean(axis=0)
        print(f"{x},{y} #{int(r):02x}{int(g):02x}{int(b):02x}")
