"""Checks the built fonts. Exits non-zero on any failure."""
import glob
import os
import sys

import ots
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQUIRED = [chr(c) for c in range(0x20, 0x7F)] + list(
    "ÀÁÂÃÄÅÇÈÉÊËÌÍÎÏÑÒÓÔÕÖÙÚÛÜÝàáâãäåçèéêëìíîïñòóôõöùúûüýÿ“”‘’–—…•")
failures = []


def fail(msg):
    failures.append(msg)
    print("FAIL", msg)


files = sorted(glob.glob(os.path.join(ROOT, "fonts", "*")))
if len(files) != 6:
    fail(f"expected 6 font files, found {len(files)}")
for path in files:
    name = os.path.basename(path)
    r = ots.sanitize(path, os.devnull, capture_output=True)
    if r.returncode != 0:
        fail(f"{name}: OTS rejected: {r.stderr.decode()[:300]}")
    f = TTFont(path)
    cmap = f.getBestCmap()
    missing = [c for c in REQUIRED if ord(c) not in cmap]
    if missing:
        fail(f"{name}: missing {''.join(missing)!r}")
    gs = f.getGlyphSet()
    is_cff = "CFF " in f
    for gname in f.getGlyphOrder():
        if gname in ("space", "nbspace"):
            continue
        ap = AreaPen(gs)
        gs[gname].draw(ap)
        rec = DecomposingRecordingPen(gs)
        gs[gname].draw(rec)
        if not rec.value:
            fail(f"{name}: {gname} has no outline")
            continue
        # outer contours: counter-clockwise in CFF (positive area),
        # clockwise in TrueType (negative area)
        if (ap.value <= 0) if is_cff else (ap.value >= 0):
            fail(f"{name}: {gname} has wrong overall winding (area {ap.value:.0f})")
    italic = "Italic" in name
    post_angle = f["post"].italicAngle
    if italic != (post_angle != 0) or italic != bool(f["OS/2"].fsSelection & 1):
        fail(f"{name}: italic flags inconsistent")
    if "GPOS" not in f:
        fail(f"{name}: no kerning (GPOS)")
    print(f"ok   {name}: {len(f.getGlyphOrder())} glyphs, {len(cmap)} codepoints, "
          f"family={f['name'].getDebugName(1)!r} style={f['name'].getDebugName(2)!r}")

sys.exit(1 if failures else 0)
