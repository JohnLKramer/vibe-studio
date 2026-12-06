"""Check the built fonts. Exits non-zero if any check fails.

1. OTS (the sanitiser Chrome and Firefox run on web fonts) accepts all files.
2. WOFF and WOFF2 carry exactly the TTF's outlines; OTF and TTF render alike.
3. Every outline is overlap-free and sits inside the clipping metrics.
4. Stroke width, measured from pixels: each glyph is rendered by HarfBuzz
   (hb-view, independent of the build code) at 1000 px per em, so 1 px = 1
   font unit. A Euclidean distance transform gives, for every ink pixel, the
   distance to the nearest edge. Along the middle of a stroke that distance
   is half the stroke width, so ridge values should sit at STROKE / 2 = 40.
   Filled shapes are checked the same way on their outline-only twin.
"""

import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import ots
import pathops
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).parent
FONTS = HERE / "fonts"
OTF = FONTS / "PenlineSymbols-Regular.otf"
TTF = FONTS / "PenlineSymbols-Regular.ttf"
STROKE = 80
FILLED = {  # solid shapes; their pen width shows only at the rounded corners
    0x2022, 0x2219, 0x25CF, 0x25A0, 0x25AA, 0x25C6, 0x25B6, 0x25C0, 0x25B2,
    0x25BC, 0x25B8, 0x25C2, 0x2023, 0x00B7, 0x22C5,
}
MIXED = {0x25C9, 0x29BF}  # ring plus a solid centre

failures = []


def check(ok, msg):
    print(("PASS " if ok else "FAIL ") + msg)
    if not ok:
        failures.append(msg)


# 1. OTS ---------------------------------------------------------------------
for f in sorted(FONTS.iterdir()):
    with tempfile.NamedTemporaryFile(suffix=".out") as out:
        r = ots.sanitize(str(f), out.name, capture_output=True)
    check(r.returncode == 0, f"OTS accepts {f.name} {r.stderr.decode().strip()}")

# 2. Same content in every format -------------------------------------------
def outlines(path):
    font = TTFont(path)
    gs = font.getGlyphSet()
    out = {}
    for cp, name in font.getBestCmap().items():
        pen = DecomposingRecordingPen(gs)
        gs[name].draw(pen)
        out[cp] = (gs[name].width, pen.value)
    return out


ref = outlines(TTF)
for flavor in ("woff2", "woff"):
    other = outlines(FONTS / f"PenlineSymbols-Regular.{flavor}")
    check(other == ref, f"{flavor} matches TTF ({len(other)} characters)")
check(set(outlines(OTF)) == set(ref), "OTF and TTF map the same characters")

# 3. Overlaps and clipping ----------------------------------------------------
overlapping, clipped = [], []
for path in (OTF, TTF):
  font = TTFont(path)
  gs = font.getGlyphSet()
  cmap = font.getBestCmap()
  os2 = font["OS/2"]
  for cp, name in cmap.items():
      rec = DecomposingRecordingPen(gs)
      gs[name].draw(rec)
      p = pathops.Path()
      rec.replay(p.getPen())
      if not p:
          continue
      if abs(pathops.simplify(p).area - p.area) > 1:
          overlapping.append(f"{path.suffix} U+{cp:04X}")
      bp = BoundsPen(gs)
      gs[name].draw(bp)
      _, ymin, _, ymax = bp.bounds
      if ymax > os2.usWinAscent or -ymin > os2.usWinDescent:
          clipped.append(f"{path.suffix} U+{cp:04X}")
check(not overlapping, f"no overlapping contours {overlapping}")
check(not clipped, f"all ink inside usWin metrics {clipped}")

# 4. Stroke width from rendered pixels --------------------------------------
def render(ch, font=OTF):
    with tempfile.NamedTemporaryFile(suffix=".png") as f:
        subprocess.run(
            ["hb-view", "--font-size=1000", "--margin=60", "--background=ffffff",
             "--foreground=000000", "-o", f.name, str(font), ch],
            check=True,
        )
        a = np.asarray(Image.open(f.name).convert("L"), dtype=float)
    return a < 128


def stroke_width(mask):
    """Median ridge width and share of ridge within +-3 units of STROKE."""
    edt = ndimage.distance_transform_edt(mask)
    ridge = (edt == ndimage.maximum_filter(edt, size=3)) & (edt > 10)
    w = 2 * edt[ridge]
    return float(np.median(w)), float(np.mean(np.abs(w - STROKE) <= 3))


# Outline-only twins let the solid shapes be measured too: the pen around a
# solid shape is the same pen that draws its hollow twin.
TWIN = {0x2022: 0x25E6, 0x25CF: 0x25CB, 0x25A0: 0x25A1, 0x25AA: 0x25AB,
        0x25C6: 0x25C7, 0x25B6: 0x25B7, 0x25C0: 0x25C1, 0x25B2: 0x25B3,
        0x25BC: 0x25BD, 0x25B8: 0x25B9, 0x25C2: 0x25C3}

print("\nstroke width per glyph (font units, target %d):" % STROKE)
rows = []
for cp in sorted(cmap):
    if cp in (0x20, 0xA0) or cp in FILLED:
        continue
    line = f"  U+{cp:04X} {chr(cp)}"
    for font in (OTF, TTF):
        med, share = stroke_width(render(chr(cp), font))
        rows.append((cp, med, share))
        flag = "" if abs(med - STROKE) <= 2 and share >= 0.80 else " <-- off"
        line += f"   {font.suffix[1:]}: median {med:5.1f}, {share:5.1%} within +-3{flag}"
    print(line)

meds = [m for _, m, _ in rows]
check(all(abs(m - STROKE) <= 2 for m in meds),
      f"every stroked glyph measures {STROKE}+-2 in OTF and TTF (range {min(meds):.1f}..{max(meds):.1f}, n={len(meds)})")
check(all(s >= 0.80 for _, _, s in rows if _ not in MIXED),
      "at least 80% of every glyph's centreline is within 3 units of the pen width")

# Dot glyphs are single pen touches: their diameter must equal the pen width.
for cp in (0x00B7, 0x22C5):
    m = render(chr(cp))
    ys, xs = np.nonzero(m)
    d = xs.max() - xs.min() + 1
    check(abs(d - STROKE) <= 2, f"U+{cp:04X} dot diameter {d} = pen width {STROKE}")

# Solid shapes are their hollow twin with the hole filled: same outer edge.
for solid, hollow in TWIN.items():
    a, b = render(chr(solid)), render(chr(hollow))
    filled_b = ndimage.binary_fill_holes(b)
    h, w = min(a.shape[0], b.shape[0]), min(a.shape[1], b.shape[1])
    diff = np.mean(a[:h, :w] != filled_b[:h, :w])
    check(diff < 0.002, f"U+{solid:04X} {chr(solid)} = U+{hollow:04X} {chr(hollow)} filled in ({diff:.3%} pixels differ)")

# OTF (cubic) and TTF (quadratic) must draw the same shapes.
worst = 0
for cp in sorted(cmap):
    if cp in (0x20, 0xA0):
        continue
    a, b = render(chr(cp), OTF), render(chr(cp), TTF)
    h, w = min(a.shape[0], b.shape[0]), min(a.shape[1], b.shape[1])
    worst = max(worst, float(np.mean(a[:h, :w] != b[:h, :w])))
check(worst < 0.002, f"OTF and TTF render the same pixels (worst glyph differs by {worst:.3%})")

print()
if failures:
    print(f"{len(failures)} check(s) failed")
    sys.exit(1)
print("all checks passed")
