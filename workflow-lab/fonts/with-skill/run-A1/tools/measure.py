"""Measure stems, round-letter proportions and figure advances from the compiled TTF.

Usage: uv run --no-project --isolated --with fonttools python -I tools/measure.py <font.ttf>
Stem width: the run of ink along a horizontal line at y = 200 (and y = 600 for T),
read from a flattened outline with an even-odd scanline, so it measures the file,
not the generator's parameters.
"""
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
sys.path.insert(0, __import__("os").path.dirname(__file__))
from self_intersect import flatten  # noqa: E402  (reuses the curve flattener)

font = TTFont(sys.argv[1])
gs = font.getGlyphSet()
cmap = font.getBestCmap()


def runs(name, y):
    xs = []
    for c in flatten(gs, name):
        for i in range(len(c)):
            (x0, y0), (x1, y1) = c[i], c[(i + 1) % len(c)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
    xs.sort()
    return [round(xs[i + 1] - xs[i]) for i in range(0, len(xs) - 1, 2)]


for ch, y in [("H", 200), ("I", 200), ("E", 200), ("L", 400), ("T", 300), ("N", 100), ("M", 100), ("H", 600)]:
    print(f"stem runs {ch} at y={y}: {runs(cmap[ord(ch)], y)}")
for ch in "O0":
    b = BoundsPen(gs)
    gs[cmap[ord(ch)]].draw(b)
    x0, y0, x1, y1 = b.bounds
    print(f"bounds {ch}: width {x1 - x0:.0f}, height {y1 - y0:.0f}, ratio {(x1 - x0) / (y1 - y0):.3f}")
adv = {ch: font['hmtx'][cmap[ord(ch)]][0] for ch in "0123456789"}
print("figure advances:", adv)
