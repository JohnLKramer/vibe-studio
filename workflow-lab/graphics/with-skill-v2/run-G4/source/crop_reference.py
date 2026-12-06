"""Straighten the Joker card out of reference/original.png into reference/cropped.png (600x916).
Corner box (virtual corners of the rounded card, original pixel coords) read from corner crops."""
import numpy as np
from PIL import Image
CORNERS = [(692, 626), (1255, 646), (1288, 1535), (682, 1525)]  # TL, TR, BR, BL
W, H = 600, 916
src = Image.open("reference/original.png").convert("RGB")
dst = [(0, 0), (W, 0), (W, H), (0, H)]
A = []
for (x, y), (u, v) in zip(dst, CORNERS):
    A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); A.append([0, 0, 0, x, y, 1, -v * x, -v * y])
b = [c for p in CORNERS for c in p]
coef = np.linalg.solve(np.array(A, float), np.array(b, float))
src.transform((W, H), Image.PERSPECTIVE, tuple(coef), Image.BICUBIC).save("reference/cropped.png")
print("ok")
