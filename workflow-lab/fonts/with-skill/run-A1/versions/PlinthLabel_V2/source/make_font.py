"""Generator for Plinth Label, a bold geometric display face for a small label printer.

It draws the capital letters A-Z, the digits 0-9 and the space, in one style (Bold).
Every glyph is a function of the shared parameters below: one vertical stem width,
one horizontal bar width, one diagonal stroke width, the cap height and the
overshoot. Round letters are built from ellipses (O is close to a circle), straight
letters from rectangles and parallel-edged diagonals. Figures are tabular: every
digit has the same advance, so numbers line up on labels.

Every glyph is drawn as overlap-free outlines: strokes that meet are one contour,
and a counter is a hole drawn the other way round. The orientation of each contour
is set by its signed area, so outer contours are clockwise and holes
counter-clockwise.

It needs only the Python standard library. From the delivery folder:

    uv run --no-project --isolated python -I source/make_font.py

writes source/build/PlinthLabel-Bold.json. Compile that with the skill's
compile_font.py. Never edit the JSON by hand; change a parameter here and run this
again.
"""

import json
import math
import sys
from pathlib import Path

FAMILY = "Plinth Label"
# Licence, copyright, embedding permission and version are the user's decisions.
# The user could not be reached in this run, so these are the skill's placeholder
# defaults, which say that no decision was made. See SPEC.md and PROVENANCE.md.
COPYRIGHT = "No copyright holder named by the user; see PROVENANCE.md"
LICENSE = "No licence chosen by the user; see PROVENANCE.md"
FS_TYPE = 2  # restricted licence embedding: the default when no user has chosen
VERSION = "1.000"

UNITS_PER_EM = 1000
ASCENDER = 800
DESCENDER = -200
CAP_HEIGHT = 700
OVERSHOOT = 12  # round shapes pass the flat lines by this much

STYLES = {"Bold": {"WEIGHT": 700}}

# Stroke weights, shared by every glyph.
STEM = 150  # vertical strokes
BAR = 128  # horizontal strokes: a little thinner than the stem so they look even
DIAG = 140  # perpendicular width of a diagonal stroke
TIP = 50  # flat at the point of A, V, W

# Spacing.
SB_STRAIGHT = 60  # beside a vertical stem
SB_ROUND = 40  # beside a round side
SB_DIAG = 18  # beside a diagonal or an open side
SPACE = 260
FIGURE_ADVANCE = 600  # tabular figures
FIGURE_INK = 520  # width of the box every figure is drawn in

CHARACTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 "

KERNING = [
    ("A", "V", -70), ("V", "A", -70), ("A", "W", -50), ("W", "A", -50),
    ("A", "Y", -70), ("Y", "A", -70), ("A", "T", -60), ("T", "A", -60),
    ("L", "T", -90), ("L", "V", -80), ("L", "Y", -90), ("L", "W", -60),
    ("F", "A", -50), ("P", "A", -50), ("T", "O", -20), ("O", "T", -20),
    ("V", "O", -20), ("O", "V", -20), ("Y", "O", -30), ("O", "Y", -30),
    ("A", "O", -20), ("O", "A", -20), ("A", "C", -20), ("A", "G", -20),
    ("A", "Q", -20), ("K", "O", -25), ("X", "O", -20), ("L", "O", -20),
]

HERE = Path(__file__).resolve().parent
BUILD = HERE / "build"

# ---------------------------------------------------------------- geometry


def cos(d):
    return math.cos(math.radians(d))


def sin(d):
    return math.sin(math.radians(d))


def on(x, y):
    return [round(x), round(y), True]


def off(x, y):
    return [round(x), round(y), False]


def arc(cx, cy, rx, ry, a0, a1):
    """An elliptical arc from angle a0 to a1 (degrees, either direction), both ends included.

    Each piece spans at most 45 degrees and is one quadratic curve whose control
    point sits on the bisecting angle, pushed out by 1/cos(half the span), so the
    curve is tangent to the ellipse at both ends.
    """
    n = max(1, math.ceil(abs(a1 - a0) / 45 - 1e-9))
    step = (a1 - a0) / n
    push = 1 / cos(step / 2)
    pts = []
    for i in range(n):
        t = a0 + step * i
        pts.append(on(cx + rx * cos(t), cy + ry * sin(t)))
        m = t + step / 2
        pts.append(off(cx + rx * push * cos(m), cy + ry * push * sin(m)))
    pts.append(on(cx + rx * cos(a1), cy + ry * sin(a1)))
    return pts


def ellipse(cx, cy, rx, ry):
    return arc(cx, cy, rx, ry, 0, 360)[:-1]


def x_at(line, y):
    (x0, y0), (x1, y1) = line
    return x0 + (y - y0) * (x1 - x0) / (y1 - y0)


def y_at(line, x):
    (x0, y0), (x1, y1) = line
    return y0 + (x - x0) * (y1 - y0) / (x1 - x0)


def meet(a, b):
    (x1, y1), (x2, y2) = a
    (x3, y3), (x4, y4) = b
    d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / d
    return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))


def shift(line, dx):
    (x0, y0), (x1, y1) = line
    return ((x0 + dx, y0), (x1 + dx, y1))


def hwidth(dx, dy, t=DIAG):
    """Horizontal width that gives a stroke spanning dx by dy a perpendicular width t."""
    return t * math.hypot(dx, dy) / abs(dy)


def solve(f, lo, hi, n=80):
    """Bisection: a root of f between lo and hi, where f changes sign."""
    flo = f(lo)
    if (flo > 0) == (f(hi) > 0):
        raise ValueError(f"no sign change between {lo} and {hi}")
    for _ in range(n):
        mid = (lo + hi) / 2
        fm = f(mid)
        if (fm > 0) == (flo > 0):
            lo, flo = mid, fm
        else:
            hi = mid
    return (lo + hi) / 2


def ellipse_angle(cx, cy, rx, ry, x, y):
    return math.degrees(math.atan2((y - cy) / ry, (x - cx) / rx))


def line_exits_ellipse(cx, cy, rx, ry, p, d):
    """The angle where the line p + s*d (s > 0 direction) leaves the ellipse."""
    px, py = (p[0] - cx) / rx, (p[1] - cy) / ry
    dx, dy = d[0] / rx, d[1] / ry
    a = dx * dx + dy * dy
    b = 2 * (px * dx + py * dy)
    c = px * px + py * py - 1
    s = (-b + math.sqrt(b * b - 4 * a * c)) / (2 * a)
    return ellipse_angle(cx, cy, rx, ry, p[0] + s * d[0], p[1] + s * d[1])


def poly(points):
    return [on(x, y) for x, y in points]


def area(contour):
    s = 0
    for i, (x0, y0, _) in enumerate(contour):
        x1, y1, _ = contour[(i + 1) % len(contour)]
        s += x0 * y1 - x1 * y0
    return s / 2


def clean(contour):
    out = []
    for p in contour:
        if not out or p[:2] != out[-1][:2]:
            out.append(p)
    while len(out) > 1 and out[0][:2] == out[-1][:2]:
        out.pop()
    return out


def shape(*contours):
    """Contours given as (points, is_hole); outer ones made clockwise, holes counter-clockwise."""
    result = []
    for points, hole in contours:
        c = clean(points)
        clockwise = area(c) < 0
        if clockwise == hole:
            c = c[::-1]
        result.append(c)
    return result


def outer(p):
    return (p, False)


def hole(p):
    return (p, True)


def glyph(char, width, contours, left, right):
    moved = [[[x + left, y, o] for x, y, o in c] for c in contours]
    return {"unicode": ord(char) if char else None, "advance": round(left + width + right), "contours": moved}


def figure(char, width, contours):
    """A tabular figure: drawn in a box `width` wide, centred in FIGURE_ADVANCE."""
    left = (FIGURE_ADVANCE - width) / 2
    moved = [[[round(x + left), y, o] for x, y, o in c] for c in contours]
    return {"unicode": ord(char), "advance": FIGURE_ADVANCE, "contours": moved}


C = CAP_HEIGHT
CY = CAP_HEIGHT / 2
DX = STEM / 2  # half-stroke offsets of a centreline ellipse
DY = BAR / 2

# ---------------------------------------------------------------- straight letters


def draw_H():
    w = 620
    lo = round((C - BAR) / 2)
    hi = lo + BAR
    return glyph("H", w, shape(outer(poly([
        (0, 0), (0, C), (STEM, C), (STEM, hi), (w - STEM, hi), (w - STEM, C), (w, C),
        (w, 0), (w - STEM, 0), (w - STEM, lo), (STEM, lo), (STEM, 0)]))), SB_STRAIGHT, SB_STRAIGHT)


def draw_I():
    return glyph("I", STEM, shape(outer(poly([(0, 0), (0, C), (STEM, C), (STEM, 0)]))), SB_STRAIGHT, SB_STRAIGHT)


def draw_E():
    top, mid, bot = 470, 430, 480
    lo = round((C - BAR) / 2)
    hi = lo + BAR
    return glyph("E", bot, shape(outer(poly([
        (0, 0), (0, C), (top, C), (top, C - BAR), (STEM, C - BAR), (STEM, hi), (mid, hi), (mid, lo),
        (STEM, lo), (STEM, BAR), (bot, BAR), (bot, 0)]))), SB_STRAIGHT, SB_DIAG + 20)


def draw_F():
    top, mid = 470, 430
    lo = round((C - BAR) / 2) - 10
    hi = lo + BAR
    return glyph("F", top, shape(outer(poly([
        (0, 0), (0, C), (top, C), (top, C - BAR), (STEM, C - BAR), (STEM, hi), (mid, hi), (mid, lo),
        (STEM, lo), (STEM, 0)]))), SB_STRAIGHT, SB_DIAG - 10)


def draw_L():
    w = 450
    return glyph("L", w, shape(outer(poly([(0, 0), (0, C), (STEM, C), (STEM, BAR), (w, BAR), (w, 0)]))),
                 SB_STRAIGHT, SB_DIAG)


def draw_T():
    w = 580
    a = (w - STEM) / 2
    return glyph("T", w, shape(outer(poly([
        (a, 0), (a, C - BAR), (0, C - BAR), (0, C), (w, C), (w, C - BAR), (a + STEM, C - BAR), (a + STEM, 0)]))),
        SB_DIAG, SB_DIAG)


# ---------------------------------------------------------------- diagonal letters


def draw_A():
    w = 700
    hw = hwidth(w / 2, C)
    lout = ((0, 0), (w / 2 - TIP / 2, C))
    rout = ((w, 0), (w / 2 + TIP / 2, C))
    lin, rin = shift(lout, hw), shift(rout, -hw)
    lo = 170
    hi = lo + BAR - 8
    apex = meet(lin, rin)
    assert apex[1] > hi + 80, "A counter is too small"
    body = poly([(0, 0), lout[1], rout[1], (w, 0), (w - hw, 0), (x_at(rin, lo), lo), (x_at(lin, lo), lo), (hw, 0)])
    counter = poly([(x_at(lin, hi), hi), apex, (x_at(rin, hi), hi)])
    return glyph("A", w, shape(outer(body), hole(counter)), SB_DIAG, SB_DIAG)


def draw_V():
    w = 680
    hw = hwidth(w / 2, C)
    lout = ((0, C), (w / 2 - TIP / 2, 0))
    rout = ((w, C), (w / 2 + TIP / 2, 0))
    v = meet(shift(lout, hw), shift(rout, -hw))
    return glyph("V", w, shape(outer(poly([(0, C), (hw, C), v, (w - hw, C), (w, C), rout[1], lout[1]]))),
                 SB_DIAG, SB_DIAG)


def draw_W():
    w = 980
    b1, b2 = w * 0.27, w * 0.73
    hw = hwidth(b1, C)
    s1l = ((0, C), (b1 - TIP / 2, 0))
    s1r = shift(s1l, hw)
    s2l = ((b1 + TIP / 2 - hw, 0), (w / 2 - TIP / 2, C))
    s2r = shift(s2l, hw)
    s4r = ((w, C), (b2 + TIP / 2, 0))
    s4l = shift(s4r, -hw)
    s3r = ((b2 - TIP / 2 + hw, 0), (w / 2 + TIP / 2, C))
    s3l = shift(s3r, -hw)
    p1, p2, p3 = meet(s1r, s2l), meet(s3r, s4l), meet(s2r, s3l)
    assert 0 < p1[1] < C and 0 < p3[1] < C
    return glyph("W", w, shape(outer(poly([
        (0, C), (hw, C), p1, (w / 2 - TIP / 2, C), (w / 2 + TIP / 2, C), p2, (w - hw, C), (w, C),
        (b2 + TIP / 2, 0), (b2 - TIP / 2, 0), p3, (b1 + TIP / 2, 0), (b1 - TIP / 2, 0)]))), SB_DIAG, SB_DIAG)


def draw_M():
    w = 800
    f = 60  # flat at the bottom of the middle vertex
    e1l = ((0, C), (w / 2 - f / 2, 0))
    hw = hwidth(w / 2, C)
    assert hw >= STEM, "M diagonals must start outside the stems"
    e1u = shift(e1l, hw)
    e2l = ((w, C), (w / 2 + f / 2, 0))
    e2u = shift(e2l, -hw)
    v = meet(e1u, e2u)
    return glyph("M", w, shape(outer(poly([
        (0, 0), (0, C), (hw, C), v, (w - hw, C), (w, C), (w, 0), (w - STEM, 0), (w - STEM, y_at(e2l, w - STEM)),
        e2l[1], e1l[1], (STEM, y_at(e1l, STEM)), (STEM, 0)]))), SB_STRAIGHT, SB_STRAIGHT)


def draw_N():
    w = 640
    p = STEM
    for _ in range(20):
        p = hwidth(w - p, C)
    assert p >= STEM
    e1 = ((0, C), (w - p, 0))
    e2 = ((p, C), (w, 0))
    return glyph("N", w, shape(outer(poly([
        (0, 0), (0, C), (p, C), (w - STEM, y_at(e2, w - STEM)), (w - STEM, C), (w, C), (w, 0), (w - p, 0),
        (STEM, y_at(e1, STEM)), (STEM, 0)]))), SB_STRAIGHT, SB_STRAIGHT)


def draw_Z():
    w = 580
    p = 200
    for _ in range(20):
        p = hwidth(w - p, C - 2 * BAR)
    lr = ((w, C - BAR), (p, BAR))
    ll = ((w - p, C - BAR), (0, BAR))
    return glyph("Z", w, shape(outer(poly([
        (0, C), (w, C), lr[0], lr[1], (w, BAR), (w, 0), (0, 0), ll[1], ll[0], (0, C - BAR)]))), SB_DIAG + 12,
        SB_DIAG + 12)


def draw_X():
    w = 660
    hw = hwidth(w, C)
    rise_l, rise_r = ((0, 0), (w - hw, C)), ((hw, 0), (w, C))
    fall_l, fall_r = ((0, C), (w - hw, 0)), ((hw, C), (w, 0))
    return glyph("X", w, shape(outer(poly([
        (0, 0), meet(rise_l, fall_l), (0, C), (hw, C), meet(fall_r, rise_l), (w - hw, C), (w, C),
        meet(rise_r, fall_r), (w, 0), (w - hw, 0), meet(fall_l, rise_r), (hw, 0)]))), SB_DIAG, SB_DIAG)


def draw_Y():
    w = 660
    ym = 300
    hw = hwidth(w / 2, C - ym)
    l1 = ((0, C), (w / 2 - STEM / 2, ym))
    r1 = ((w, C), (w / 2 + STEM / 2, ym))
    v = meet(shift(l1, hw), shift(r1, -hw))
    assert v[1] > ym
    return glyph("Y", w, shape(outer(poly([
        (0, C), (hw, C), v, (w - hw, C), (w, C), r1[1], (w / 2 + STEM / 2, 0), (w / 2 - STEM / 2, 0), l1[1]]))),
        SB_DIAG, SB_DIAG)


def draw_K():
    w = 630
    ya = 300
    hwa = hwidth(w - STEM, C - ya)
    a1 = ((STEM, ya), (w - hwa, C))
    a2 = shift(a1, hwa)
    yb = y_at(a2, STEM)
    hwl = hwidth(w * 0.5, C * 0.55)
    # The leg's upper edge runs from the bottom right corner to a point part way up the arm.
    jx = STEM + 0.36 * (w - STEM)
    j = (jx, y_at(a2, jx))
    g1 = ((w, 0), j)
    g2 = shift(g1, -hwl)
    yl = y_at(g2, STEM)
    assert yl >= yb and yl < C
    return glyph("K", w, shape(outer(poly([
        (0, 0), (0, C), (STEM, C), (STEM, ya), a1[1], (w, C), j, (w, 0), (w - hwl, 0), (STEM, yl), (STEM, 0)]))),
        SB_STRAIGHT, SB_DIAG)


# ---------------------------------------------------------------- round letters


def ring(cx, cy, rx, ry):
    """An elliptical ring: outer ellipse and a hole, stem-wide at the sides, bar-wide at top and bottom."""
    return [outer(ellipse(cx, cy, rx, ry)), hole(ellipse(cx, cy, rx - STEM, ry - BAR))]


def draw_O():
    rx, ry = 370, CY + OVERSHOOT
    return glyph("O", 2 * rx, shape(*ring(rx, CY, rx, ry)), SB_ROUND, SB_ROUND)


def draw_Q():
    rx, ry = 370, CY + OVERSHOOT
    cx, cy = rx, CY
    # The tail is a straight stroke leaving the bowl at the lower right.
    p0 = (cx + rx * 0.45, cy - ry * 0.45)
    p1 = (cx + rx * 1.12, -150)
    d = (p1[0] - p0[0], p1[1] - p0[1])
    n = math.hypot(*d)
    d = (d[0] / n, d[1] / n)
    nx, ny = -d[1] * DIAG / 2, d[0] * DIAG / 2
    ea = ((p0[0] + nx, p0[1] + ny), (p1[0] + nx, p1[1] + ny))
    eb = ((p0[0] - nx, p0[1] - ny), (p1[0] - nx, p1[1] - ny))
    # Coming in from the tail's end, each edge joins the bowl where it first meets it.
    aa = line_enters_ellipse(cx, cy, rx, ry, ea[1], (-d[0], -d[1]))
    ab = line_enters_ellipse(cx, cy, rx, ry, eb[1], (-d[0], -d[1]))
    gap = (ab - aa + 180) % 360 - 180
    sweep = -(360 - abs(gap)) if gap > 0 else (360 - abs(gap))
    body = arc(cx, cy, rx, ry, aa, aa + sweep) + poly([eb[1], ea[1]])
    return glyph("Q", 2 * rx, shape(outer(body), hole(ellipse(cx, cy, rx - STEM, ry - BAR))), SB_ROUND, SB_ROUND)


def draw_C():
    rx, ry = 355, CY + OVERSHOOT
    t = 48
    body = arc(rx, CY, rx, ry, t, 360 - t) + arc(rx, CY, rx - STEM, ry - BAR, 360 - t, t)
    # The open side carries less ink, so it gets a negative sidebearing.
    return glyph("C", 2 * rx, shape(outer(body)), SB_ROUND, SB_DIAG - 70)


def draw_G():
    rx, ry = 360, CY + OVERSHOOT
    cx, cy = rx, CY
    rxi, ryi = rx - STEM, ry - BAR
    t = 45
    bar_bot = cy - 25
    bar_top = bar_bot + BAR
    bar_left = cx + 10
    aj = math.degrees(math.asin((bar_bot - cy) / ryi))
    body = (arc(cx, cy, rx, ry, t, 360) + poly([(2 * rx, bar_top), (bar_left, bar_top), (bar_left, bar_bot)])
            + arc(cx, cy, rxi, ryi, 360 + aj, t))
    return glyph("G", 2 * rx, shape(outer(body)), SB_ROUND, SB_STRAIGHT - 20)


def draw_D():
    xs, rb = 230, 410
    body = poly([(0, 0), (0, C), (xs, C)]) + arc(xs, CY, rb, CY, 90, -90)
    inner = poly([(STEM, BAR), (STEM, C - BAR), (xs, C - BAR)]) + arc(xs, CY, rb - STEM, CY - BAR, 90, -90)
    return glyph("D", xs + rb, shape(outer(body), hole(inner)), SB_STRAIGHT, SB_ROUND)


def bowl(xb, rb, yb):
    """The top bowl of P and R: from the cap height down to yb, round on the right."""
    cy, ry = (C + yb) / 2, (C - yb) / 2
    ryi = ry - BAR
    cyi = cy
    arc_out = arc(xb, cy, rb, ry, 90, -90)
    inner = poly([(STEM, yb + BAR), (STEM, C - BAR), (xb, C - BAR)]) + arc(xb, cyi, rb - STEM, ryi, 90, -90)
    return arc_out, inner


def draw_P():
    xb, rb, yb = 350, 240, 280
    arc_out, inner = bowl(xb, rb, yb)
    body = poly([(0, 0), (0, C), (xb, C)]) + arc_out + poly([(STEM, yb), (STEM, 0)])
    return glyph("P", xb + rb, shape(outer(body), hole(inner)), SB_STRAIGHT, SB_ROUND - 10)


def draw_R():
    xb, rb, yb = 350, 240, 280
    w = 610
    arc_out, inner = bowl(xb, rb, yb)
    hw = STEM
    for _ in range(20):
        hw = hwidth(w - hw - STEM, yb)
    assert STEM + hw <= xb, "R leg must start under the bowl's flat bottom"
    body = poly([(0, 0), (0, C), (xb, C)]) + arc_out + poly([(STEM + hw, yb), (w, 0), (w - hw, 0), (STEM, yb),
                                                             (STEM, 0)])
    return glyph("R", w, shape(outer(body), hole(inner)), SB_STRAIGHT, SB_DIAG)


def draw_B():
    x0, rt, rl = 300, 215, 255
    m = 385
    cyu, ryu = (C + m) / 2, (C - m) / 2
    cyl, ryl = m / 2, m / 2
    body = poly([(0, 0), (0, C), (x0, C)]) + arc(x0, cyu, rt, ryu, 90, -90) + arc(x0, cyl, rl, ryl, 90, -90)
    up_lo, up_hi = m + BAR / 2, C - BAR
    lo_lo, lo_hi = BAR, m - BAR / 2
    upper = poly([(STEM, up_lo), (STEM, up_hi), (x0, up_hi)]) + arc(x0, (up_lo + up_hi) / 2, rt - STEM,
                                                                      (up_hi - up_lo) / 2, 90, -90)
    lower = poly([(STEM, lo_lo), (STEM, lo_hi), (x0, lo_hi)]) + arc(x0, (lo_lo + lo_hi) / 2, rl - STEM,
                                                                      (lo_hi - lo_lo) / 2, 90, -90)
    return glyph("B", x0 + rl, shape(outer(body), hole(upper), hole(lower)), SB_STRAIGHT, SB_ROUND)


def draw_U():
    w = 620
    ryo = 300
    cy = ryo - OVERSHOOT
    cx = w / 2
    body = (poly([(0, C), (STEM, C)]) + arc(cx, cy, cx - STEM, ryo - BAR, 180, 360)
            + poly([(w - STEM, C), (w, C)]) + arc(cx, cy, cx, ryo, 360, 180))
    return glyph("U", w, shape(outer(body)), SB_STRAIGHT, SB_STRAIGHT)


def draw_J():
    a, b = 195, 205
    cy = b + DY - OVERSHOOT
    t = -150
    cx = (a + DX) * -cos(t)
    xr = cx + a
    body = (poly([(xr - DX, C), (xr + DX, C)]) + arc(cx, cy, a + DX, b + DY, 0, t)
            + arc(cx, cy, a - DX, b - DY, t, 0))
    return glyph("J", xr + DX, shape(outer(body)), SB_DIAG, SB_STRAIGHT)


def s_curve(w, m, au_out, al_out, t_top, t_bot):
    """An S: an upper arc turning counter-clockwise into a lower arc turning clockwise."""
    cx = w / 2
    bu = (C + OVERSHOOT - DY - m) / 2
    bl = (m - (-OVERSHOOT + DY)) / 2
    cyu, cyl = m + bu, m - bl
    au, al = au_out - DX, al_out - DX
    right = arc(cx, cyu, au + DX, bu + DY, t_top, 270) + arc(cx, cyl, al - DX, bl - DY, 90, t_bot)
    left = arc(cx, cyl, al + DX, bl + DY, t_bot, 90) + arc(cx, cyu, au - DX, bu - DY, 270, t_top)
    return right + left


def draw_S():
    w = 540
    return glyph("S", w, shape(outer(s_curve(w, 370, 255, 270, 22, -158))), SB_ROUND, SB_ROUND)


# ---------------------------------------------------------------- figures

FW = FIGURE_INK
ZERO_DOT = (55, 95)  # half-width, half-height of the dot in 0


def draw_zero():
    rx, ry = FW / 2, CY + OVERSHOOT
    # A dot in the counter tells 0 from O on a label. It sits inside the hole, touching nothing.
    dot = ellipse(rx, CY, ZERO_DOT[0], ZERO_DOT[1])
    return figure("0", FW, shape(*ring(rx, CY, rx, ry), outer(dot)))


def draw_one():
    a = FW / 2 - STEM / 2 + 40
    fx, fy = 160, 130
    tv = BAR * math.hypot(fx, fy) / fx
    return figure("1", FW, shape(outer(poly([
        (a, 0), (a, C - tv), (a - fx, C - fy - tv), (a - fx, C - fy), (a, C), (a + STEM, C), (a + STEM, 0)]))))


def draw_two():
    cx = FW / 2
    a = cx - DX
    b = 172
    cy = C + OVERSHOOT - DY - b
    t0 = 160

    def ends(te):
        # The diagonal leaves the bowl along the centreline's tangent at te.
        d = (a * sin(te), -b * cos(te))
        po = (cx + (a + DX) * cos(te), cy + (b + DY) * sin(te))
        pi = (cx + (a - DX) * cos(te), cy + (b - DY) * sin(te))
        lo = (po, (po[0] + d[0], po[1] + d[1]))
        li = (pi, (pi[0] + d[0], pi[1] + d[1]))
        return x_at(lo, BAR), x_at(li, BAR)

    te = solve(lambda t: ends(t)[1] - 0, -80, 10)
    xa, xb = ends(te)
    assert xb >= -1 and xa < FW
    body = (arc(cx, cy, a + DX, b + DY, t0, te) + poly([(xa, BAR), (FW, BAR), (FW, 0), (0, 0), (0, BAR)])
            + arc(cx, cy, a - DX, b - DY, te, t0))
    return figure("2", FW, shape(outer(body)))


def draw_three():
    cx = FW / 2
    m = 385
    au_out, al_out = 225, 258
    bu = (C + OVERSHOOT - DY - m) / 2
    bl = (m - (-OVERSHOOT + DY)) / 2
    cyu, cyl = m + bu, m - bl
    au, al = au_out - DX, al_out - DX
    ux = (cx + 0, cyu, au + DX, bu + DY)
    lx = (cx, cyl, al + DX, bl + DY)
    lcx = cx

    def gap(t):
        x, y = ux[0] + ux[2] * cos(t), ux[1] + ux[3] * sin(t)
        return ((x - lcx) / lx[2]) ** 2 + ((y - cyl) / lx[3]) ** 2 - 1

    tu = solve(gap, -90, 0)
    xu, yu = ux[0] + ux[2] * cos(tu), ux[1] + ux[3] * sin(tu)
    tl = ellipse_angle(lcx, cyl, lx[2], lx[3], xu, yu)
    t0, t1 = 152, -152
    xm = cx - 70
    ucx = cx
    body = (arc(ucx, cyu, au + DX, bu + DY, t0, tu) + arc(lcx, cyl, al + DX, bl + DY, tl, t1)
            + arc(lcx, cyl, al - DX, bl - DY, t1, 90) + poly([(xm, m - DY), (xm, m + DY)])
            + arc(ucx, cyu, au - DX, bu - DY, -90, t0))
    return figure("3", FW, shape(outer(body)))


def draw_four():
    xs = 320
    lo = 150
    hi = lo + BAR
    lout = ((0, hi), (xs, C))
    hw = hwidth(xs, C - hi)
    lin = shift(lout, hw)
    assert x_at(lin, hi) < xs - 60
    body = poly([(0, lo), (0, hi), (xs, C), (xs + STEM, C), (xs + STEM, hi), (FW, hi), (FW, lo), (xs + STEM, lo),
                 (xs + STEM, 0), (xs, 0), (xs, lo)])
    counter = poly([(x_at(lin, hi), hi), (xs, hi), (xs, y_at(lin, xs))])
    return figure("4", FW, shape(outer(body), hole(counter)))


def draw_five():
    xl = 40
    top = FW - 20
    a_out = 255
    cx = FW - a_out
    a = a_out - DX
    b = 160
    cy = b + DY - OVERSHOOT
    t1 = -152
    yo, yi = cy + b + DY, cy + b - DY
    body = (poly([(xl, C), (top, C), (top, C - BAR), (xl + STEM, C - BAR), (xl + STEM, yo)])
            + arc(cx, cy, a + DX, b + DY, 90, t1) + arc(cx, cy, a - DX, b - DY, t1, 90) + poly([(xl, yi)]))
    return figure("5", FW, shape(outer(body)))


def six_contours():
    rx, ry = FW / 2, 245
    cx, cy = rx, ry - OVERSHOOT
    tt = 158
    # The rising stroke's left edge leaves the outer ellipse along its tangent at tt.
    pl = (cx + rx * cos(tt), cy + ry * sin(tt))
    d = (rx * sin(tt), -ry * cos(tt))
    left = (pl, (pl[0] + d[0], pl[1] + d[1]))
    hw = hwidth(d[0], d[1])
    right = shift(left, hw)
    top_l, top_r = x_at(left, C), x_at(right, C)
    dn = (-d[0], -d[1])
    # Coming down from the top, the right edge joins the bowl where it first meets it.
    ah = line_enters_ellipse(cx, cy, rx, ry, (top_r, C), dn)
    body = arc(cx, cy, rx, ry, ah, tt - 360) + poly([(top_l, C), (top_r, C)])
    return [outer(body), hole(ellipse(cx, cy, rx - STEM, ry - BAR))]


def line_enters_ellipse(cx, cy, rx, ry, p, d):
    """The angle where the line p + s*d first meets the ellipse, coming from outside."""
    px, py = (p[0] - cx) / rx, (p[1] - cy) / ry
    dx, dy = d[0] / rx, d[1] / ry
    a = dx * dx + dy * dy
    b = 2 * (px * dx + py * dy)
    c = px * px + py * py - 1
    s = (-b - math.sqrt(b * b - 4 * a * c)) / (2 * a)
    return ellipse_angle(cx, cy, rx, ry, p[0] + s * d[0], p[1] + s * d[1])


def draw_six():
    return figure("6", FW, shape(*six_contours()))


def draw_nine():
    rotated = []
    for points, is_hole in six_contours():
        rotated.append(([[FW - x, C - y, o] for x, y, o in points], is_hole))
    return figure("9", FW, shape(*rotated))


def draw_seven():
    foot = 110
    hw = hwidth(FW - foot, C)
    right = ((FW, C), (foot + hw, 0))
    left = ((FW - hw, C), (foot, 0))
    return figure("7", FW, shape(outer(poly([
        (0, C - BAR), (0, C), (FW, C), right[1], left[1], (x_at(left, C - BAR), C - BAR)]))))


def draw_eight():
    cx = FW / 2
    m = 395
    au_out, al_out = 225, 258
    bu = (C + OVERSHOOT - DY - m) / 2
    bl = (m - (-OVERSHOOT + DY)) / 2
    cyu, cyl = m + bu, m - bl
    u = (cx, cyu, au_out, bu + DY)
    lo = (cx, cyl, al_out, bl + DY)

    def gap(t):
        x, y = u[0] + u[2] * cos(t), u[1] + u[3] * sin(t)
        return ((x - cx) / lo[2]) ** 2 + ((y - cyl) / lo[3]) ** 2 - 1

    tu = solve(gap, -90, 0)
    xu, yu = u[0] + u[2] * cos(tu), u[1] + u[3] * sin(tu)
    tl = ellipse_angle(cx, cyl, lo[2], lo[3], xu, yu)
    body = arc(*u, tu, 180 - tu) + arc(*lo, 180 - tl, 360 + tl)
    up_hole = ellipse(cx, cyu, au_out - STEM, bu - DY)
    lo_hole = ellipse(cx, cyl, al_out - STEM, bl - DY)
    return figure("8", FW, shape(outer(body), hole(up_hole), hole(lo_hole)))


# ---------------------------------------------------------------- assembly


def draw_notdef():
    w = 500
    return {"unicode": None, "advance": w + 2 * SB_STRAIGHT, "contours": [
        [[x + SB_STRAIGHT, y, o] for x, y, o in c] for c in shape(
            outer(poly([(0, 0), (0, C), (w, C), (w, 0)])), hole(poly([(80, 80), (80, C - 80), (w - 80, C - 80),
                                                                       (w - 80, 80)])))]}


DRAW = {
    "A": draw_A, "B": draw_B, "C": draw_C, "D": draw_D, "E": draw_E, "F": draw_F, "G": draw_G, "H": draw_H,
    "I": draw_I, "J": draw_J, "K": draw_K, "L": draw_L, "M": draw_M, "N": draw_N, "O": draw_O, "P": draw_P,
    "Q": draw_Q, "R": draw_R, "S": draw_S, "T": draw_T, "U": draw_U, "V": draw_V, "W": draw_W, "X": draw_X,
    "Y": draw_Y, "Z": draw_Z,
    "zero": draw_zero, "one": draw_one, "two": draw_two, "three": draw_three, "four": draw_four,
    "five": draw_five, "six": draw_six, "seven": draw_seven, "eight": draw_eight, "nine": draw_nine,
}


def make_font(style="Bold", out=BUILD):
    if style not in STYLES:
        raise ValueError(f"unknown style {style!r}; {FAMILY} has {sorted(STYLES)}")
    glyphs = {".notdef": draw_notdef(), "space": {"unicode": 32, "advance": SPACE, "contours": []}}
    glyphs.update({name: draw() for name, draw in DRAW.items()})
    mapped = {g["unicode"] for g in glyphs.values() if g["unicode"] is not None}
    missing = [c for c in CHARACTERS if ord(c) not in mapped]
    if missing:
        raise ValueError(f"characters with no glyph: {missing}")
    names = {chr(g["unicode"]): n for n, g in glyphs.items() if g["unicode"] is not None}
    kerning = [[names[a], names[b], v] for a, b, v in KERNING]
    source = {
        "family": FAMILY, "style": style, "unitsPerEm": UNITS_PER_EM, "ascender": ASCENDER,
        "descender": DESCENDER, "weight": STYLES[style]["WEIGHT"], "italicAngle": 0, "fsType": FS_TYPE,
        "copyright": COPYRIGHT, "license": LICENSE, "version": VERSION, "glyphs": glyphs, "kerning": kerning,
    }
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{FAMILY.replace(' ', '')}-{style}.json"
    path.write_text(json.dumps(source, indent=1))
    return path


if __name__ == "__main__":
    for name in sys.argv[1:] or STYLES:
        print(make_font(name))
