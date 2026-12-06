"""Check the built fonts. Exits non-zero on any failure.

Usage: .venv/bin/python verify.py
"""

import os
import sys

import ots
import pathops
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib import TTFont

DIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dist")
FILES = ["FerriteMono-Regular.otf", "FerriteMono-Regular.ttf", "FerriteMono-Regular.woff2"]
REQUIRED = [chr(c) for c in range(0x41, 0x5B)] + [chr(c) for c in range(0x61, 0x7B)] + \
           [chr(c) for c in range(0x30, 0x3A)] + [" "]
ASC_CHARS = set("bdfhklt")
DESC_CHARS = set("gjpqy")

failures = []


def check(cond, msg):
    if not cond:
        failures.append(msg)


for fn in FILES:
    path = os.path.join(DIST, fn)
    # 1. OpenType Sanitizer: the same validator Chrome and Firefox run on web fonts.
    r = ots.sanitize(path, os.devnull, capture_output=True)
    check(r.returncode == 0, f"{fn}: OTS rejected the font: {r.stderr.decode()}")

    f = TTFont(path)
    cmap = f.getBestCmap()
    gs = f.getGlyphSet()
    hmtx = f["hmtx"]
    for ch in REQUIRED:
        check(ord(ch) in cmap, f"{fn}: {ch!r} not in cmap")
    advances = {hmtx[g][0] for g in f.getGlyphOrder()}
    check(advances == {600}, f"{fn}: advances not all 600: {advances}")
    check(f["post"].isFixedPitch == 1, f"{fn}: post.isFixedPitch not set")
    check(f["OS/2"].panose.bProportion == 9, f"{fn}: panose not monospaced")
    check(f["OS/2"].fsType == 0, f"{fn}: embedding restricted (fsType != 0)")

    for ch in REQUIRED:
        if ch == " ":
            continue
        g = cmap[ord(ch)]
        bp = BoundsPen(gs)
        gs[g].draw(bp)
        xmin, ymin, xmax, ymax = bp.bounds
        top = 740 if ch in ASC_CHARS else (700 if (ch.isupper() or ch.isdigit()) else 520)
        if ch in "ij":
            top = 715
        if ch == "t":
            top = 660
        bot = -210 if ch in DESC_CHARS else (-140 if ch == "Q" else 0)
        check(xmin >= 50 and xmax <= 550, f"{fn}: {ch} x-bounds {xmin:.0f}..{xmax:.0f} outside 50..550")
        check(abs(ymax - top) <= 1, f"{fn}: {ch} top {ymax:.0f} != {top}")
        check(abs(ymin - bot) <= 1, f"{fn}: {ch} bottom {ymin:.0f} != {bot}")
        # Outer contours must have consistent direction: total signed area matches
        # the format's convention (CFF counter-clockwise -> positive; glyf clockwise -> negative).
        ap = AreaPen(gs)
        gs[g].draw(ap)
        is_cff = "CFF " in f
        check((ap.value > 0) == is_cff, f"{fn}: {ch} contour direction wrong (area {ap.value:.0f})")
        # No self-overlaps: re-simplifying must not change the area.
        pp = pathops.Path()
        gs[g].draw(pp.getPen())
        simp = pathops.simplify(pp)
        check(abs(abs(simp.area) - abs(pp.area)) < 1.0, f"{fn}: {ch} has overlapping contours")

# 2. Outlines agree between OTF (cubic) and TTF (quadratic) within 0.2% area.
otf = TTFont(os.path.join(DIST, FILES[0])).getGlyphSet()
ttf = TTFont(os.path.join(DIST, FILES[1])).getGlyphSet()
for g in otf.keys():
    a1, a2 = AreaPen(otf), AreaPen(ttf)
    otf[g].draw(a1)
    ttf[g].draw(a2)
    if abs(a1.value) > 0:
        check(abs(abs(a1.value) - abs(a2.value)) / abs(a1.value) < 0.002, f"OTF/TTF mismatch on {g}")

# 3. Hand-confusable glyphs must actually differ.
otf_cmap = TTFont(os.path.join(DIST, FILES[0])).getBestCmap()
for pair in ["Il1", "O0o", "S5", "Z2", "B8", "G6", "gq9"]:
    shapes = set()
    for ch in pair:
        p = RecordingPen()
        otf[otf_cmap[ord(ch)]].draw(p)
        shapes.add(repr(p.value))
    check(len(shapes) == len(pair), f"confusable glyphs identical within {pair}")

if failures:
    print("FAIL")
    for m in failures:
        print("  -", m)
    sys.exit(1)
print(f"PASS: {len(FILES)} files, {len(REQUIRED)} characters each; OTS clean, fixed pitch 600, "
      "metrics zones, contour direction, no overlaps, OTF/TTF outlines agree")
