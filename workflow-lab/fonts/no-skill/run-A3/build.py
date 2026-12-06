"""Build "Ferrite Mono", a monospaced terminal face covering ASCII letters and digits.

Every glyph is drawn as a centreline skeleton (polylines with filleted corners),
stroked at a fixed weight with skia-pathops, clipped to its metric zone, and
unioned into clean, non-overlapping outlines. Outputs OTF (CFF), TTF and WOFF2.

Usage: .venv/bin/python build.py
"""

import math
import os

import pathops
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.O_S_2f_2 import Panose

FAMILY = "Ferrite Mono"
PS_NAME = "FerriteMono-Regular"
VERSION = "1.000"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dist")

# Metrics (units per em = 1000)
UPM = 1000
ADV = 600
CAP = 700
XH = 520
ASC = 740
DSC = -210

# Stroke and skeleton grid
S = 86
H = S / 2
L, R, M = 100, 500, 300          # left / right / middle stem centres
B = H                            # baseline stroke centre
C = CAP - H                      # cap-height stroke centre
X = XH - H                       # x-height stroke centre
A = ASC - H                      # ascender stroke centre
D = DSC + H                      # descender stroke centre
RC = 150                         # corner radius, caps and digits
RL = 130                         # corner radius, lowercase

XMIN, XMAX = L - H, R + H        # horizontal clip for every stroke


# ---------------------------------------------------------------- geometry

def _norm(dx, dy):
    n = math.hypot(dx, dy)
    return dx / n, dy / n, n


def skeleton(pts, radii, closed):
    """Return an (unstroked) pathops Path through pts with filleted corners."""
    if isinstance(radii, (int, float)):
        radii = [radii] * len(pts)
    assert len(radii) == len(pts), (pts, radii)
    n = len(pts)
    path = pathops.Path()

    def corner(i, cmds):
        px, py = pts[i]
        qx, qy = pts[(i - 1) % n]
        nx, ny = pts[(i + 1) % n]
        ux, uy, lin = _norm(px - qx, py - qy)
        vx, vy, lout = _norm(nx - px, ny - py)
        r = radii[i]
        theta = math.acos(max(-1.0, min(1.0, ux * vx + uy * vy)))
        if r <= 0 or theta < 1e-3:
            cmds.append(("L", (px, py)))
            return
        avail_in = lin if (not closed and i - 1 == 0) else lin / 2
        avail_out = lout if (not closed and i + 1 == n - 1) else lout / 2
        t = min(r * math.tan(theta / 2), avail_in, avail_out)
        reff = t / math.tan(theta / 2)
        h = 4 / 3 * math.tan(theta / 4) * reff
        ax, ay = px - ux * t, py - uy * t
        bx, by = px + vx * t, py + vy * t
        cmds.append(("L", (ax, ay)))
        cmds.append(("C", (ax + ux * h, ay + uy * h), (bx - vx * h, by - vy * h), (bx, by)))

    cmds = []
    if closed:
        sx = (pts[-1][0] + pts[0][0]) / 2
        sy = (pts[-1][1] + pts[0][1]) / 2
        path.moveTo(sx, sy)
        for i in range(n):
            corner(i, cmds)
        cmds.append(("L", (sx, sy)))
    else:
        path.moveTo(*pts[0])
        for i in range(1, n - 1):
            corner(i, cmds)
        cmds.append(("L", pts[-1]))
    for c in cmds:
        if c[0] == "L":
            path.lineTo(*c[1])
        else:
            path.cubicTo(*c[1], *c[2], *c[3])
    if closed:
        path.close()
    return path


def rect(x0, y0, x1, y1):
    p = pathops.Path()
    p.moveTo(x0, y0)
    p.lineTo(x1, y0)
    p.lineTo(x1, y1)
    p.lineTo(x0, y1)
    p.close()
    return p


def st(pts, r=0, closed=False, y=(-300, 900), clip=None):
    """Stroke a skeleton, then clip it to the glyph box (and optional extra path)."""
    sk = skeleton(pts, r, closed)
    sk.stroke(S, pathops.LineCap.BUTT_CAP, pathops.LineJoin.MITER_JOIN, 12)
    out = pathops.op(sk, rect(XMIN, y[0], XMAX, y[1]), pathops.PathOp.INTERSECTION)
    if clip is not None:
        out = pathops.op(out, clip, pathops.PathOp.INTERSECTION)
    return out


def line(x0, y0, x1, y1, **kw):
    return st([(x0, y0), (x1, y1)], **kw)


def box(cx, cy, w, h):
    """A filled square dot (for i, j)."""
    return rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)


def ring(x0, y0, x1, y1, r):
    return st([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r, closed=True)


CAPY = (0, CAP)
XY = (0, XH)

# ---------------------------------------------------------------- glyphs
# Each entry: glyph name -> (codepoint, list of filled pathops Paths)

G = {}


# Uppercase -----------------------------------------------------------------
G["A"] = (ord("A"), [st([(L, 0), (L, C), (R, C), (R, 0)], [0, RC, RC, 0]), line(L, 300, R, 300)])
G["B"] = (ord("B"), [
    st([(L, 370), (L, C), (R - 30, C), (R - 30, 370), (L, 370)], [0, 0, 130, 130, 0]),
    st([(L, 370), (R, 370), (R, B), (L, B), (L, 380)], [0, 140, 140, 0, 0]),
])
G["C"] = (ord("C"), [st([(R, C), (L, C), (L, B), (R, B)], RC)])
G["D"] = (ord("D"), [st([(L, B), (L, C), (R, C), (R, B)], [0, 0, RC + 20, RC + 20], closed=True)])
G["E"] = (ord("E"), [st([(R, C), (L, C), (L, B), (R, B)], 0), line(L, 370, R - 40, 370)])
G["F"] = (ord("F"), [st([(R, C), (L, C), (L, 0)], 0), line(L, 370, R - 40, 370)])
G["G"] = (ord("G"), [st([(R, C), (L, C), (L, B), (R, B), (R, 320), (M, 320)], [0, RC, RC, RC, 0, 0])])
G["H"] = (ord("H"), [line(L, 0, L, CAP), line(R, 0, R, CAP), line(L, 370, R, 370)])
G["I"] = (ord("I"), [line(M, 0, M, CAP), line(160, C, 440, C), line(160, B, 440, B)])
G["J"] = (ord("J"), [st([(220, C), (R, C), (R, B), (L, B), (L, 220)], [0, 0, RC, RC, 0])])
G["K"] = (ord("K"), [
    line(L, 0, L, CAP),
    line(R + 20, 780, L, 250, y=CAPY),
    line(260, 449, R + 20, -60, y=CAPY),
])
G["L"] = (ord("L"), [st([(L, CAP), (L, B), (R, B)], 0)])
G["M"] = (ord("M"), [st([(L, 0), (L, C), (M, 260), (R, C), (R, 0)], 0, y=CAPY)])
G["N"] = (ord("N"), [st([(L, 0), (L, C), (R, B), (R, CAP)], 0, y=CAPY)])
G["O"] = (ord("O"), [ring(L, B, R, C, RC)])
G["P"] = (ord("P"), [st([(L, 0), (L, C), (R, C), (R, 320), (L, 320)], [0, 0, RC, RC, 0])])
G["Q"] = (ord("Q"), [ring(L, B, R, C, RC), line(330, 60, R, -230, y=(-140, CAP))])
G["R"] = (ord("R"), [
    st([(L, 0), (L, C), (R, C), (R, 340), (L, 340)], [0, 0, RC, RC, 0]),
    line(290, 340, R + 10, -40, y=CAPY),
])
G["S"] = (ord("S"), [st([(R, C), (L, C), (L, 370), (R, 370), (R, B), (L, B)], [0, RC, 140, 140, RC, 0])])
G["T"] = (ord("T"), [line(L - 20, C, R + 20, C), line(M, 0, M, C)])
G["U"] = (ord("U"), [st([(L, CAP), (L, B), (R, B), (R, CAP)], [0, RC, RC, 0])])
G["V"] = (ord("V"), [st([(L - 30, 800), (M, 20), (R + 30, 800)], 0, y=CAPY)])
G["W"] = (ord("W"), [st([(L, CAP), (L, B), (R, B), (R, CAP)], [0, RL, RL, 0]), line(M, B, M, 460)])
G["X"] = (ord("X"), [line(L - 20, 780, R + 20, -80, y=CAPY), line(R + 20, 780, L - 20, -80, y=CAPY)])
G["Y"] = (ord("Y"), [st([(L - 30, 800), (M, 330), (R + 30, 800)], 0, y=CAPY), line(M, 0, M, 340)])
G["Z"] = (ord("Z"), [st([(L, C), (R, C), (L, B), (R, B)], 0, y=CAPY)])

# Lowercase -----------------------------------------------------------------
G["a"] = (ord("a"), [
    st([(L + 20, X), (R, X), (R, 0)], [0, RL, 0]),
    st([(R, 290), (L, 290), (L, B), (R, B)], [0, 100, 100, 0]),
])
G["b"] = (ord("b"), [line(L, 0, L, ASC), st([(L, X), (R, X), (R, B), (L, B)], [0, RL, RL, 0])])
G["c"] = (ord("c"), [st([(R, X), (L, X), (L, B), (R, B)], RL)])
G["d"] = (ord("d"), [line(R, 0, R, ASC), st([(R, X), (L, X), (L, B), (R, B)], [0, RL, RL, 0])])
G["e"] = (ord("e"), [st([(L, 270), (R, 270), (R, X), (L, X), (L, B), (R, B)], [0, 0, RL, RL, RL, 0])])
G["f"] = (ord("f"), [st([(R, A), (250, A), (250, 0)], [0, 140, 0]), line(L + 10, X, R - 40, X)])
G["g"] = (ord("g"), [
    st([(R, X), (L, X), (L, B), (R, B)], [0, RL, RL, 0]),
    st([(R, XH), (R, D), (L + 10, D)], [0, RL, 0]),
])
G["h"] = (ord("h"), [line(L, 0, L, ASC), st([(L, X), (R, X), (R, 0)], [0, RL, 0])])
G["i"] = (ord("i"), [st([(150, X), (M, X), (M, B)], 0), line(150, B, 450, B), box(M, 665, 100, 100)])
G["j"] = (ord("j"), [st([(170, X), (400, X), (400, D), (L, D)], [0, 0, RL, 0]), box(400, 665, 100, 100)])
G["k"] = (ord("k"), [
    line(L, 0, L, ASC),
    line(R + 20, 580, L, 200, y=XY),
    line(250, 336, R + 20, -50, y=XY),
])
G["l"] = (ord("l"), [st([(150, A), (M, A), (M, B), (R, B)], [0, 0, RL, 0])])
G["m"] = (ord("m"), [line(L, 0, L, XH), st([(L, X), (R, X), (R, 0)], [0, 90, 0]), line(M, 0, M, X)])
G["n"] = (ord("n"), [line(L, 0, L, XH), st([(L, X), (R, X), (R, 0)], [0, RL, 0])])
G["o"] = (ord("o"), [ring(L, B, R, X, RL)])
G["p"] = (ord("p"), [line(L, DSC, L, XH), st([(L, X), (R, X), (R, B), (L, B)], [0, RL, RL, 0])])
G["q"] = (ord("q"), [line(R, DSC, R, XH), st([(R, X), (L, X), (L, B), (R, B)], [0, RL, RL, 0])])
G["r"] = (ord("r"), [line(L, 0, L, XH), st([(L, 200), (L, X), (R, X), (R, 380)], [0, RL, 70, 0])])
G["s"] = (ord("s"), [st([(R, X), (L, X), (L, 265), (R, 265), (R, B), (L, B)], [0, 110, 105, 105, 110, 0])])
G["t"] = (ord("t"), [st([(250, 660), (250, B), (R, B)], [0, RL, 0]), line(L + 10, X, R - 40, X)])
G["u"] = (ord("u"), [st([(L, XH), (L, B), (R, B)], [0, RL, 0]), line(R, 0, R, XH)])
G["v"] = (ord("v"), [st([(L - 30, 580), (M, 20), (R + 30, 580)], 0, y=XY)])
G["w"] = (ord("w"), [st([(L, XH), (L, B), (R, B), (R, XH)], [0, 110, 110, 0]), line(M, B, M, 340)])
G["x"] = (ord("x"), [line(L - 20, 580, R + 20, -60, y=XY), line(R + 20, 580, L - 20, -60, y=XY)])
G["y"] = (ord("y"), [
    line(R + 20, 580, 150, DSC - 40, y=(DSC, XH)),
    line(L - 20, 580, 290, 50, y=(DSC, XH)),
])
G["z"] = (ord("z"), [st([(L, X), (R, X), (L, B), (R, B)], 0, y=XY)])

# Digits --------------------------------------------------------------------
_zero_counter = skeleton([(L, B), (R, B), (R, C), (L, C)], RC, closed=True)
DIGITS = {
    "zero": ("0", [ring(L, B, R, C, RC), line(R, C - 60, L, B + 60, clip=_zero_counter)]),
    "one": ("1", [st([(140, 540), (M, C), (M, 0)], 0, y=CAPY), line(150, B, 450, B)]),
    "two": ("2", [st([(L, C), (R, C), (R, 370), (L, 370), (L, B), (R, B)], [0, RC, 130, 130, 0, 0])]),
    "three": ("3", [st([(L, C), (R, C), (R, B), (L, B)], [0, RC, RC, 0]), line(190, 370, R, 370)]),
    "four": ("4", [st([(390, C), (L, 230), (R + 60, 230)], 0, y=CAPY), line(390, 0, 390, CAP)]),
    "five": ("5", [st([(R, C), (L, C), (L, 400), (R, 400), (R, B), (L, B)], [0, 0, 0, 140, 140, 0])]),
    "six": ("6", [st([(R, C), (L, C), (L, B), (R, B), (R, 400), (L, 400)], [0, RC, RC, 140, 140, 0])]),
    "seven": ("7", [st([(L, C), (R, C), (220, -40)], 0, y=CAPY)]),
    "eight": ("8", [ring(L + 25, 380, R - 25, C, 120), ring(L, B, R, 380, 140)]),
    "nine": ("9", [st([(L, B), (R, B), (R, C), (L, C), (L, 300), (R, 300)], [0, RC, RC, 140, 140, 0])]),
}
for name, (ch, paths) in DIGITS.items():
    G[name] = (ord(ch), paths)


# ---------------------------------------------------------------- assembly

def outline(paths):
    acc = pathops.Path()
    for p in paths:
        acc = pathops.op(acc, p, pathops.PathOp.UNION)
    return pathops.simplify(acc, clockwise=False)  # PostScript direction


def notdef():
    p = pathops.op(rect(60, 0, 540, CAP), rect(120, 60, 480, CAP - 60), pathops.PathOp.DIFFERENCE)
    return pathops.simplify(p, clockwise=False)


def build():
    os.makedirs(OUT, exist_ok=True)
    order = [".notdef", "space"] + [c for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"] + \
            [c for c in "abcdefghijklmnopqrstuvwxyz"] + list(DIGITS)
    outlines = {".notdef": notdef(), "space": pathops.Path()}
    cmap = {0x20: "space"}
    for name in order[2:]:
        cp, paths = G[name]
        outlines[name] = outline(paths)
        cmap[cp] = name

    recordings = {}
    for name in order:
        rec = RecordingPen()
        outlines[name].draw(rec)
        recordings[name] = rec

    def make(cff):
        fb = FontBuilder(UPM, isTTF=not cff)
        fb.setupGlyphOrder(order)
        fb.setupCharacterMap(cmap)
        metrics = {}
        if cff:
            charstrings = {}
            for name in order:
                pen = T2CharStringPen(ADV, None)
                recordings[name].replay(pen)
                charstrings[name] = pen.getCharString()
            fb.setupCFF(PS_NAME, {"FullName": f"{FAMILY} Regular", "isFixedPitch": True},
                        charstrings, {})
            for name in order:
                b = outlines[name].bounds if outlines[name].contours else (0, 0, 0, 0)
                metrics[name] = (ADV, round(b[0]))
        else:
            glyphs = {}
            for name in order:
                pen = TTGlyphPen(None)
                recordings[name].replay(Cu2QuPen(pen, max_err=1.0, reverse_direction=True))
                glyphs[name] = pen.glyph()
            fb.setupGlyf(glyphs)
            for name in order:
                metrics[name] = (ADV, getattr(glyphs[name], "xMin", 0))
        fb.setupHorizontalMetrics(metrics)
        fb.setupHorizontalHeader(ascent=800, descent=-250, lineGap=0)
        fb.setupNameTable({
            "familyName": FAMILY,
            "styleName": "Regular",
            "uniqueFontIdentifier": f"{VERSION};{PS_NAME}",
            "fullName": f"{FAMILY} Regular",
            "psName": PS_NAME,
            "version": f"Version {VERSION}",
            "copyright": "Copyright 2026 the Ferrite Mono authors",
            "licenseDescription": "Licensed under the SIL Open Font License, Version 1.1",
            "licenseInfoURL": "https://openfontlicense.org",
        })
        fb.setupOS2(
            sTypoAscender=800, sTypoDescender=-250, sTypoLineGap=0,
            usWinAscent=800, usWinDescent=250,
            sxHeight=XH, sCapHeight=CAP, xAvgCharWidth=ADV,
            fsType=0, usWeightClass=400, fsSelection=0x40 | 0x80,  # REGULAR | USE_TYPO_METRICS
            achVendID="NONE",
            version=4,
            panose=Panose(bFamilyType=2, bProportion=9),  # Latin text, monospaced
            ulUnicodeRange1=1, ulCodePageRange1=1,
        )
        fb.setupPost(isFixedPitch=1, underlinePosition=-120, underlineThickness=S // 2)
        return fb.font

    otf = make(cff=True)
    otf.save(os.path.join(OUT, f"{PS_NAME}.otf"))
    ttf = make(cff=False)
    ttf.save(os.path.join(OUT, f"{PS_NAME}.ttf"))
    woff2 = TTFont(os.path.join(OUT, f"{PS_NAME}.ttf"))
    woff2.flavor = "woff2"
    woff2.save(os.path.join(OUT, f"{PS_NAME}.woff2"))
    print("wrote", sorted(os.listdir(OUT)))


if __name__ == "__main__":
    build()
