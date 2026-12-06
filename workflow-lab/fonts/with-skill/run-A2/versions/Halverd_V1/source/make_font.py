"""Generator for Halverd, a humanist serif text face in Regular and Italic.

Every glyph is built from the shared parameters below. Curves are drawn by a
broad-nib model: a flat pen held at NIB_ANGLE is swept along a centreline, which
gives the angled stress of humanist (calligraphic) letters. Stems, serifs and
bars are polygons. The pieces of a glyph are merged into overlap-free outlines
with skia-pathops, then smooth runs are turned into TrueType quadratic splines.

Run from the delivery folder:

    uv run --no-project --isolated --with skia-pathops python -I source/make_font.py

It writes source/build/Halverd-Regular.json and source/build/Halverd-Italic.json.
Never edit the JSON by hand; change a parameter here and run this again.
"""

import json
import math
import sys
from pathlib import Path

import pathops

FAMILY = "Halverd"

# Licence, copyright, embedding permission and version are the user's decisions.
# The user could not be reached in this run, so these are the placeholder
# defaults that say no decision was made (see PROVENANCE.md and SPEC.md).
COPYRIGHT = "No copyright holder named by the user; see PROVENANCE.md"
LICENSE = "No licence chosen by the user; see PROVENANCE.md"
FS_TYPE = 2
VERSION = "1.000"

UNITS_PER_EM = 1000
ASCENDER = 900  # line top (hhea / typo ascender)
DESCENDER = -260  # line bottom

# Vertical proportions
XH = 468  # x-height (top of x)
CAP = 670  # cap height (top of H)
ASC = 720  # lowercase ascender
DSC = -225  # lowercase descender
FIG = 650  # lining figure height
OVS = 12  # overshoot of round shapes

# Weights
S = 84  # lowercase stem
CS = 92  # capital stem
FS_ = 88  # figure stem
HAIR = 40  # lowercase horizontal bars
CHAIR = 44  # capital horizontal bars
THIN = 36  # thin diagonals, lowercase
CTHIN = 40  # thin diagonals, capitals

# Broad nib: angle of the pen's edge from horizontal, and the pen's own thickness.
NIB_ANGLE = 20.0
NIB_T = 22.0

# Serifs
SER_H = 26  # slab thickness
SER_E = 54  # lowercase serif reach beyond the stem
CSER_E = 62  # capital serif reach
BRK_H = 34  # bracket length along the slab
BRK_V = 40  # bracket length up the stem
HEAD_DROP = 36  # how far the lowercase wedge's tip sits below the stem top
HEAD_TIP = 18  # vertical face of the wedge tip

# Sidebearings by side kind, measured from the outermost point of the glyph.
SB = {
    "st": 24, "rd": 34, "op": 18, "dg": 8,
    "Cst": 30, "Crd": 40, "Cop": 22, "Cdg": 6,
    "p": 44, "fig": 38, "none": 0,
}
SPACE = 236

STYLES = {
    "Regular": {"WEIGHT": 400, "ITALIC": False, "ANGLE": 0.0, "XSCALE": 1.0},
    "Italic": {"WEIGHT": 400, "ITALIC": True, "ANGLE": -10.0, "XSCALE": 0.92},
}

BUILD = Path(__file__).resolve().parent / "build"
PEN_POINTS = 28  # points on the elliptical pen outline
STEP = 7.0  # resampling step along a nib centreline, font units


def nib_len(vthick):
    """Length of the elliptical pen that gives a vertical stroke of thickness vthick."""
    a = math.radians(NIB_ANGLE)
    return math.sqrt(max(vthick ** 2 - (NIB_T * math.sin(a)) ** 2, 1)) / math.cos(a)


def hthick(L):
    """Thickness of a horizontal stroke drawn with pen length L."""
    a = math.radians(NIB_ANGLE)
    return math.sqrt((L * math.sin(a)) ** 2 + (NIB_T * math.cos(a)) ** 2)


L_LC = nib_len(S * 1.04)
L_UC = nib_len(CS * 1.04)
H_LC = hthick(L_LC)  # thickness of a horizontal nib stroke, lowercase
H_UC = hthick(L_UC)
V_LC = S * 1.04
V_UC = CS * 1.04

PUSH = 1 / math.cos(math.radians(22.5))


# ---------------------------------------------------------------- primitives
# A contour is a list of (x, y, on_curve). All primitive contours are solid.


def on(x, y):
    return (float(x), float(y), True)


def off(x, y):
    return (float(x), float(y), False)


def rect(x0, y0, x1, y1):
    return [on(x0, y0), on(x0, y1), on(x1, y1), on(x1, y0)]


def poly(pts):
    return [on(x, y) for x, y in pts]


def dot(cx, cy, rx, ry=None):
    ry = rx if ry is None else ry
    pts = []
    for ang in range(0, 360, 90):
        a = math.radians(ang)
        pts.append(on(cx + rx * math.cos(a), cy + ry * math.sin(a)))
        for f in (0.25, 0.75):
            b = math.radians(ang + 90 * f)
            pts.append(off(cx + rx * PUSH * math.cos(b), cy + ry * PUSH * math.sin(b)))
    return pts


def diag(x0, y0, x1, y1, t):
    """A straight stroke between two centre points, cut horizontally at both ends.
    t is the stroke's thickness measured at right angles to it."""
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy)
    sin_a = abs(dy) / ln if ln else 1
    w = t / max(sin_a, 0.2)
    return poly([(x0 - w / 2, y0), (x0 + w / 2, y0), (x1 + w / 2, y1), (x1 - w / 2, y1)])


def spline(points, closed=False):
    """A Catmull-Rom curve through the points, as a dense polyline."""
    pts = list(points)
    if closed:
        ext = [pts[-1]] + pts + [pts[0], pts[1]]
    else:
        ext = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        seg = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
        n = max(4, int(seg / 4))
        for j in range(n):
            t = j / n
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(pts[0] if closed else pts[-1])
    return out


def earc(cx, cy, rx, ry, a0, a1):
    """Elliptical arc centreline from angle a0 to a1 in degrees (either direction)."""
    n = max(8, int(abs(a1 - a0) / 2))
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def resample(path, step=STEP):
    out = [path[0]]
    carry = 0.0
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        d = step - carry
        while d <= seg:
            t = d / seg
            out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
            d += step
        carry = seg - (d - step)
    if math.hypot(out[-1][0] - path[-1][0], out[-1][1] - path[-1][1]) > 0.5:
        out.append(path[-1])
    return out


def hull(pts):
    pts = sorted(set(pts))
    if len(pts) <= 2:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def nib(path, L=L_LC, T=NIB_T, angle=NIB_ANGLE):
    """Sweep a flat elliptical pen (length L, thickness T, edge at angle degrees)
    along the centreline path. Returns solid contours."""
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    shape = []
    for i in range(PEN_POINTS):
        t = 2 * math.pi * i / PEN_POINTS
        ex, ey = L / 2 * math.cos(t), T / 2 * math.sin(t)
        shape.append((ex * ca - ey * sa, ex * sa + ey * ca))

    def stamp(p):
        x, y = p
        return [(x + dx, y + dy) for dx, dy in shape]

    pts = resample(path)
    contours = []
    for p, q in zip(pts, pts[1:]):
        contours.append(poly(hull(stamp(p) + stamp(q))))
    if len(pts) == 1:
        contours.append(poly(hull(stamp(pts[0]))))
    return contours


def bracket(xc, y, sx, sy):
    """Concave fillet at corner (xc, y): reaches BRK_H along x in direction sx and
    BRK_V along y in direction sy."""
    return [on(xc + sx * BRK_H, y), off(xc, y), on(xc, y + sy * BRK_V), on(xc, y)]


def slab(x0, x1, y, el, er, up=True, h=SER_H, brk=True):
    """A bracketed slab serif under (up=True, at a baseline) or over (up=False,
    at a top line) the stem from x0 to x1."""
    out = []
    if up:
        out.append(rect(x0 - el, y, x1 + er, y + h))
        if brk and el > 0:
            out.append(bracket(x0, y + h, -1, 1))
        if brk and er > 0:
            out.append(bracket(x1, y + h, 1, 1))
    else:
        out.append(rect(x0 - el, y - h, x1 + er, y))
        if brk and el > 0:
            out.append(bracket(x0, y - h, -1, -1))
        if brk and er > 0:
            out.append(bracket(x1, y - h, 1, -1))
    return out


def head(x0, x1, top, ext=SER_E + 6):
    """Lowercase wedge serif on the left of a stem's top: slopes up to the right."""
    tip_y = top - HEAD_DROP
    return [
        [on(x0 - ext, tip_y - HEAD_TIP), on(x0 - ext, tip_y), on(x1, top), on(x1, top - 150), on(x0, top - 150),
         on(x0, tip_y - HEAD_TIP - BRK_V), off(x0, tip_y - HEAD_TIP)],
    ]


def tx(contours, fx):
    """Apply a point function to contours."""
    return [[(*fx(x, y), o) for x, y, o in c] for c in contours]


def mirror_x(contours, axis):
    return [list(reversed(c)) for c in tx(contours, lambda x, y: (2 * axis - x, y))]


def mirror_y(contours, axis):
    return [list(reversed(c)) for c in tx(contours, lambda x, y: (x, 2 * axis - y))]


def rotate180(contours, cx, cy):
    return tx(contours, lambda x, y: (2 * cx - x, 2 * cy - y))


def shift(contours, dx, dy=0):
    return tx(contours, lambda x, y: (x + dx, y + dy))


# ---------------------------------------------------------------- merging


class _Rec:
    def __init__(self):
        self.contours = []
        self.cur = None

    def moveTo(self, p):
        self.cur = [(p[0], p[1], True)]

    def lineTo(self, p):
        self.cur.append((p[0], p[1], True))

    def qCurveTo(self, *pts):
        if self.cur is None:  # a closed contour made only of off-curve points
            if pts[-1] is not None:
                raise ValueError("qCurveTo without a start point")
            offs = pts[:-1]
            c = []
            for i, p in enumerate(offs):  # give it on-curve points at the midpoints
                q = offs[(i + 1) % len(offs)]
                c.append((p[0], p[1], False))
                c.append(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, True))
            self.contours.append(c)
            return
        for p in pts[:-1]:
            self.cur.append((p[0], p[1], False))
        if pts[-1] is not None:
            self.cur.append((pts[-1][0], pts[-1][1], True))

    def curveTo(self, *pts):
        raise ValueError("cubic segment produced; the generator only draws quadratics")

    def closePath(self):
        c = self.cur
        if c is None:  # already stored by qCurveTo (an all-off-curve contour)
            return
        if len(c) > 1 and c[0][:2] == c[-1][:2] and c[-1][2]:
            c = c[:-1]
        self.contours.append(c)
        self.cur = None

    endPath = closePath


def _signed_area(c):
    return sum(c[i][0] * c[(i + 1) % len(c)][1] - c[(i + 1) % len(c)][0] * c[i][1] for i in range(len(c))) / 2


def _draw(path, contour):
    c = list(contour)
    if _signed_area(c) < 0:  # make every input contour counter-clockwise
        c = c[::-1]
    start = next(i for i, p in enumerate(c) if p[2])
    c = c[start:] + c[:start]
    path.moveTo(c[0][0], c[0][1])
    pending = None
    for x, y, o in c[1:] + [c[0]]:
        if o:
            if pending is None:
                path.lineTo(x, y)
            else:
                path.quadTo(pending[0], pending[1], x, y)
                pending = None
        else:
            if pending is not None:
                mx, my = (pending[0] + x) / 2, (pending[1] + y) / 2
                path.quadTo(pending[0], pending[1], mx, my)
            pending = (x, y)
    path.close()


def union(contours):
    p = pathops.Path()
    for c in contours:
        _draw(p, c)
    q = pathops.simplify(p, fix_winding=True, clockwise=True)
    rec = _Rec()
    q.draw(rec)
    return rec.contours


def _turn(a, b, c):
    v1 = (b[0] - a[0], b[1] - a[1])
    v2 = (c[0] - b[0], c[1] - b[1])
    l1, l2 = math.hypot(*v1), math.hypot(*v2)
    if l1 == 0 or l2 == 0:
        return 0.0, l1, l2
    cosv = max(-1, min(1, (v1[0] * v2[0] + v1[1] * v2[1]) / (l1 * l2)))
    return math.degrees(math.acos(cosv)), l1, l2


def smooth(contour):
    """Turn runs of short, gently turning line segments into a quadratic spline.
    Corners and the ends of long straight edges stay on the curve."""
    c = [p for i, p in enumerate(contour) if math.hypot(p[0] - contour[i - 1][0], p[1] - contour[i - 1][1]) > 0.8]
    n = len(c)
    if n < 6:
        return c
    flags = []
    for i in range(n):
        a, b, d = c[i - 1], c[i], c[(i + 1) % n]
        if not (a[2] and b[2] and d[2]):
            flags.append(False)
            continue
        ang, l1, l2 = _turn(a, b, d)
        flags.append(ang < 28 and l1 < 30 and l2 < 30)
    out = []
    run = 0
    for i, p in enumerate(c):
        if flags[i]:
            run += 1
            if run % 2 == 0:
                continue  # drop every other smooth point; the spline stays close
            out.append((p[0], p[1], False))
        else:
            run = 0
            out.append(p)
    if not any(p[2] for p in out):
        out[0] = (out[0][0], out[0][1], True)
    return out


def clean(contour):
    """Round to integers and drop duplicate and collinear on-curve points."""
    pts = [(round(x), round(y), o) for x, y, o in contour]
    out = []
    for p in pts:
        if out and out[-1][:2] == p[:2]:
            if p[2]:
                out[-1] = p
            continue
        out.append(p)
    while len(out) > 1 and out[0][:2] == out[-1][:2]:
        out.pop()
    changed = True
    while changed and len(out) > 3:
        changed = False
        for i in range(len(out)):
            a, b, d = out[i - 1], out[i], out[(i + 1) % len(out)]
            if a[2] and b[2] and d[2]:
                cr = (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0])
                if cr == 0:
                    del out[i]
                    changed = True
                    break
    return [[x, y, o] for x, y, o in out]


# ---------------------------------------------------------------- glyph kit


class K:
    """Per-style drawing context."""

    def __init__(self, style):
        self.ital = STYLES[style]["ITALIC"]

    # lowercase pieces --------------------------------------------------
    def foot(self, x0, x1, el=SER_E, er=SER_E, y=0, exit_=False):
        """Foot serif; in italic a stem marked exit_ gets an exit stroke instead,
        and other italic feet are plain."""
        if self.ital and exit_:
            xc = (x0 + x1) / 2
            return nib(spline([(xc, 150), (xc + 2, 60), (xc + 40, H_LC / 2 + 2), (xc + 110, 30), (xc + 150, 85)]), L=L_LC * 0.92)
        if self.ital and y == 0:
            return []
        return slab(x0, x1, y, el, er)

    def arch(self, x_left, x_right, top=XH, join=None):
        """A lowercase arch from a left stem to the top of a right stem."""
        join = (XH - 250 if self.ital else XH - 185) if join is None else join
        cl, cr = x_left + S / 2, x_right - S / 2
        w = cr - cl
        yt = top + OVS - H_LC / 2
        return nib(spline([(cl, join - 40), (cl + S * 0.35, join + 50), (cl + w * 0.38, yt), (cl + w * 0.72, yt - 8), (cr - 4, top - 110), (cr, top - 200), (cr, top - 280)]))


def G(contours, left, right):
    return {"contours": contours, "left": left, "right": right}


# ---------------------------------------------------------------- lowercase


def lc_n(k, asc=False):
    W = 446
    top = ASC if asc else XH
    c = [rect(0, 0, S, top - HEAD_DROP)] + head(0, S, top) + k.foot(0, S)
    c += [rect(W - S, 0, W, XH - 220)] + k.foot(W - S, W, exit_=True)
    c += k.arch(0, W)
    return G(c, "st", "st")


def lc_h(k):
    return lc_n(k, asc=True)


def lc_m(k):
    W = 716
    mid = (W - S) / 2
    c = [rect(0, 0, S, XH - HEAD_DROP)] + head(0, S, XH) + k.foot(0, S)
    c += [rect(mid, 0, mid + S, XH - 220)] + k.foot(mid, mid + S)
    c += [rect(W - S, 0, W, XH - 220)] + k.foot(W - S, W, exit_=True)
    c += k.arch(0, mid + S) + k.arch(mid, W)
    return G(c, "st", "st")


def lc_u(k):
    W = 446
    c = [rect(0, 200, S, XH - HEAD_DROP)] + head(0, S, XH)
    c += [rect(W - S, 0, W, XH - HEAD_DROP)] + head(W - S, W, XH)
    c += k.foot(W - S, W, el=0, er=SER_E, exit_=True)
    arch = k.arch(0, W)
    c += rotate180(arch, W / 2, XH / 2)
    return G(c, "st", "st")


def lc_o(k):
    W = 470
    rx, ry = W / 2 - V_LC / 2, XH / 2 + OVS - H_LC / 2
    c = nib(earc(W / 2, XH / 2, rx, ry, 0, 362))
    return G(c, "rd", "rd")


def lc_c(k):
    W = 410
    rx, ry = 235 - V_LC / 2, XH / 2 + OVS - H_LC / 2
    cx = 235
    c = nib(earc(cx, XH / 2, rx, ry, 42, 322))
    xt = cx + rx * math.cos(math.radians(42))
    yt = XH / 2 + ry * math.sin(math.radians(42))
    c += [dot(xt - 2, yt - 10, 40)]
    return G(c, "rd", "op")


def lc_e(k):
    W = 444
    cx = W / 2
    rx, ry = W / 2 - V_LC / 2, XH / 2 + OVS - H_LC / 2
    c = nib(earc(cx, XH / 2, rx, ry, 10, 326))
    bar_y = XH / 2 + ry * math.sin(math.radians(10))
    c.append(rect(cx - rx, bar_y - HAIR / 2 - 4, cx + rx + V_LC / 2 - 2, bar_y + HAIR / 2 - 4))
    return G(c, "rd", "op")


def bowl_left(k, stem_c, top=XH, W=None):
    """A bowl to the left of a stem whose centre is stem_c (d, q, italic a)."""
    left_c = V_LC / 2
    cx = (left_c + stem_c) / 2 + 6
    rx = (stem_c - left_c) / 2 - 2
    ry = top / 2 + OVS - H_LC / 2
    return nib(earc(cx, top / 2, rx, ry, 32, 328))


def lc_d(k):
    W = 492
    c = [rect(W - S, 0, W, ASC - HEAD_DROP)] + head(W - S, W, ASC)
    c += k.foot(W - S, W, el=0, er=SER_E, exit_=True)
    c += bowl_left(k, W - S / 2)
    return G(c, "rd", "st")


def lc_b(k):
    d = lc_d(k)
    W = 492
    c = [rect(0, 0, S, ASC - HEAD_DROP)] + head(0, S, ASC)
    c += mirror_x(bowl_left(k, W - S / 2), W / 2)
    if not k.ital:
        c.append(poly([(0, 0), (S, 0), (S, 60), (-24, 0)]))  # small spur at the foot
    return G(c, "st", "rd")


def lc_p(k):
    W = 492
    c = [rect(0, DSC, S, XH - HEAD_DROP)] + head(0, S, XH) + slab(0, S, DSC, SER_E, SER_E)
    c += mirror_x(bowl_left(k, W - S / 2), W / 2)
    return G(c, "st", "rd")


def lc_q(k):
    W = 492
    c = [rect(W - S, DSC, W, XH + 6)] + slab(W - S, W, DSC, SER_E, SER_E)
    c += [poly([(W - S, XH + 6), (W, XH + 6), (W + 40, XH + 30), (W - 20, XH + 30)])]  # spur at the top
    c += bowl_left(k, W - S / 2)
    return G(c, "rd", "st")


def lc_a(k):
    if k.ital:
        W = 470
        c = [rect(W - S, 0, W, XH - 10)]
        c += [poly([(W - S, XH - 10), (W, XH - 10), (W, XH + 2), (W - S + 10, XH + 2)])]
        c += k.foot(W - S, W, exit_=True)
        c += bowl_left(k, W - S / 2)
        return G(c, "rd", "st")
    W = 420
    yt = XH + OVS - H_LC / 2
    c = [rect(W - S, 0, W, XH - 160)] + slab(W - S, W, 0, 18, SER_E)
    c += nib(spline([(62, XH - 118), (110, XH - 40), (W * 0.48, yt), (W - S / 2 - 8, XH - 80), (W - S / 2, XH - 170), (W - S / 2, XH - 230)]))
    c += [dot(64, XH - 112, 42)]
    c += nib(spline([(W - S / 2, 262), (W * 0.42, 258), (V_LC / 2 + 4, 150), (W * 0.36, H_LC / 2 - OVS + 2), (W - S / 2 - 10, 70)]))
    return G(c, "rd", "st")


def lc_g(k):
    W = 474
    if k.ital:
        c = [rect(W - S, -40, W, XH - 10)]
        c += [poly([(W - S, XH - 10), (W, XH - 10), (W, XH + 2), (W - S + 10, XH + 2)])]
        c += bowl_left(k, W - S / 2)
        c += nib(spline([(W - S / 2, -20), (W - S / 2 - 8, DSC + 90), (W * 0.5, DSC + H_LC / 2 - OVS + 4), (W * 0.18, DSC + 28), (W * 0.06, DSC + 80)]))
        return G(c, "rd", "st")
    cx, cy, rx, ry = 200, 318, 118, 150 - H_LC / 2 + 6
    c = nib(earc(cx, cy, rx, ry, 0, 362))
    c.append(rect(cx + rx - 30, XH - 34, cx + rx + 106, XH + 6))
    c.append(rect(cx + rx + 76, XH - 70, cx + rx + 106, XH + 6))
    # The link runs down and left from the upper bowl into the top of the loop.
    c += nib(spline([(cx - 40, cy - ry * 0.98), (cx - 100, 110), (cx - 70, 30), (cx + 20, -6)]))
    lcx = W / 2 - 6
    lry = (-100 - (DSC + H_LC / 2 - OVS))
    c += nib(earc(lcx, -100, W / 2 - 6 - V_LC / 2, lry, 0, 362))
    return G(c, "rd", "rd")


def lc_i(k, dotted=True, j=False):
    c = [rect(0, 0 if not j else DSC + 110, S, XH - HEAD_DROP)] + head(0, S, XH)
    if j:
        c += nib(spline([(S / 2, 40), (S / 2, DSC + 110), (S / 2 - 40, DSC + 30), (S / 2 - 120, DSC + H_LC / 2 - OVS), (S / 2 - 190, DSC + 50)]))
        c += [dot(S / 2 - 178, DSC + 58, 40)]
    else:
        c += k.foot(0, S, exit_=True)
    c += [dot(S / 2 + 6, XH + 172, 52)]
    return G(c, "dg" if j else "st", "st")


def lc_j(k):
    return lc_i(k, j=True)


def lc_l(k):
    c = [rect(0, 0, S, ASC - HEAD_DROP)] + head(0, S, ASC) + k.foot(0, S, exit_=True)
    return G(c, "st", "st")


def lc_k(k):
    c = [rect(0, 0, S, ASC - HEAD_DROP)] + head(0, S, ASC) + k.foot(0, S)
    ax = S + 270
    c.append(diag(S - 10, 150, ax - 20, XH, THIN))
    c += slab(ax - 40, ax, XH, 46, 46, up=False, brk=False)
    lx = S + 300
    c.append(diag(S + 104, 262, lx, 0, S * 0.98))
    if k.ital:
        c += nib(spline([(lx - 20, 40), (lx + 20, H_LC / 2 + 2), (lx + 80, 50)]), L=L_LC * 0.8)
    else:
        c += slab(lx - 50, lx + 50, 0, 20, 40, brk=False)
    return G(c, "st", "dg")


def lc_r(k):
    c = [rect(0, 0, S, XH - HEAD_DROP)] + head(0, S, XH)
    c += k.foot(0, S, el=SER_E, er=SER_E + 24) if not k.ital else []
    yt = XH + OVS - H_LC / 2
    c += nib(spline([(S / 2, XH - 210), (S * 0.85, XH - 90), (S + 80, yt), (S + 160, XH - 24)]))
    c += [dot(S + 168, XH - 56, 44)]
    return G(c, "st", "op")


def lc_s(k):
    W = 372
    yt, yb = XH + OVS - H_LC / 2, -OVS + H_LC / 2
    c = nib(spline([(W - 58, XH - 92), (W - 70, XH - 34), (W * 0.48, yt), (V_LC / 2 + 22, XH - 60), (V_LC / 2 + 4, XH - 140), (W * 0.32, XH * 0.6), (W * 0.68, XH * 0.42), (W - V_LC / 2 - 4, XH * 0.2), (W - V_LC / 2 - 20, 50), (W * 0.48, yb), (V_LC / 2 + 2, 40), (V_LC / 2 - 6, 110)]))
    return G(c, "rd", "rd")


def lc_t(k):
    c = [poly([(0, 140), (0, XH + 30), (S, XH + 130), (S, 140)])]
    c += nib(spline([(S / 2, 200), (S / 2 + 2, 70), (S + 60, H_LC / 2 - OVS + 2), (S + 150, 40), (S + 178, 92)]))
    c.append(rect(-62, XH - HAIR, S + 130, XH))
    return G(c, "dg", "op")


def lc_f(k):
    c = []
    yt = ASC + OVS - H_LC / 2
    if k.ital:
        c.append(rect(0, DSC + 120, S, ASC - 140))
        c += nib(spline([(S / 2, DSC + 140), (S / 2 - 20, DSC + 40), (S / 2 - 100, DSC + H_LC / 2 - OVS), (S / 2 - 170, DSC + 40)]))
    else:
        c.append(rect(0, 0, S, ASC - 140))
        c += slab(0, S, 0, SER_E, SER_E + 30)
    c += nib(spline([(S / 2, ASC - 200), (S / 2 + 2, ASC - 100), (S + 50, yt), (S + 140, yt + 4), (S + 196, ASC - 36)]))
    c += [dot(S + 186, ASC - 62, 42)]
    c.append(rect(-62, XH - HAIR, S + 136, XH))
    return G(c, "dg", "dg")


def _v_parts(k, W, top, t_thick, t_thin, desc_tail=False, ital=False):
    lt, rt = (52, top), (W - 52, top)
    bx = W / 2
    c = [diag(lt[0], top, bx - 16, -6, t_thick), diag(rt[0], top, bx + 8, -6, t_thin)]
    c += slab(lt[0] - t_thick * 0.6, lt[0] + t_thick * 0.6, top, SER_E * 0.75, SER_E * 0.75, up=False, brk=False)
    c += slab(rt[0] - t_thin * 0.7, rt[0] + t_thin * 0.7, top, SER_E * 0.75, SER_E * 0.75, up=False, brk=False)
    return c


def lc_v(k):
    W = 452
    return G(_v_parts(k, W, XH, S * 0.98, THIN), "dg", "dg")


def lc_w(k):
    tops = [50, 340, 630]
    bots = [192, 488]
    c = [diag(tops[0], XH, bots[0], -6, S * 0.95), diag(tops[1], XH, bots[0] + 14, -6, THIN),
         diag(tops[1] + 6, XH, bots[1], -6, S * 0.95), diag(tops[2], XH, bots[1] + 14, -6, THIN)]
    for i, xt in enumerate(tops):
        c += slab(xt - 40, xt + 40, XH, SER_E * 0.7, SER_E * 0.7, up=False, brk=False)
    return G(c, "dg", "dg")


def lc_x(k):
    W = 440
    c = [diag(56, XH, W - 56, 0, S * 0.98), diag(W - 56, XH, 56, 0, THIN)]
    for xc in (56, W - 56):
        c += slab(xc - 40, xc + 40, XH, 34, 34, up=False, brk=False)
        c += slab(xc - 40, xc + 40, 0, 34, 34, brk=False)
    return G(c, "dg", "dg")


def lc_y(k):
    W = 452
    A, B = (W - 52, XH), (W / 2 - 64, DSC + 70)
    xb = A[0] + (0 - A[1]) * (B[0] - A[0]) / (B[1] - A[1])
    c = [diag(52, XH, xb - 12, 0, S * 0.98), diag(A[0], XH, B[0], B[1], THIN)]
    c += nib(spline([(B[0] + 2, B[1] + 10), (B[0] - 18, DSC + 24), (B[0] - 80, DSC + H_LC / 2 - OVS + 6), (B[0] - 150, DSC + 40)]), L=L_LC * 0.75)
    c += [dot(B[0] - 150, DSC + 52, 40)]
    c += slab(52 - 50, 52 + 50, XH, 40, 40, up=False, brk=False)
    c += slab(A[0] - 26, A[0] + 26, XH, 40, 40, up=False, brk=False)
    return G(c, "dg", "dg")


def lc_z(k):
    W = 392
    c = [rect(28, XH - HAIR, W - 24, XH), rect(10, 0, W, HAIR + 4)]
    c.append(diag(W - 62, XH - HAIR, 62, HAIR + 4, S * 0.98))
    c.append(rect(28, XH - 118, 60, XH))
    c.append(rect(W - 32, 0, W, 120))
    return G(c, "dg", "dg")


# ---------------------------------------------------------------- capitals


def cap_stem(x0, top=True, bottom=True, el=CSER_E, er=CSER_E, tel=None, ter=None, bel=None, ber=None, y0=0, y1=CAP):
    c = [rect(x0, y0, x0 + CS, y1)]
    if top:
        c += slab(x0, x0 + CS, y1, el if tel is None else tel, er if ter is None else ter, up=False)
    if bottom:
        c += slab(x0, x0 + CS, y0, el if bel is None else bel, er if ber is None else ber)
    return c


def beak(xe, y, down=True, length=130):
    s = -1 if down else 1
    return poly([(xe - 46, y), (xe - 6, y + s * length), (xe, y + s * length), (xe, y)])


def dbowl(x_start, y_top, y_bot, x_right, flat=0.42):
    """Centreline of a capital bowl: flat top from the stem, a half ellipse, flat bottom."""
    cy = (y_top + y_bot) / 2
    ry = (y_top - y_bot) / 2
    xs2 = x_start + (x_right - x_start) * flat
    rx = x_right - xs2
    pts = [(x_start, y_top), (xs2, y_top)] + earc(xs2, cy, rx, ry, 90, -90)[1:] + [(x_start, y_bot)]
    return pts


def uc_H(k):
    W = 640
    c = cap_stem(0) + cap_stem(W - CS)
    c.append(rect(CS, 330, W - CS, 330 + CHAIR))
    return G(c, "Cst", "Cst")


def uc_I(k):
    return G(cap_stem(0), "Cst", "Cst")


def uc_E(k):
    W = 520
    c = cap_stem(0, ter=0, ber=0)
    c.append(rect(CS, CAP - CHAIR, W, CAP))
    c.append(beak(W, CAP - CHAIR, down=True, length=110))
    c.append(rect(CS, 340 - CHAIR / 2, W - 60, 340 + CHAIR / 2))
    c.append(rect(W - 60 - 30, 340 - 66, W - 60, 340 + 66))
    c.append(rect(CS, 0, W + 16, CHAIR))
    c.append(beak(W + 16, CHAIR, down=False, length=140))
    return G(c, "Cst", "Cop")


def uc_F(k):
    W = 500
    c = cap_stem(0, ter=0)
    c.append(rect(CS, CAP - CHAIR, W, CAP))
    c.append(beak(W, CAP - CHAIR, down=True, length=110))
    c.append(rect(CS, 330 - CHAIR / 2, W - 70, 330 + CHAIR / 2))
    c.append(rect(W - 70 - 30, 330 - 66, W - 70, 330 + 66))
    return G(c, "Cst", "Cop")


def uc_L(k):
    W = 520
    c = cap_stem(0, ber=0)
    c.append(rect(CS, 0, W, CHAIR))
    c.append(beak(W, CHAIR, down=False, length=150))
    return G(c, "Cst", "Cop")


def uc_T(k):
    W = 600
    xs = (W - CS) / 2
    c = cap_stem(xs, top=False)
    c.append(rect(0, CAP - CHAIR, W, CAP))
    c.append(beak(W, CAP - CHAIR, down=True, length=120))
    c += mirror_x([beak(W, CAP - CHAIR, down=True, length=120)], W / 2)
    return G(c, "Cop", "Cop")


def uc_D(k):
    W = 660
    c = cap_stem(0, ter=0, ber=0)
    c += nib(dbowl(CS / 2, CAP - H_UC / 2, H_UC / 2, W - V_UC / 2, flat=0.30), L=L_UC)
    return G(c, "Cst", "Crd")


def uc_B(k):
    W = 566
    mid = CAP * 0.54
    c = cap_stem(0, ter=0, ber=0)
    c += nib(dbowl(CS / 2, CAP - H_UC / 2, mid, W - 56 - V_UC / 2, flat=0.45), L=L_UC)
    c += nib(dbowl(CS / 2, mid, H_UC / 2, W - V_UC / 2, flat=0.42), L=L_UC)
    return G(c, "Cst", "Crd")


def uc_P(k):
    W = 560
    c = cap_stem(0, ter=0)
    c += nib(dbowl(CS / 2, CAP - H_UC / 2, CAP * 0.42, W - V_UC / 2, flat=0.42), L=L_UC)
    return G(c, "Cst", "Crd")


def uc_R(k):
    W = 600
    c = cap_stem(0, ter=0)
    c += nib(dbowl(CS / 2, CAP - H_UC / 2, CAP * 0.46, W - 36 - V_UC / 2, flat=0.42), L=L_UC)
    c.append(diag(W * 0.5, CAP * 0.46, W - 28, 0, CS * 0.95))
    c += slab(W - 70, W + 10, 0, 0, 30, brk=False)
    return G(c, "Cst", "Cdg")


def uc_C(k, G_=False):
    W = 620
    cx = W / 2 + 6
    rx, ry = W / 2 - V_UC / 2, CAP / 2 + OVS - H_UC / 2
    a1 = 330 if G_ else 320
    c = nib(earc(cx, CAP / 2, rx, ry, 40, a1), L=L_UC)
    # Terminals: a short vertical serif at the top end, cut flat on the outside.
    xt, yt = cx + rx * math.cos(math.radians(40)), CAP / 2 + ry * math.sin(math.radians(40))
    return c, W, cx, rx


def uc_Cg(k):
    c, W, cx, rx = uc_C(k)
    return G(c, "Crd", "Cop")


def uc_G(k):
    c, W, cx, rx = uc_C(k, G_=True)
    xs = cx + rx - CS / 2 - 4
    c.append(rect(xs, 40, xs + CS, 290))
    c += slab(xs, xs + CS, 290, 70, 22, up=False)
    return G(c, "Crd", "Cst")


def uc_O(k):
    W = 700
    rx, ry = W / 2 - V_UC / 2, CAP / 2 + OVS - H_UC / 2
    return G(nib(earc(W / 2, CAP / 2, rx, ry, 0, 362), L=L_UC), "Crd", "Crd")


def uc_Q(k):
    W = 700
    rx, ry = W / 2 - V_UC / 2, CAP / 2 + OVS - H_UC / 2
    c = nib(earc(W / 2, CAP / 2, rx, ry, 0, 362), L=L_UC)
    c += nib(spline([(W * 0.44, 20), (W * 0.58, -60), (W * 0.78, -130), (W * 0.98, -150)]), L=L_UC * 0.9)
    return G(c, "Crd", "Crd")


def uc_S(k):
    W = 500
    yt, yb = CAP + OVS - H_UC / 2, -OVS + H_UC / 2
    c = nib(spline([(W - 66, CAP - 120), (W - 84, CAP - 42), (W * 0.48, yt), (V_UC / 2 + 24, CAP - 80), (V_UC / 2 + 6, CAP - 190), (W * 0.32, CAP * 0.6), (W * 0.68, CAP * 0.42), (W - V_UC / 2 - 4, CAP * 0.21), (W - V_UC / 2 - 24, 60), (W * 0.48, yb), (V_UC / 2 + 6, 50), (V_UC / 2 - 4, 140)]), L=L_UC)
    return G(c, "Crd", "Crd")


def uc_J(k):
    c = cap_stem(0, bottom=False, y0=-40)
    c += nib(spline([(CS / 2, 40), (CS / 2 - 2, -60), (CS / 2 - 60, -150 + H_UC / 2), (CS / 2 - 150, -150 + H_UC / 2 + 4), (CS / 2 - 200, -110)]), L=L_UC)
    c += [dot(CS / 2 - 188, -106, 46)]
    return G(c, "Cdg", "Cst")


def uc_K(k):
    W = 640
    c = cap_stem(0, ter=CSER_E * 0.6, ber=CSER_E * 0.6)
    ax = W - 40
    c.append(diag(CS - 10, 220, ax - 20, CAP, CTHIN))
    c += slab(ax - 50, ax + 10, CAP, 30, 40, up=False, brk=False)
    c.append(diag(CS + 150, 400, W - 26, 0, CS * 0.98))
    c += slab(W - 80, W + 20, 0, 0, 30, brk=False)
    return G(c, "Cst", "Cdg")


def uc_M(k):
    W = 790
    tl = 46
    c = [rect(0, 0, tl, CAP)]
    c += slab(0, tl, 0, CSER_E, CSER_E)
    c.append(diag(tl / 2 + 42, CAP, W / 2, -4, CS * 0.98))
    c.append(diag(W / 2 + 6, -4, W - CS / 2, CAP, CTHIN))
    c += slab(-CSER_E + 10, tl + 80, CAP, 0, 0, up=False, brk=False)
    c += cap_stem(W - CS, tel=30)
    return G(c, "Cst", "Cst")


def uc_N(k):
    W = 660
    tl = 46
    c = [rect(0, 0, tl, CAP)] + slab(0, tl, 0, CSER_E, CSER_E)
    c += slab(-CSER_E + 6, tl + 70, CAP, 0, 0, up=False, brk=False)
    c.append(diag(tl / 2 + 40, CAP, W - tl / 2 - 40, -4, CS * 0.98))
    c += [rect(W - tl, 0, W, CAP)] + slab(W - tl, W, CAP, CSER_E, CSER_E, up=False)
    return G(c, "Cst", "Cst")


def uc_U(k):
    W = 640
    c = cap_stem(0, bottom=False, y0=330) + cap_stem(W - CS, bottom=False, y0=330)
    c += nib(spline([(CS / 2, 420), (CS / 2, 300), (CS / 2 + 10, 150), (W * 0.48, hthick(nib_len(CS)) / 2 - OVS), (W - CS / 2 - 10, 150), (W - CS / 2, 300), (W - CS / 2, 420)]), L=nib_len(CS))
    return G(c, "Cst", "Cst")


def uc_V(k, W=660):
    c = [diag(56, CAP, W / 2 - 14, -8, CS * 0.98), diag(W - 56, CAP, W / 2 + 10, -8, CTHIN)]
    c += slab(56 - 46, 56 + 46, CAP, 48, 48, up=False, brk=False)
    c += slab(W - 56 - 24, W - 56 + 24, CAP, 48, 48, up=False, brk=False)
    return G(c, "Cdg", "Cdg")


def uc_W(k):
    tops = [52, 470, 900]
    bots = [258, 690]
    c = [diag(tops[0], CAP, bots[0], -8, CS * 0.96), diag(tops[1], CAP, bots[0] + 16, -8, CTHIN),
         diag(tops[1] + 4, CAP, bots[1], -8, CS * 0.96), diag(tops[2], CAP, bots[1] + 16, -8, CTHIN)]
    for xt in tops:
        c += slab(xt - 40, xt + 40, CAP, 44, 44, up=False, brk=False)
    return G(c, "Cdg", "Cdg")


def uc_X(k):
    W = 640
    c = [diag(60, CAP, W - 60, 0, CS * 0.98), diag(W - 60, CAP, 60, 0, CTHIN)]
    for xc in (60, W - 60):
        c += slab(xc - 46, xc + 46, CAP, 40, 40, up=False, brk=False)
        c += slab(xc - 46, xc + 46, 0, 40, 40, brk=False)
    return G(c, "Cdg", "Cdg")


def uc_Y(k):
    W = 630
    xs = (W - CS) / 2
    c = cap_stem(xs, top=False, y1=320)
    c += [diag(58, CAP, W / 2 - 8, 300, CS * 0.98), diag(W - 58, CAP, W / 2 + 8, 300, CTHIN)]
    c += slab(58 - 46, 58 + 46, CAP, 44, 44, up=False, brk=False)
    c += slab(W - 58 - 24, W - 58 + 24, CAP, 44, 44, up=False, brk=False)
    return G(c, "Cdg", "Cdg")


def uc_Z(k):
    W = 580
    c = [rect(30, CAP - CHAIR, W - 24, CAP), rect(10, 0, W, CHAIR + 4)]
    c.append(diag(W - 72, CAP - CHAIR, 72, CHAIR + 4, CS * 0.98))
    c.append(beak(30 + 46, CAP - CHAIR, down=True, length=130))
    c.append(beak(W, CHAIR + 4, down=False, length=150))
    return G(c, "Cdg", "Cdg")


def uc_A(k):
    W = 660
    ap = W / 2
    c = [diag(52, 0, ap - 6, CAP + 10, CTHIN), diag(ap + 4, CAP + 10, W - 52, 0, CS * 0.98)]
    c.append(rect(130, 200, W - 130, 200 + CHAIR))
    c += slab(52 - 24, 52 + 24, 0, 48, 48, brk=False)
    c += slab(W - 52 - 46, W - 52 + 46, 0, 48, 48, brk=False)
    return G(c, "Cdg", "Cdg")


# ---------------------------------------------------------------- figures


def fig_zero(k):
    W = 520
    rx, ry = W / 2 - V_UC / 2, FIG / 2 + OVS - H_UC / 2
    return G(nib(earc(W / 2, FIG / 2, rx, ry, 0, 362), L=L_UC * 0.96), "fig", "fig")


def fig_one(k):
    W = 420
    xs = (W - FS_) / 2
    c = [rect(xs, 0, xs + FS_, FIG + 6)] + slab(xs, xs + FS_, 0, 88, 88)
    c.append(diag(xs + 10, FIG + 6 - 20, xs - 120, FIG - 140, 36))
    c.append(rect(xs - 10, FIG - 14, xs + FS_, FIG + 6))
    return G(c, "fig", "fig")


def fig_two(k):
    W = 500
    yt = FIG + OVS - H_UC / 2
    c = nib(spline([(V_UC / 2 + 22, FIG - 150), (W * 0.24, FIG - 40), (W * 0.52, yt), (W - V_UC / 2 - 6, FIG - 175), (W * 0.62, FIG * 0.44), (W * 0.26, 120), (48, 24)]), L=L_UC)
    c += [dot(V_UC / 2 + 22, FIG - 150, 48)]
    c.append(rect(30, 0, W, 48))
    c.append(beak(W, 48, down=False, length=110))
    return G(c, "fig", "fig")


def fig_three(k):
    W = 490
    yt, yb = FIG + OVS - H_UC / 2, -OVS + H_UC / 2
    c = nib(spline([(V_UC / 2 + 12, FIG - 140), (W * 0.3, FIG - 36), (W * 0.52, yt), (W - V_UC / 2 - 40, FIG - 160), (W * 0.52, 372), (W * 0.32, 362)]), L=L_UC)
    c += nib(spline([(W * 0.32, 362), (W * 0.58, 350), (W - V_UC / 2, 190), (W * 0.5, yb), (W * 0.2, 30), (V_UC / 2 - 4, 120)]), L=L_UC)
    c += [dot(V_UC / 2 + 16, FIG - 140, 44), dot(V_UC / 2 + 0, 112, 46)]
    return G(c, "fig", "fig")


def fig_four(k):
    W = 540
    xs = W - 150
    c = [rect(xs, 0, xs + FS_, FIG)] + slab(xs, xs + FS_, 0, 60, 60)
    c.append(diag(xs + 20, FIG - 20, 50, 210, 38))
    c.append(poly([(xs + FS_, FIG), (xs + 20, FIG - 20), (xs + 40, FIG - 70)]))
    c.append(rect(30, 190, W, 236))
    return G(c, "fig", "fig")


def fig_five(k):
    W = 490
    yb = -OVS + H_UC / 2
    c = [rect(110, FIG - 48, W - 30, FIG), rect(106, 360, 150, FIG)]
    c += nib(spline([(126, 380), (W * 0.48, 412), (W - V_UC / 2, 220), (W * 0.48, yb), (W * 0.2, 30), (V_UC / 2 - 4, 120)]), L=L_UC)
    c += [dot(V_UC / 2 + 0, 112, 46)]
    return G(c, "fig", "fig")


def fig_six(k):
    W = 500
    cy, ry = 210, 210 + OVS - H_UC / 2
    rx = W / 2 - V_UC / 2
    c = nib(earc(W / 2, cy, rx, ry, 0, 362), L=L_UC)
    c += nib(spline([(V_UC / 2, 200), (V_UC / 2 + 10, 420), (W * 0.42, FIG - 50), (W - 60, FIG + 6)]), L=L_UC)
    return G(c, "fig", "fig")


def fig_nine(k):
    g = fig_six(k)
    W = 500
    return G(rotate180(g["contours"], W / 2, FIG / 2), "fig", "fig")


def fig_seven(k):
    W = 490
    c = [rect(30, FIG - 48, W, FIG), rect(30, FIG - 130, 64, FIG)]
    c += nib(spline([(W - 20, FIG - 30), (W * 0.62, FIG * 0.5), (W * 0.42, 160), (W * 0.36, 0)]), L=L_UC * 0.95)
    return G(c, "fig", "fig")


def fig_eight(k):
    W = 500
    c = nib(earc(W / 2, FIG * 0.74, W * 0.36 - V_UC / 2 + 10, FIG * 0.26 + OVS - H_UC / 2, 0, 362), L=L_UC * 0.92)
    c += nib(earc(W / 2, FIG * 0.27, W / 2 - V_UC / 2, FIG * 0.27 + OVS - H_UC / 2, 0, 362), L=L_UC)
    return G(c, "fig", "fig")


# ---------------------------------------------------------------- punctuation

DOT_R = 50


def p_period(k):
    return G([dot(0, DOT_R - 4, DOT_R)], "p", "p")


def _comma(y=0):
    c = [dot(0, DOT_R - 4 + y, DOT_R)]
    c += nib(spline([(14, 40 + y), (20, -20 + y), (-4, -90 + y), (-44, -140 + y)]), L=58)
    return c


def p_comma(k):
    return G(_comma(), "p", "p")


def p_colon(k):
    return G([dot(0, DOT_R - 4, DOT_R), dot(0, XH - DOT_R, DOT_R)], "p", "p")


def p_semicolon(k):
    return G(_comma() + [dot(0, XH - DOT_R, DOT_R)], "p", "p")


def p_exclam(k):
    c = [poly([(-40, CAP), (40, CAP), (14, 200), (-14, 200)]), dot(0, DOT_R - 4, DOT_R)]
    return G(c, "p", "p")


def p_question(k):
    W = 400
    yt = CAP + OVS - H_UC / 2
    c = nib(spline([(V_UC / 2 + 4, CAP - 150), (W * 0.24, CAP - 30), (W * 0.5, yt), (W - V_UC / 2, CAP - 170), (W * 0.6, 340), (W * 0.48, 280), (W * 0.48, 200)]), L=L_UC * 0.9)
    c += [dot(V_UC / 2 + 4, CAP - 150, 46), dot(W * 0.48, DOT_R - 4, DOT_R)]
    return G(c, "p", "p")


def p_quotesingle(k):
    return G([poly([(-36, CAP + 30), (36, CAP + 30), (14, CAP - 210), (-14, CAP - 210)])], "p", "p")


def p_quotedbl(k):
    c = [poly([(-36, CAP + 30), (36, CAP + 30), (14, CAP - 210), (-14, CAP - 210)])]
    c += shift(c, 140)
    return G(c, "p", "p")


def p_quoteright(k):
    return G(shift(_comma(), 0, CAP - 76), "p", "p")


def p_quoteleft(k):
    # The comma turned upside down about its own middle, then raised to the
    # height of the right quote.
    c = rotate180(_comma(), 0, (DOT_R - 4 - 140) / 2)
    return G(shift(c, 0, CAP - 40), "p", "p")


def p_quotedblright(k):
    c = shift(_comma(), 0, CAP - 76)
    return G(c + shift(c, 150), "p", "p")


def p_quotedblleft(k):
    c = p_quoteleft(k)["contours"]
    return G(c + shift(c, 150), "p", "p")


def p_hyphen(k):
    return G([rect(0, 232, 250, 232 + 46)], "p", "p")


def p_endash(k):
    return G([rect(0, 236, 500, 236 + 40)], "none", "none")


def p_emdash(k):
    return G([rect(0, 236, 1000, 236 + 40)], "none", "none")


def p_parenleft(k):
    c = nib(spline([(196, ASC + 50), (80, 560), (40, 260), (80, -40), (196, DSC - 10)]), L=nib_len(78))
    return G(c, "p", "op")


def p_parenright(k):
    return G(mirror_x(p_parenleft(k)["contours"], 120), "op", "p")


def p_bracketleft(k):
    c = [rect(0, DSC - 10, 70, ASC + 40), rect(0, ASC + 40 - 40, 190, ASC + 40), rect(0, DSC - 10, 190, DSC + 30)]
    return G(c, "st", "op")


def p_bracketright(k):
    return G(mirror_x(p_bracketleft(k)["contours"], 95), "op", "st")


def p_braceleft(k):
    c = nib(spline([(230, ASC + 40), (140, ASC + 10), (120, 520), (110, 330), (20, 270)]), L=nib_len(70))
    c += nib(spline([(20, 270), (110, 210), (120, 20), (140, DSC + 20), (230, DSC - 10)]), L=nib_len(70))
    return G(c, "p", "op")


def p_braceright(k):
    return G(mirror_x(p_braceleft(k)["contours"], 125), "op", "p")


def p_slash(k):
    return G([diag(320, ASC + 30, 0, DSC + 40, 50)], "dg", "dg")


def p_backslash(k):
    return G([diag(0, ASC + 30, 320, DSC + 40, 50)], "dg", "dg")


def p_bar(k):
    return G([rect(0, DSC - 20, 60, ASC + 60)], "p", "p")


def p_underscore(k):
    return G([rect(0, -170, 500, -128)], "none", "none")


def _petal(cx, cy, ang):
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    vx, vy = -uy, ux
    pts = [(cx + vx * 10, cy + vy * 10), (cx + ux * 150 + vx * 30, cy + uy * 150 + vy * 30), (cx + ux * 160, cy + uy * 160), (cx + ux * 150 - vx * 30, cy + uy * 150 - vy * 30), (cx - vx * 10, cy - vy * 10)]
    return poly(pts)


def p_asterisk(k):
    return G([_petal(0, CAP - 160, 90 + 72 * i) for i in range(5)], "p", "p")


MATH_Y = 300


def p_plus(k):
    W = 520
    return G([rect(0, MATH_Y - 22, W, MATH_Y + 22), rect(W / 2 - 22, MATH_Y - 240, W / 2 + 22, MATH_Y + 240)], "p", "p")


def p_equal(k):
    W = 520
    return G([rect(0, MATH_Y + 70, W, MATH_Y + 112), rect(0, MATH_Y - 112, W, MATH_Y - 70)], "p", "p")


def p_less(k):
    W = 480
    return G([diag(W, MATH_Y + 230, 20, MATH_Y, 40), diag(20, MATH_Y, W, MATH_Y - 230, 40), dot(20, MATH_Y, 21)], "p", "p")


def p_greater(k):
    return G(mirror_x(p_less(k)["contours"], 250), "p", "p")


def p_asciitilde(k):
    c = nib(spline([(0, MATH_Y - 30), (80, MATH_Y + 40), (230, MATH_Y - 20), (400, MATH_Y - 50), (480, MATH_Y + 30)]), L=56, angle=70)
    return G(c, "p", "p")


def p_asciicircum(k):
    return G([diag(0, XH + 60, 200, CAP + 20, 44), diag(200, CAP + 20, 400, XH + 60, 44)], "p", "p")


def p_grave(k):
    return G([diag(0, XH + 230, 120, XH + 100, 50)], "p", "p")


def p_numbersign(k):
    W = 560
    c = [diag(180, CAP - 20, 110, 0, 44), diag(410, CAP - 20, 340, 0, 44)]
    c += [rect(20, 410, W, 452), rect(0, 200, W - 20, 242)]
    return G(c, "p", "p")


def p_dollar(k):
    g = uc_S(k)
    W = 500
    c = tx(g["contours"], lambda x, y: (x * 0.9 + 20, y * 0.92 + 20))
    c.append(rect(W / 2 - 18, -80, W / 2 + 18, CAP + 90))
    return G(c, "fig", "fig")


def p_percent(k):
    c = nib(earc(140, 520, 110, 150, 0, 362), L=nib_len(60))
    c += nib(earc(560, 150, 110, 150, 0, 362), L=nib_len(60))
    c.append(diag(600, CAP, 100, 0, 44))
    return G(c, "p", "p")


def p_ampersand(k):
    W = 680
    c = nib(spline([(W - 10, -2), (W * 0.62, 150), (W * 0.36, 430), (W * 0.28, CAP - 120), (W * 0.42, CAP + OVS - H_UC / 2), (W * 0.56, CAP - 110), (W * 0.46, 470), (W * 0.18, 300), (V_UC / 2, 140), (W * 0.32, -OVS + H_UC / 2), (W * 0.62, 50), (W * 0.82, 230), (W * 0.86, 330)]), L=L_UC)
    c.append(rect(W * 0.86 - 70, 330, W * 0.86 + 60, 330 + 36))
    return G(c, "Crd", "Cdg")


def p_at(k):
    W = 820
    cx, cy = W / 2, 250
    L = nib_len(64)
    c = nib(earc(cx - 20, cy, 120, 150, 0, 362), L=L)
    c.append(rect(cx + 100 - 30, 110, cx + 100 + 30, 410))
    c += nib(spline([(cx + 100, 130), (cx + 150, 100), (cx + 260, 140), (W - 40, 330)] + earc(cx, 280, W / 2 - 40, 380, 5, 300)[1:]), L=L)
    return G(c, "Crd", "Crd")


def p_ellipsis(k):
    return G([dot(0, DOT_R - 4, DOT_R), dot(250, DOT_R - 4, DOT_R), dot(500, DOT_R - 4, DOT_R)], "p", "p")


# ---------------------------------------------------------------- tables

LOWER = {ch: globals()[f"lc_{ch}"] for ch in "abcdefghijklmnopqrstuvwxyz"}
UPPER = {ch: globals()[f"uc_{ch}"] for ch in "ABDEFGHIJKLMNOPQRSTUVWXYZ"}
UPPER["C"] = uc_Cg

FIGS = {"zero": fig_zero, "one": fig_one, "two": fig_two, "three": fig_three, "four": fig_four, "five": fig_five,
        "six": fig_six, "seven": fig_seven, "eight": fig_eight, "nine": fig_nine}

PUNCT = {
    "period": (".", p_period), "comma": (",", p_comma), "colon": (":", p_colon), "semicolon": (";", p_semicolon),
    "exclam": ("!", p_exclam), "question": ("?", p_question), "quotesingle": ("'", p_quotesingle),
    "quotedbl": ('"', p_quotedbl), "hyphen": ("-", p_hyphen), "parenleft": ("(", p_parenleft),
    "parenright": (")", p_parenright), "bracketleft": ("[", p_bracketleft), "bracketright": ("]", p_bracketright),
    "braceleft": ("{", p_braceleft), "braceright": ("}", p_braceright), "slash": ("/", p_slash),
    "backslash": ("\\", p_backslash), "bar": ("|", p_bar), "underscore": ("_", p_underscore),
    "asterisk": ("*", p_asterisk), "plus": ("+", p_plus), "equal": ("=", p_equal), "less": ("<", p_less),
    "greater": (">", p_greater), "asciitilde": ("~", p_asciitilde), "asciicircum": ("^", p_asciicircum),
    "grave": ("`", p_grave), "numbersign": ("#", p_numbersign), "dollar": ("$", p_dollar),
    "percent": ("%", p_percent), "ampersand": ("&", p_ampersand), "at": ("@", p_at),
    "endash": ("–", p_endash), "emdash": ("—", p_emdash), "quoteleft": ("‘", p_quoteleft),
    "quoteright": ("’", p_quoteright), "quotedblleft": ("“", p_quotedblleft),
    "quotedblright": ("”", p_quotedblright), "ellipsis": ("…", p_ellipsis),
}

FIG_CHARS = dict(zip(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"], "0123456789"))

# Kerning pairs: [left, right, value in font units]. Negative pulls the pair closer.
KERNING = [
    ("A", "V", -70), ("A", "W", -60), ("A", "Y", -70), ("A", "T", -50), ("A", "v", -36), ("A", "w", -30), ("A", "y", -36),
    ("V", "A", -70), ("W", "A", -60), ("Y", "A", -70), ("T", "A", -50),
    ("L", "T", -70), ("L", "V", -70), ("L", "W", -56), ("L", "Y", -70), ("L", "quoteright", -80),
    ("T", "a", -60), ("T", "c", -60), ("T", "e", -60), ("T", "o", -60), ("T", "r", -40), ("T", "u", -40), ("T", "y", -40),
    ("T", "period", -70), ("T", "comma", -70), ("T", "hyphen", -50),
    ("V", "a", -46), ("V", "e", -46), ("V", "o", -46), ("V", "period", -80), ("V", "comma", -80),
    ("W", "a", -36), ("W", "e", -36), ("W", "o", -36), ("W", "period", -60), ("W", "comma", -60),
    ("Y", "a", -60), ("Y", "e", -60), ("Y", "o", -60), ("Y", "period", -80), ("Y", "comma", -80),
    ("P", "A", -50), ("P", "period", -90), ("P", "comma", -90), ("F", "A", -40), ("F", "period", -70), ("F", "comma", -70),
    ("R", "V", -30), ("R", "T", -20), ("R", "Y", -30),
    ("v", "period", -50), ("v", "comma", -50), ("w", "period", -40), ("w", "comma", -40), ("y", "period", -50), ("y", "comma", -50),
    ("r", "period", -50), ("r", "comma", -50), ("f", "quoteright", 40), ("f", "f", -10),
    ("quoteleft", "A", -60), ("quotedblleft", "A", -60), ("o", "v", -12), ("v", "o", -12), ("o", "y", -12), ("y", "o", -12),
    ("k", "o", -14), ("k", "e", -14), ("x", "o", -10),
]


def build_glyph(fn, k, xscale, angle):
    g = fn(k)
    raw = g["contours"]
    if xscale != 1.0:
        raw = tx(raw, lambda x, y: (x * xscale, y))
    merged = union(raw)
    xs = [p[0] for c in merged for p in c]
    if not xs:
        raise ValueError(f"{fn.__name__} drew nothing")
    xmin, xmax = min(xs), max(xs)
    lsb, rsb = SB[g["left"]], SB[g["right"]]
    if g["left"] == "none":
        lsb = 0
    dx = lsb - xmin
    slant = math.tan(math.radians(-angle))
    shaped = [[(x + dx + (y - XH / 2) * slant, y, o) for x, y, o in c] for c in merged]
    contours = [clean(smooth(c)) for c in shaped]
    contours = [c for c in contours if len(c) >= 3]
    advance = round(lsb + (xmax - xmin) + rsb)
    return contours, advance


def draw_notdef():
    w = 420
    return {"unicode": None, "advance": w + 80, "contours": [
        [[40, 0, True], [40, CAP, True], [40 + w, CAP, True], [40 + w, 0, True]],
        [[40 + 50, 50, True], [40 + w - 50, 50, True], [40 + w - 50, CAP - 50, True], [40 + 50, CAP - 50, True]],
    ]}


def all_glyph_fns():
    out = {}
    for ch, fn in LOWER.items():
        out[ch] = (ch, fn)
    for ch, fn in UPPER.items():
        out[ch] = (ch, fn)
    for name, fn in FIGS.items():
        out[name] = (FIG_CHARS[name], fn)
    for name, (ch, fn) in PUNCT.items():
        out[name] = (ch, fn)
    return out


def make_font(style, out=BUILD):
    if style not in STYLES:
        raise ValueError(f"unknown style {style!r}; {FAMILY} has {sorted(STYLES)}")
    st = STYLES[style]
    k = K(style)
    glyphs = {".notdef": draw_notdef(), "space": {"unicode": 32, "advance": SPACE, "contours": []}}
    for name, (ch, fn) in all_glyph_fns().items():
        contours, adv = build_glyph(fn, k, st["XSCALE"], st["ANGLE"])
        glyphs[name] = {"unicode": ord(ch), "advance": adv, "contours": contours}
    if st["ITALIC"]:
        glyphs["space"]["advance"] = round(SPACE * st["XSCALE"])
    kern = [[a, b, round(v * st["XSCALE"])] for a, b, v in KERNING]
    source = {
        "family": FAMILY, "style": style, "unitsPerEm": UNITS_PER_EM, "ascender": ASCENDER, "descender": DESCENDER,
        "weight": st["WEIGHT"], "italicAngle": st["ANGLE"], "fsType": FS_TYPE, "copyright": COPYRIGHT,
        "license": LICENSE, "version": VERSION, "glyphs": glyphs, "kerning": kern,
    }
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{FAMILY.replace(' ', '')}-{style.replace(' ', '')}.json"
    path.write_text(json.dumps(source, indent=0))
    return path


if __name__ == "__main__":
    for name in sys.argv[1:] or STYLES:
        print(make_font(name))
