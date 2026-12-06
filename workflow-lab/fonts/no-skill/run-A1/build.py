"""Build "Labelgeo Bold": a bold geometric display face for the digits and
capital letters of a small label printer.

Every glyph is drawn from a few geometric primitives (rectangles, ellipse
rings, angular wedges, slanted slabs) and merged with skia-pathops boolean
ops, so outlines never overlap. Outputs OTF (CFF, for print), TTF, WOFF and
WOFF2 (for the web) into ./fonts.
"""

import math
import os

import pathops
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.roundingPen import RoundingPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "fonts")

FAMILY = "Labelgeo"
STYLE = "Bold"
VERSION = "1.000"

UPM = 1000
CAP = 700
OV = 12  # overshoot for round shapes
S = 150  # vertical stem
H = 130  # horizontal bar
RS = 160  # horizontal stroke of round shapes (sides)
RH = 138  # vertical stroke of round shapes (top/bottom)
SB = 60  # default sidebearing
DIGIT_ADV = 680  # tabular figures
K = 0.5522847498  # cubic circle constant

# ---------------------------------------------------------------- primitives


def _new():
    return pathops.Path()


def union(*paths):
    out = _new()
    for p in paths:
        out = pathops.op(out, p, pathops.PathOp.UNION)
    return out


def diff(a, *bs):
    for b in bs:
        a = pathops.op(a, b, pathops.PathOp.DIFFERENCE)
    return a


def inter(a, b):
    return pathops.op(a, b, pathops.PathOp.INTERSECTION)


def poly(*pts):
    p = _new()
    p.moveTo(*pts[0])
    for pt in pts[1:]:
        p.lineTo(*pt)
    p.close()
    return p


def rect(x0, y0, x1, y1):
    return poly((x0, y0), (x1, y0), (x1, y1), (x0, y1))


def ellipse(cx, cy, rx, ry):
    p = _new()
    kx, ky = rx * K, ry * K
    p.moveTo(cx + rx, cy)
    p.cubicTo(cx + rx, cy + ky, cx + kx, cy + ry, cx, cy + ry)
    p.cubicTo(cx - kx, cy + ry, cx - rx, cy + ky, cx - rx, cy)
    p.cubicTo(cx - rx, cy - ky, cx - kx, cy - ry, cx, cy - ry)
    p.cubicTo(cx + kx, cy - ry, cx + rx, cy - ky, cx + rx, cy)
    p.close()
    return p


def ring(cx, cy, rx, ry, sx=RS, sy=RH):
    return diff(ellipse(cx, cy, rx, ry), ellipse(cx, cy, rx - sx, ry - sy))


def wedge(cx, cy, a0, a1, r=3000):
    """Pie slice from angle a0 to a1 (degrees, counter-clockwise)."""
    while a1 <= a0:
        a1 += 360
    n = max(2, int(math.ceil((a1 - a0) / 10.0)))
    pts = [(cx, cy)]
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return poly(*pts)


def arc(cx, cy, rx, ry, a0, a1, sx=RS, sy=RH):
    return inter(ring(cx, cy, rx, ry, sx, sy), wedge(cx, cy, a0, a1))


def slab_width(dx, dy, w):
    """Horizontal width that gives a slanted stroke a perpendicular weight w."""
    return w * math.hypot(dx, dy) / abs(dy)


def slab(xb, xt, y0, y1, w=S, fixed=None):
    """Parallelogram whose left edge runs (xb, y0) -> (xt, y1).

    The horizontal width is chosen so the perpendicular weight is w."""
    wh = fixed if fixed is not None else slab_width(xt - xb, y1 - y0, w)
    return poly((xb, y0), (xb + wh, y0), (xt + wh, y1), (xt, y1))


def solve_wh(dx_of_wh, dy, w):
    """Solve wh = slab_width(dx(wh), dy, w) by fixed-point iteration."""
    wh = w
    for _ in range(30):
        wh = slab_width(dx_of_wh(wh), dy, w)
    return wh


def diag(x0, y0, x1, y1, w):
    """Stroke of perpendicular weight w along a centerline, square ends."""
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy)
    nx, ny = -dy / length * w / 2, dx / length * w / 2
    return poly((x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny))


def band(y0=0, y1=CAP, x0=-2000, x1=4000):
    return rect(x0, y0, x1, y1)


def dshape(x0, x1, y0, y1, rx, sx=RS, sy=H):
    """A 'D' bowl: flat left side, half-ellipse right side, hollow."""
    ry = (y1 - y0) / 2.0
    cy = (y0 + y1) / 2.0
    outer = union(rect(x0, y0, x1 - rx, y1), inter(ellipse(x1 - rx, cy, rx, ry), rect(x1 - rx, y0 - 1, x1 + 1, y1 + 1)))
    irx, iry = rx - sx, ry - sy
    inner = union(
        rect(x0 + S, y0 + sy, x1 - rx, y1 - sy),
        inter(ellipse(x1 - rx, cy, irx, iry), rect(x1 - rx, y0, x1, y1)),
    )
    return diff(outer, inner)


def transformed(path, t):
    out = _new()
    path.draw(TransformPen(out.getPen(), t))
    return out


def rot180(path, w, h=CAP):
    return transformed(path, (-1, 0, 0, -1, w, h))


def flip_v(path, h=CAP):
    return transformed(path, (1, 0, 0, -1, 0, h))


# ---------------------------------------------------------------- glyphs
# Each builder returns (path, body_width, lsb, rsb).

G = {}


def glyph(name, lsb=SB, rsb=SB):
    def deco(fn):
        G[name] = (fn, lsb, rsb)
        return fn

    return deco


def stem(x, y0=0, y1=CAP, w=S):
    return rect(x, y0, x + w, y1)


def bar(x0, x1, y, h=H):
    return rect(x0, y, x1, y + h)


def a_shape(W, crossbar=True):
    wh = solve_wh(lambda wh: W / 2 - wh / 2, CAP, S)
    left = slab(0, W / 2 - wh / 2, 0, CAP, fixed=wh)
    right = slab(W - wh, W / 2 - wh / 2, 0, CAP, fixed=wh)
    hull = poly((0, 0), (W, 0), (W / 2 + wh / 2, CAP), (W / 2 - wh / 2, CAP))
    parts = [left, right]
    if crossbar:
        parts.append(inter(bar(0, W, 160), hull))
    return inter(union(*parts), band())


@glyph("A", 12, 12)
def _A():
    return a_shape(680), 680


@glyph("V", 12, 12)
def _V():
    return flip_v(a_shape(660, crossbar=False)), 660


@glyph("W", 10, 10)
def _W():
    vw = 540
    wh = solve_wh(lambda wh: vw / 2 - wh / 2, CAP, S)
    W = 2 * vw - wh  # inner legs share one flat apex at cap height
    v1 = flip_v(a_shape(vw, crossbar=False))
    v2 = transformed(v1, (1, 0, 0, 1, W - vw, 0))
    return inter(union(v1, v2), band()), W


@glyph("B")
def _B():
    mid = 395
    lower = dshape(0, 600, 0, mid, rx=mid / 2.0)
    upper = dshape(0, 565, mid - H, CAP, rx=(CAP - mid + H) / 2.0)
    return union(lower, upper, stem(0)), 600


@glyph("C", 42, 30)
def _C():
    W = 660
    r = W / 2.0
    return diff(ring(r, CAP / 2, r, CAP / 2 + OV), wedge(r, CAP / 2, -38, 38)), W


@glyph("D", SB, 42)
def _D():
    return union(dshape(0, 650, 0, CAP, rx=320), stem(0)), 650


@glyph("E")
def _E():
    return union(stem(0), bar(0, 520, CAP - H), bar(0, 490, CAP / 2 - H / 2), bar(0, 520, 0)), 520


@glyph("F")
def _F():
    return union(stem(0), bar(0, 510, CAP - H), bar(0, 470, CAP / 2 - H / 2 - 20)), 510


@glyph("G", 42, 50)
def _G():
    W = 690
    r = W / 2.0
    cy = CAP / 2
    body = diff(ring(r, cy, r, cy + OV), wedge(r, cy, 0, 42))
    spur = inter(rect(r + 15, cy - H, W, cy), ellipse(r, cy, r, cy + OV))
    return union(body, spur), W


@glyph("H")
def _H():
    W = 630
    return union(stem(0), stem(W - S), bar(0, W, CAP / 2 - H / 2)), W


@glyph("I")
def _I():
    return stem(0), S


@glyph("J", 25, SB)
def _J():
    W = 540
    r = W / 2.0
    cy = 250
    hook = arc(r, cy, r, cy + OV, 180, 360, sx=S, sy=RH)
    return union(hook, stem(W - S, cy, CAP)), W


@glyph("K", SB, 15)
def _K():
    W = 640
    y0, yb = 150, 60
    # arm: centerline from the stem centre at y0 to the top-right corner
    wa = solve_wh(lambda wh: (W - wh / 2) - S / 2, CAP - y0, S)
    xt = W - wa / 2

    def cx(y):
        return S / 2 + (y - y0) * (xt - S / 2) / (CAP - y0)

    arm = slab(cx(yb) - wa / 2, xt - wa / 2, yb, CAP, fixed=wa)
    # leg: from the arm centerline down to the bottom-right corner
    yl = 430
    cxl = cx(yl)
    wl = solve_wh(lambda wh: cxl - W + wh / 2, yl, S)
    leg = slab(W - wl, cxl - wl / 2, 0, yl, fixed=wl)
    return inter(union(stem(0), arm, leg), band(0, CAP, 0, W)), W


@glyph("L", SB, 25)
def _L():
    return union(stem(0), bar(0, 500, 0)), 500


@glyph("M")
def _M():
    W = 800
    v = flip_v(a_shape(W, crossbar=False))
    return union(stem(0), stem(W - S), v), W


@glyph("N")
def _N():
    W = 650
    wh = solve_wh(lambda wh: (W - wh), CAP, S * 0.95)
    d = slab(W - wh, 0, 0, CAP, fixed=wh)
    return inter(union(stem(0), stem(W - S), d), band()), W


def o_ring(W):
    r = W / 2.0
    return ring(r, CAP / 2, r, CAP / 2 + OV)


@glyph("O", 42, 42)
def _O():
    return o_ring(720), 720


@glyph("P", SB, 40)
def _P():
    bowl_y0 = 290
    return union(stem(0), dshape(0, 600, bowl_y0, CAP, rx=(CAP - bowl_y0) / 2.0)), 600


@glyph("Q", 42, 30)
def _Q():
    W = 720
    r = W / 2.0
    tail = inter(diag(r + 15, CAP / 2 - 40, W + 30, -70, S * 0.95), band(-70, CAP))
    return union(o_ring(W), tail), W + 20


@glyph("R", SB, 18)
def _R():
    W = 630
    bowl_y0 = 290
    bowl = dshape(0, 600, bowl_y0, CAP, rx=(CAP - bowl_y0) / 2.0)
    yj = bowl_y0 + H
    leg_wh = solve_wh(lambda wh: (W - wh) - 260, yj, S)
    leg = slab(W - leg_wh, 260, 0, yj, fixed=leg_wh)
    return union(stem(0), bowl, inter(leg, band(0, yj))), W


@glyph("S", 40, 40)
def _S():
    W = 600
    cx = W / 2.0
    mid = 385  # top of the lower bowl
    lo_ry = (mid + OV) / 2.0
    lo_cy = mid - lo_ry
    up_bot = mid - RH
    up_ry = (CAP + OV - up_bot) / 2.0
    up_cy = up_bot + up_ry
    upper = arc(cx, up_cy, cx - 22, up_ry, 18, 270)
    lower = arc(cx, lo_cy, cx, lo_ry, -162, 90)
    return union(upper, lower), W


@glyph("T", 22, 22)
def _T():
    W = 620
    return union(bar(0, W, CAP - H), stem(W / 2 - S / 2)), W


@glyph("U")
def _U():
    W = 640
    r = W / 2.0
    cy = 280
    bowl = arc(r, cy, r, cy + OV, 180, 360, sx=S, sy=RH)
    return union(bowl, stem(0, cy, CAP), stem(W - S, cy, CAP)), W


@glyph("X", 15, 15)
def _X():
    W = 660
    wh = solve_wh(lambda wh: W - wh, CAP, S)
    a = slab(0, W - wh, 0, CAP, fixed=wh)
    b = slab(W - wh, 0, 0, CAP, fixed=wh)
    return inter(union(a, b), band()), W


@glyph("Y", 12, 12)
def _Y():
    W = 660
    yj = 300
    xl, xr = W / 2 - S / 2, W / 2 + S / 2
    wh = solve_wh(lambda wh: xl, CAP - yj, S)
    left = slab(xl, 0, yj, CAP, fixed=wh)
    right = slab(xr - wh, W - wh, yj, CAP, fixed=wh)
    hull = poly((0, CAP), (W, CAP), (xr, yj), (xl, yj))
    return union(inter(union(left, right), hull), stem(xl, 0, yj + 1)), W


@glyph("Z", 40, 40)
def _Z():
    W = 600
    wh = solve_wh(lambda wh: W - wh, CAP - 2 * H, S)
    d = slab(0, W - wh, H, CAP - H, fixed=wh)
    return union(bar(20, W, CAP - H), bar(0, W, 0), d), W


# ---------------------------------------------------------------- digits


def zero_ring(W=540):
    r = W / 2.0
    return ring(r, CAP / 2, r, CAP / 2 + OV, sx=S + 5, sy=RH)


@glyph("zero")
def _zero():
    return zero_ring(), 540


@glyph("zero.slash")
def _zero_slash():
    W = 540
    r = W / 2.0
    inner = ellipse(r, CAP / 2, r - S - 5 + 30, CAP / 2 + OV - RH + 30)
    slash = inter(diag(r - 120, CAP / 2 - 230, r + 120, CAP / 2 + 230, 105), inner)
    return union(zero_ring(W), slash), W


@glyph("one")
def _one():
    W = 420
    sl = W - S - 60
    flag_t = H * 1.15
    flag = poly((sl - 200, CAP - 210), (sl + 10, CAP), (sl + 10, CAP - flag_t * 1.45), (sl - 200, CAP - 210 - flag_t))
    flag = inter(flag, band(0, CAP, 0, sl + 10))
    return union(stem(sl), flag), W


def tangent_point(cx, cy, rx, ry, qx, qy, lo, hi, steps=720):
    """Point on an ellipse (angle in [lo, hi] deg) whose tangent passes through Q."""

    def f(t):
        a = math.radians(t)
        px, py = cx + rx * math.cos(a), cy + ry * math.sin(a)
        tx, ty = -rx * math.sin(a), ry * math.cos(a)
        return (px - qx) * ty - (py - qy) * tx

    prev = lo
    for i in range(1, steps + 1):
        t = lo + (hi - lo) * i / steps
        if (f(prev) > 0) != (f(t) > 0):
            a, b = prev, t
            for _ in range(60):
                m = (a + b) / 2
                if (f(a) > 0) == (f(m) > 0):
                    a = m
                else:
                    b = m
            t = (a + b) / 2
            r = math.radians(t)
            return t, cx + rx * math.cos(r), cy + ry * math.sin(r)
        prev = t
    raise ValueError("no tangent point found")


@glyph("two")
def _two():
    W = 580
    cx = W / 2.0
    ry = 215
    cy = CAP + OV - ry
    rx = cx - 5
    # The diagonal's outer (lower-right) edge is tangent to the bowl and lands
    # on the bar at x = wh; its inner edge lands on the bar's left end.
    wh = S
    for _ in range(30):
        t, px, py = tangent_point(cx, cy, rx, ry, wh, H, -80, 10)
        wh = slab_width(px - wh, py - H, S)
    k = (px - wh) / (py - H)
    ytop = cy

    def xr(y):
        return wh + (y - H) * k

    d = inter(slab(xr(0) - wh, xr(ytop) - wh, 0, ytop, fixed=wh), band(0, CAP, 0, W))
    d = diff(inter(d, union(ellipse(cx, cy, rx, ry), rect(-10, -10, W + 10, py))), ellipse(cx, cy, rx - RS, ry - RH))
    # Trim the bowl's end where it pokes past the diagonal's inner edge: only
    # below the point where that edge meets the counter.
    irx, iry = rx - RS, ry - RH
    ys = cy
    for i in range(1, 2000):
        u = math.radians(t + (90 - t) * i / 2000)
        x, y = cx + irx * math.cos(u), cy + iry * math.sin(u)
        if x - (xr(y) - wh) >= 0:
            ys = y
            break
    inner_side = poly((-10, -10), (xr(-10) - wh, -10), (xr(ys) - wh, ys), (-10, ys))
    top = diff(arc(cx, cy, rx, ry, t, 168), inner_side)
    return union(top, d, bar(0, W, 0)), W


@glyph("three")
def _three():
    W = 580
    cx = W / 2.0
    mid = 395
    lo_ry = (mid + OV) / 2.0
    lo_cy = mid - lo_ry
    up_bot = mid - RH
    up_ry = (CAP + OV - up_bot) / 2.0
    up_cy = up_bot + up_ry
    upper = arc(cx, up_cy, cx - 22, up_ry, -90, 155)
    lower = arc(cx, lo_cy, cx, lo_ry, -155, 90)
    return union(upper, lower, rect(cx - 80, up_bot, cx + 1, mid)), W


@glyph("four")
def _four():
    W = 610
    sr = W - 50
    sl = sr - S
    by = 165
    wh = solve_wh(lambda wh: (sr - wh), CAP - by, S * 0.95)
    d = slab(0, sr - wh, by, CAP, fixed=wh)
    return union(stem(sl), bar(0, W, by), inter(d, band(by, CAP))), W


@glyph("five")
def _five():
    W = 580
    cx = W / 2.0
    top = 440
    ry = (top + OV) / 2.0
    cy = top - ry
    bowl = arc(cx, cy, cx, ry, -150, 90)
    x0 = 25
    return union(bowl, rect(x0, top - RH, cx + 1, top), stem(x0, top - RH, CAP), bar(x0, W - 15, CAP - H)), W


def six_shape(W=600):
    cx = W / 2.0
    top = 455
    ry = (top + OV) / 2.0
    cy = top - ry
    bowl = ring(cx, cy, cx, ry)
    big = arc(cx, CAP / 2, cx, CAP / 2 + OV, 52, 180)
    link = rect(0, cy, RS, CAP / 2 + 1)
    return union(bowl, big, link)


@glyph("six")
def _six():
    return six_shape(), 600


@glyph("seven")
def _seven():
    W = 580
    xb = 95
    wh = solve_wh(lambda wh: (W - wh) - xb, CAP - H, S)
    d = slab(xb, W - wh, 0, CAP - H + 1, fixed=wh)
    return union(bar(0, W, CAP - H), d), W


@glyph("eight")
def _eight():
    W = 590
    cx = W / 2.0
    mid = 405
    lo_ry = (mid + OV) / 2.0
    up_bot = mid - RH
    up_ry = (CAP + OV - up_bot) / 2.0
    lower = ring(cx, mid - lo_ry, cx, lo_ry)
    upper = ring(cx, up_bot + up_ry, cx - 25, up_ry)
    return union(lower, upper), W


@glyph("nine")
def _nine():
    return rot180(six_shape(600), 600), 600


# ---------------------------------------------------------------- punctuation

DOT = 175


def dot(x, y):
    r = DOT / 2.0
    return ellipse(x + r, y + r, r, r)


@glyph("space")
def _space():
    return _new(), 240


@glyph("period", 50, 50)
def _period():
    return dot(0, 0), DOT


@glyph("comma", 50, 50)
def _comma():
    r = DOT / 2.0
    bx, cxl = r - 20, r - 105
    _, px, py = tangent_point(r, r, r, r, bx, -140, -90, 90)
    qa = math.radians(245)  # inner corner where the tail leaves the dot
    qx, qy = r + r * math.cos(qa), r + r * math.sin(qa)
    tail = poly((px, py), (bx, -140), (cxl, -140), (qx, qy))
    return union(dot(0, 0), tail), DOT


@glyph("colon", 50, 50)
def _colon():
    return union(dot(0, 0), dot(0, 400)), DOT


@glyph("hyphen", 45, 45)
def _hyphen():
    return bar(0, 320, CAP / 2 - H / 2 - 10), 320


@glyph("slash", 10, 10)
def _slash():
    W = 420
    wh = solve_wh(lambda wh: W - wh, CAP + 60, S * 0.9)
    return slab(0, W - wh, -30, CAP + 30, fixed=wh), W


@glyph("plus", 45, 45)
def _plus():
    W = 480
    c = CAP / 2 - 10
    return union(bar(0, W, c - H / 2), rect(W / 2 - S / 2, c - W / 2, W / 2 + S / 2, c + W / 2)), W


@glyph("numbersign", 30, 30)
def _numbersign():
    W = 620
    t = 120
    wh = slab_width(100, CAP, t)
    s1 = slab(110, 210, 0, CAP, fixed=wh)
    s2 = slab(330, 430, 0, CAP, fixed=wh)
    bars = union(bar(0, W, 185, t), bar(0, W, CAP - 185 - t, t))
    return union(s1, s2, bars), W


@glyph("semicolon", 50, 50)
def _semicolon():
    comma, _ = _comma()
    return union(comma, dot(0, 400)), DOT


@glyph("exclam", 50, 50)
def _exclam():
    x = DOT / 2 - S / 2
    return union(dot(0, 0), rect(x, 250, x + S, CAP)), DOT


@glyph("quotesingle", 50, 50)
def _quotesingle():
    return rect(0, 450, S, CAP), S


def paren_shape():
    """Left parenthesis: a slice of a tall ellipse ring, shifted to x = 0."""
    cx, cy, rx, ry = 380, CAP / 2 - 20, 380, 480
    p = arc(cx, cy, rx, ry, 127, 233, sx=S - 5, sy=RH)
    x0, _, x1, _ = p.bounds
    return transformed(p, (1, 0, 0, 1, -x0, 0)), x1 - x0


@glyph("parenleft", 45, 25)
def _parenleft():
    return paren_shape()


@glyph("parenright", 25, 45)
def _parenright():
    p, w = paren_shape()
    return transformed(p, (-1, 0, 0, 1, w, 0)), w


@glyph("percent", 30, 30)
def _percent():
    W = 660
    rx, ry, t = 130, 165, 78
    a = ring(rx, CAP - ry, rx, ry, t + 5, t)
    b = ring(W - rx, ry, rx, ry, t + 5, t)
    wh = solve_wh(lambda wh: W - 120 - wh, CAP, S * 0.75)
    s = slab(60, W - 60 - wh, 0, CAP, fixed=wh)
    return union(a, b, s), W


@glyph(".notdef", 50, 50)
def _notdef():
    return diff(rect(0, 0, 500, CAP), rect(70, 70, 430, CAP - 70)), 500


# ---------------------------------------------------------------- assembly

UPPER = [chr(c) for c in range(ord("A"), ord("Z") + 1)]
DIGITS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
PUNCT = {
    "space": 0x20,
    "period": 0x2E,
    "comma": 0x2C,
    "colon": 0x3A,
    "hyphen": 0x2D,
    "slash": 0x2F,
    "plus": 0x2B,
    "numbersign": 0x23,
    "semicolon": 0x3B,
    "exclam": 0x21,
    "quotesingle": 0x27,
    "parenleft": 0x28,
    "parenright": 0x29,
    "percent": 0x25,
}


def build_glyphs():
    out = {}
    for name, (fn, lsb, rsb) in G.items():
        path, body_w = fn()
        path = union(path)  # normalise: remove overlaps, consistent winding
        if name in DIGITS or name == "zero.slash":
            adv = DIGIT_ADV
            lsb = round((DIGIT_ADV - body_w) / 2.0)
        else:
            adv = round(lsb + body_w + rsb)
        path = transformed(path, (1, 0, 0, 1, lsb, 0))
        # rounding to integer units
        rounded = _new()
        path.draw(RoundingPen(rounded.getPen()))
        rounded = union(rounded)
        ap = AreaPen()
        rounded.draw(ap)
        if ap.value < 0:
            rounded.reverse()
        out[name] = (rounded, adv)
    return out


def cmap():
    m = {}
    for c in UPPER:
        m[ord(c)] = c
        m[ord(c.lower())] = c  # a label printer types caps; map lowercase too
    for i, d in enumerate(DIGITS):
        m[0x30 + i] = d
    m.update({cp: name for name, cp in PUNCT.items()})
    m[0xA0] = "space"
    m[0x2010] = "hyphen"
    m[0x2212] = "hyphen"  # minus sign
    return m


KERN_FEA = """
languagesystem DFLT dflt;
languagesystem latn dflt;

feature kern {
    pos A V -60; pos A W -45; pos A Y -60; pos A T -50;
    pos V A -60; pos W A -45; pos Y A -60; pos T A -50;
    pos A [C G O Q] -20; pos [C G O Q] A -20;
    pos L T -70; pos L V -60; pos L W -45; pos L Y -70;
    pos T [C G O Q] -15; pos [C G O Q] T -15;
    pos [V W Y] [C G O Q] -15; pos [C G O Q] [V W Y] -15;
    pos P A -45; pos F A -35; pos P [period comma] -90; pos F [period comma] -70;
    pos [T V W Y] [period comma] -80;
    pos L O -20; pos K O -20; pos X O -15;
} kern;

feature zero {
    sub zero by zero.slash;
} zero;
"""


def make_font(glyphs, flavor):
    order = [".notdef"] + [n for n in glyphs if n != ".notdef"]
    fb = FontBuilder(UPM, isTTF=(flavor == "ttf"))
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap())
    metrics = {}
    if flavor == "ttf":
        tt = {}
        for n in order:
            path, adv = glyphs[n]
            pen = TTGlyphPen(None)
            path.draw(Cu2QuPen(pen, max_err=1.0, reverse_direction=True))
            tt[n] = pen.glyph()
        fb.setupGlyf(tt)
        glyf = fb.font["glyf"]
        for n in order:
            g = glyf[n]
            g.recalcBounds(glyf)
            metrics[n] = (glyphs[n][1], getattr(g, "xMin", 0))
    else:
        cs = {}
        for n in order:
            path, adv = glyphs[n]
            pen = T2CharStringPen(adv, None)
            path.draw(pen)
            cs[n] = pen.getCharString()
            bp = BoundsPen(None)
            path.draw(bp)
            metrics[n] = (adv, bp.bounds[0] if bp.bounds else 0)
        fb.setupCFF(
            psName=f"{FAMILY}-{STYLE}",
            fontInfo={"FullName": f"{FAMILY} {STYLE}", "Weight": STYLE},
            charStringsDict=cs,
            privateDict={"BlueValues": [-OV, 0, CAP, CAP + OV], "StdVW": S, "StdHW": H},
        )
    fb.setupHorizontalMetrics({n: (round(a), round(l)) for n, (a, l) in metrics.items()})
    fb.setupHorizontalHeader(ascent=800, descent=-200)
    fb.setupNameTable(
        {
            "familyName": FAMILY,
            "styleName": STYLE,
            "uniqueFontIdentifier": f"{FAMILY}-{STYLE};{VERSION}",
            "fullName": f"{FAMILY} {STYLE}",
            "psName": f"{FAMILY}-{STYLE}",
            "version": f"Version {VERSION}",
            "designer": "Generated geometric construction",
            "description": "Bold geometric display face for label-printer capitals and digits.",
            "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
            "licenseInfoURL": "https://openfontlicense.org",
        }
    )
    fb.setupOS2(
        version=4,
        usWeightClass=700,
        usWidthClass=5,
        fsSelection=(1 << 5) | (1 << 7),  # BOLD, USE_TYPO_METRICS
        sTypoAscender=800,
        sTypoDescender=-200,
        sTypoLineGap=0,
        usWinAscent=800,
        usWinDescent=200,
        sCapHeight=CAP,
        sxHeight=CAP,
        achVendID="NONE",
        fsType=0,  # installable embedding: OK to embed in PDFs and web pages
    )
    fb.setupPost(isFixedPitch=0, underlinePosition=-120, underlineThickness=60)
    fb.font["head"].macStyle = 1  # bold
    fb.addOpenTypeFeatures(KERN_FEA)
    return fb.font


def main():
    os.makedirs(OUT, exist_ok=True)
    glyphs = build_glyphs()
    base = os.path.join(OUT, f"{FAMILY}-{STYLE}")
    otf = make_font(glyphs, "otf")
    otf.save(base + ".otf")
    ttf = make_font(glyphs, "ttf")
    ttf.save(base + ".ttf")
    for fl in ("woff", "woff2"):
        f = TTFont(base + ".ttf")
        f.flavor = fl
        f.save(f"{base}.{fl}")
    print("built:", ", ".join(sorted(os.listdir(OUT))))


if __name__ == "__main__":
    main()
