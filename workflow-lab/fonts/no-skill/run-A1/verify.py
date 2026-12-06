"""Check the built fonts. Exits non-zero on the first failed group of checks."""

import os
import sys

import ots
import pathops
import uharfbuzz as hb
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "fonts", "Labelgeo-Bold")
FILES = [BASE + ext for ext in (".otf", ".ttf", ".woff", ".woff2")]

CAP, OV = 700, 12
UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
DIGITS = "0123456789"
PUNCT = " .,:;-/+#!'()%"
FLAT_TOP_BOTTOM = "BDEFHIKLMNPRTXZ"  # glyphs that must sit exactly on 0 and CAP
ROUND = "CGOS0368"
DESCENDERS = {"Q", "comma", "semicolon", "slash", "parenleft", "parenright"}

failures = []


def check(cond, msg):
    if not cond:
        failures.append(msg)
    return cond


def section(title):
    print(f"\n== {title}")


def glyph_area_and_overlap(gs, name):
    rec = DecomposingRecordingPen(gs)
    gs[name].draw(rec)
    path = pathops.Path()
    rec.replay(path.getPen())
    ap = AreaPen()
    rec.replay(ap)
    simplified = pathops.simplify(path, clockwise=path.clockwise)
    sp = AreaPen()
    simplified.draw(sp)
    return ap.value, abs(abs(ap.value) - abs(sp.value))


def main():
    section("OpenType Sanitizer (the validator Chrome and Firefox run on web fonts)")
    for f in FILES:
        r = ots.sanitize(f, "/dev/null", capture_output=True)
        ok = r.returncode == 0
        print(f"  {os.path.basename(f):24s} {'ok' if ok else 'FAILED'}")
        check(ok, f"OTS rejected {f}: {r.stderr.decode()}")

    for path in (BASE + ".otf", BASE + ".ttf"):
        font = TTFont(path)
        kind = "CFF" if "CFF " in font else "glyf"
        section(f"{os.path.basename(path)} ({kind})")
        cmap = font.getBestCmap()
        gs = font.getGlyphSet()
        hmtx = font["hmtx"]

        wanted = UPPER + UPPER.lower() + DIGITS + PUNCT
        missing = [c for c in wanted if ord(c) not in cmap]
        print(f"  coverage: {len(wanted) - len(missing)}/{len(wanted)} required characters mapped")
        check(not missing, f"{path}: unmapped characters {missing!r}")
        check(all(cmap[ord(c.lower())] == cmap[ord(c)] for c in UPPER), "lowercase must map to capitals")

        adv = {hmtx[cmap[ord(d)]][0] for d in DIGITS} | {hmtx["zero.slash"][0]}
        print(f"  digit advances: {sorted(adv)} (tabular if one value)")
        check(len(adv) == 1, f"{path}: digits are not tabular: {adv}")

        bad_bounds, bad_dir, overlaps = [], [], []
        os2 = font["OS/2"]
        for name in font.getGlyphOrder():
            bp = BoundsPen(gs)
            gs[name].draw(bp)
            if bp.bounds is None:
                continue
            x0, y0, x1, y1 = bp.bounds
            if y1 > os2.usWinAscent or -y0 > os2.usWinDescent:
                bad_bounds.append(f"{name} outside win metrics {bp.bounds}")
            if y0 < -OV and name not in DESCENDERS:
                bad_bounds.append(f"{name} drops below baseline {y0}")
            if y1 > CAP + OV and name not in DESCENDERS:
                bad_bounds.append(f"{name} rises above cap height {y1}")
            area, overlap = glyph_area_and_overlap(gs, name)
            # CFF outer contours run counter-clockwise (+), TrueType clockwise (-)
            if (kind == "CFF") != (area > 0):
                bad_dir.append(name)
            if overlap > 2:
                overlaps.append(f"{name} ({overlap:.0f} units²)")
        for c in FLAT_TOP_BOTTOM:
            bp = BoundsPen(gs)
            gs[cmap[ord(c)]].draw(bp)
            if (round(bp.bounds[1]), round(bp.bounds[3])) != (0, CAP):
                bad_bounds.append(f"{c} not on baseline/cap height {bp.bounds}")
        for c in ROUND:
            bp = BoundsPen(gs)
            gs[cmap[ord(c)]].draw(bp)
            if (round(bp.bounds[1]), round(bp.bounds[3])) != (-OV, CAP + OV):
                bad_bounds.append(f"{c} overshoot wrong {bp.bounds}")
        print(f"  vertical metrics / overshoot problems: {len(bad_bounds)}")
        print(f"  contours with wrong direction: {len(bad_dir)}")
        print(f"  glyphs with overlapping contours: {len(overlaps)}")
        check(not bad_bounds, f"{path}: {bad_bounds}")
        check(not bad_dir, f"{path}: wrong contour direction {bad_dir}")
        check(not overlaps, f"{path}: overlapping contours {overlaps}")

        print(f"  fsType={os2.fsType} (0 = installable embedding, OK for PDF/print and web)")
        check(os2.fsType == 0, "fsType must allow embedding")
        check(os2.usWeightClass == 700 and os2.fsSelection & 0x20, "must be flagged Bold")

        section(f"HarfBuzz shaping with {os.path.basename(path)}")
        blob = hb.Blob.from_file_path(path)
        hbfont = hb.Font(hb.Face(blob))

        def shape(text, features=None):
            buf = hb.Buffer()
            buf.add_str(text)
            buf.guess_segment_properties()
            hb.shape(hbfont, buf, features or {})
            names = [hbfont.glyph_to_string(i.codepoint) for i in buf.glyph_infos]
            return names, sum(p.x_advance for p in buf.glyph_positions)

        n, w_kern = shape("AV")
        _, w_plain = shape("AV", {"kern": False})
        print(f"  'AV' width with kern {w_kern}, without {w_plain}")
        check(w_kern < w_plain, "kern feature not applied to AV")
        n, _ = shape("0", {"zero": True})
        print(f"  '0' with zero feature -> {n}")
        check(n == ["zero.slash"], "zero feature did not substitute slashed zero")
        n, _ = shape("lot 42b")
        print(f"  'lot 42b' -> {n}")
        check(n == ["L", "O", "T", "space", "four", "two", "B"], "lowercase should shape to capitals")

    section("CFF (print) and TrueType (web) outlines are the same shapes")
    # Exact geometric comparison: area of the symmetric difference between the
    # cubic CFF outline and the quadratic TrueType outline of every glyph.
    # (A raster diff is not used: FreeType hints CFF and TrueType differently,
    # shifting edges by a pixel, which says nothing about the outlines.)
    sets = [TTFont(p).getGlyphSet() for p in (BASE + ".otf", BASE + ".ttf")]
    worst = (0.0, "")
    for name in TTFont(BASE + ".otf").getGlyphOrder():
        paths = []
        for gs in sets:
            pp = pathops.Path()
            rec = DecomposingRecordingPen(gs)
            gs[name].draw(rec)
            rec.replay(pp.getPen())
            paths.append(pathops.simplify(pp))
        a = abs(paths[0].area)
        if a == 0:
            continue
        x = abs(pathops.op(paths[0], paths[1], pathops.PathOp.XOR).area)
        worst = max(worst, (x / a, name))
    print(f"  largest outline difference: {worst[1]} ({100 * worst[0]:.3f}% of its area)")
    check(worst[0] < 0.005, f"CFF and TrueType outlines differ: {worst}")

    print()
    if failures:
        print("FAILED:")
        for f in failures:
            print("  -", f)
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
