"""Geometry engine: variable-width strokes along Bezier skeletons, serif
primitives, and boolean union via skia-pathops.

Every glyph is built as a list of filled shapes (pathops.Path) that are
unioned at the end. Curved strokes get their width from the tangent
direction (a simulated broad-nib pen), which produces the oblique stress of
a humanist letter.
"""
import math

import pathops
from pathops import Path, PathOp

K = 0.5523  # circle kappa


# ---------------------------------------------------------------- vectors
def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def mul(a, k):
    return (a[0] * k, a[1] * k)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def norm(a):
    length = math.hypot(a[0], a[1])
    if length < 1e-12:
        raise ValueError("zero-length vector")
    return (a[0] / length, a[1] / length)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


# ---------------------------------------------------------------- beziers
def bez(s, t):
    p0, p1, p2, p3 = s
    mt = 1 - t
    a, b, c, d = mt * mt * mt, 3 * mt * mt * t, 3 * mt * t * t, t * t * t
    return (a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0],
            a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1])


def bezd(s, t):
    p0, p1, p2, p3 = s
    mt = 1 - t
    a, b, c = 3 * mt * mt, 6 * mt * t, 3 * t * t
    return (a * (p1[0] - p0[0]) + b * (p2[0] - p1[0]) + c * (p3[0] - p2[0]),
            a * (p1[1] - p0[1]) + b * (p2[1] - p1[1]) + c * (p3[1] - p2[1]))


def tangent(s, t):
    d = bezd(s, t)
    if math.hypot(*d) < 1e-6:
        # degenerate handle at an endpoint: step inward
        t2 = min(max(t, 1e-3), 1 - 1e-3)
        d = bezd(s, t2)
        if math.hypot(*d) < 1e-6:
            d = sub(s[3], s[0])
    return norm(d)


def seglen(s, n=24):
    total, prev = 0.0, s[0]
    for i in range(1, n + 1):
        p = bez(s, i / n)
        total += dist(prev, p)
        prev = p
    return total


# ---------------------------------------------------------------- skeleton
class Sk:
    """A smooth open skeleton made of cubic segments."""

    def __init__(self, x, y):
        self.segs = []
        self.cur = (float(x), float(y))

    def l(self, x, y):
        c, p = self.cur, (float(x), float(y))
        self.segs.append((c, lerp(c, p, 1 / 3), lerp(c, p, 2 / 3), p))
        self.cur = p
        return self

    def c(self, x1, y1, x2, y2, x, y):
        self.segs.append((self.cur, (x1, y1), (x2, y2), (float(x), float(y))))
        self.cur = (float(x), float(y))
        return self

    def hv(self, x, y, k=K):
        """Start with a horizontal tangent, end with a vertical one."""
        p = self.cur
        return self.c(p[0] + k * (x - p[0]), p[1], x, y + k * (p[1] - y), x, y)

    def vh(self, x, y, k=K):
        """Start with a vertical tangent, end with a horizontal one."""
        p = self.cur
        return self.c(p[0], p[1] + k * (y - p[1]), x + k * (p[0] - x), y, x, y)


# ---------------------------------------------------------------- fitting
def _fit(f, t0, t1, tol, depth, out):
    p0, p3 = f(t0), f(t1)
    e = (t1 - t0) * 1e-3
    try:
        d0 = norm(sub(f(t0 + e), p0))
        d1 = norm(sub(f(t1 - e), p3))
    except ValueError:
        out.append((p0, lerp(p0, p3, 1 / 3), lerp(p0, p3, 2 / 3), p3))
        return
    n = 12
    ts = [t0 + (t1 - t0) * k / n for k in range(n + 1)]
    pts = [f(t) for t in ts]
    acc = [0.0]
    for i in range(1, len(pts)):
        acc.append(acc[-1] + dist(pts[i - 1], pts[i]))
    chord = acc[-1]
    if chord < 1e-6:
        return
    us = [a / chord for a in acc]
    c00 = c01 = c11 = x0 = x1 = 0.0
    for u, p in zip(us, pts):
        mu = 1 - u
        b0, b1, b2, b3 = mu ** 3, 3 * mu * mu * u, 3 * mu * u * u, u ** 3
        a1, a2 = mul(d0, b1), mul(d1, b2)
        c00 += dot(a1, a1)
        c01 += dot(a1, a2)
        c11 += dot(a2, a2)
        tmp = sub(p, add(mul(p0, b0 + b1), mul(p3, b2 + b3)))
        x0 += dot(a1, tmp)
        x1 += dot(a2, tmp)
    det = c00 * c11 - c01 * c01
    seg_len = dist(p0, p3)
    if abs(det) > 1e-9:
        al1 = (x0 * c11 - x1 * c01) / det
        al2 = (c00 * x1 - c01 * x0) / det
    else:
        al1 = al2 = -1
    if al1 < seg_len * 1e-3 or al2 < seg_len * 1e-3 or al1 > chord or al2 > chord:
        al1 = al2 = seg_len / 3
    cur = (p0, add(p0, mul(d0, al1)), add(p3, mul(d1, al2)), p3)
    err = max(_closest(cur, p) for p in pts)
    if err > tol and depth < 8:
        tm = (t0 + t1) / 2
        _fit(f, t0, tm, tol, depth + 1, out)
        _fit(f, tm, t1, tol, depth + 1, out)
    else:
        out.append(cur)


def _closest(c, p, n=40):
    best = min(dist(bez(c, i / n), p) for i in range(n + 1))
    return best


def fit(f, t0=0.0, t1=1.0, tol=0.6):
    out = []
    _fit(f, t0, t1, tol, 0, out)
    return out


# ---------------------------------------------------------------- path builder
class PB:
    """Small builder for closed pathops paths."""

    def __init__(self):
        self.path = Path()
        self.pen = self.path.getPen()
        self.open = False

    def m(self, x, y):
        if self.open:
            self.pen.closePath()
        self.pen.moveTo((x, y))
        self.open = True
        self.cur = (x, y)
        return self

    def l(self, x, y):
        if dist(self.cur, (x, y)) > 1e-6:
            self.pen.lineTo((x, y))
        self.cur = (x, y)
        return self

    def c(self, x1, y1, x2, y2, x, y):
        self.pen.curveTo((x1, y1), (x2, y2), (x, y))
        self.cur = (x, y)
        return self

    def z(self):
        self.pen.closePath()
        self.open = False
        return self

    def done(self):
        if self.open:
            self.z()
        p = self.path
        p.simplify(fix_winding=True)
        return p


def rect(x0, y0, x1, y1):
    return PB().m(x0, y0).l(x1, y0).l(x1, y1).l(x0, y1).done()


def poly(*pts):
    b = PB().m(*pts[0])
    for p in pts[1:]:
        b.l(*p)
    return b.done()


def ellipse(cx, cy, rx, ry):
    k = K
    return (PB().m(cx + rx, cy)
            .c(cx + rx, cy + ry * k, cx + rx * k, cy + ry, cx, cy + ry)
            .c(cx - rx * k, cy + ry, cx - rx, cy + ry * k, cx - rx, cy)
            .c(cx - rx, cy - ry * k, cx - rx * k, cy - ry, cx, cy - ry)
            .c(cx + rx * k, cy - ry, cx + rx, cy - ry * k, cx + rx, cy)
            .done())


def union(paths):
    acc = Path()
    pen = acc.getPen()
    for p in paths:
        p.draw(pen)
    acc.simplify(fix_winding=True)
    return acc


def clip(path, x0, y0, x1, y1):
    return pathops.op(path, rect(x0, y0, x1, y1), PathOp.INTERSECTION)


def cut(path, other):
    return pathops.op(path, other, PathOp.DIFFERENCE)


# ---------------------------------------------------------------- strokes
def nib(thick, thin, angle=20.0, power=1.6):
    """Width as a function of stroke direction: thinnest when the stroke
    travels along `angle` (degrees), thickest across it."""
    a = math.radians(angle)
    ca = math.cos(a)

    def w(theta):
        v = min(abs(math.sin(theta - a)) / ca, 1.0)
        return thin + (thick - thin) * v ** power

    return w


def ramp(*stops):
    """Piecewise-linear width multiplier over the stroke length (0..1).
    stops: (s, multiplier) pairs."""

    def f(s):
        if s <= stops[0][0]:
            return stops[0][1]
        for (s0, m0), (s1, m1) in zip(stops, stops[1:]):
            if s <= s1:
                u = (s - s0) / (s1 - s0)
                u = u * u * (3 - 2 * u)  # smoothstep
                return m0 + (m1 - m0) * u
        return stops[-1][1]

    return f


def stroke(sk, width, profile=None, cap0="flat", cap1="flat"):
    segs = sk.segs
    lens = [seglen(s) for s in segs]
    total = sum(lens)
    cum = [0.0]
    for ln in lens:
        cum.append(cum[-1] + ln)

    def w_at(i, t):
        d = tangent(segs[i], t)
        w = width(math.atan2(d[1], d[0])) if callable(width) else width
        if profile is not None:
            w *= profile((cum[i] + lens[i] * t) / total)
        return w

    def off(i, side):
        def f(t):
            p = bez(segs[i], t)
            d = tangent(segs[i], t)
            h = w_at(i, t) / 2 * side
            return (p[0] - d[1] * h, p[1] + d[0] * h)
        return f

    left, right = [], []
    for i in range(len(segs)):
        left += fit(off(i, 1))
        right += fit(off(i, -1))

    b = PB().m(*left[0][0])
    for s in left:
        b.l(*s[0])
        b.c(*s[1], *s[2], *s[3])
    end = segs[-1][3]
    if cap1 == "round":
        _round_cap(b, end, tangent(segs[-1], 1.0), w_at(len(segs) - 1, 1.0) / 2)
    b.l(*right[-1][3])
    for s in reversed(right):
        b.l(*s[3])
        b.c(*s[2], *s[1], *s[0])
    if cap0 == "round":
        d = tangent(segs[0], 0.0)
        _round_cap(b, segs[0][0], (-d[0], -d[1]), w_at(0, 0.0) / 2)
    b.l(*left[0][0])
    return b.done()


def _round_cap(b, e, d, r):
    n = (-d[1], d[0])
    lft = add(e, mul(n, r))
    rgt = sub(e, mul(n, r))
    mid = add(e, mul(d, r))
    b.l(*lft)
    c1 = add(lft, mul(d, r * K))
    c2 = add(mid, mul(n, r * K))
    b.c(*c1, *c2, *mid)
    c1 = sub(mid, mul(n, r * K))
    c2 = add(rgt, mul(d, r * K))
    b.c(*c1, *c2, *rgt)


def line_stroke(p0, p1, w):
    """Constant-width straight stroke with flat (perpendicular) ends."""
    d = norm(sub(p1, p0))
    n = (-d[1] * w / 2, d[0] * w / 2)
    return poly(add(p0, n), add(p1, n), sub(p1, n), sub(p0, n))


def diag(p0, p1, w, ylo, yhi, ext=80):
    """Straight stroke between two points, extended past them and cut by
    horizontal lines at ylo / yhi so the ends are horizontal."""
    d = norm(sub(p1, p0))
    a = sub(p0, mul(d, ext))
    b = add(p1, mul(d, ext))
    return clip(line_stroke(a, b, w), -2000, ylo, 4000, yhi)


def x_at(p0, p1, y):
    """x of the line p0-p1 at height y."""
    if abs(p1[1] - p0[1]) < 1e-9:
        return p0[0]
    return p0[0] + (p1[0] - p0[0]) * (y - p0[1]) / (p1[1] - p0[1])
