"""Metrics and reusable letter parts (stems, serifs, diagonals, rings)."""
import math

from engine import (PB, Sk, add, bez, ellipse, fit, mul, norm, poly, rect,
                    stroke, sub, tangent, x_at, nib, union)

UPM = 1000
XH = 450       # x-height
CAP = 650      # cap height
ASC = 712      # ascender (b d h k l)
DESC = -222    # descender
O = 11         # overshoot for round forms

S = 80         # lowercase stem
H = 25         # lowercase hairline
CS = 88        # capital stem
CH = 30        # capital hairline

WA = nib(S, H)            # arches and straight-ish curves
WR = nib(S * 1.08, H)     # round bowls (optically heavier)
WC = nib(CS * 1.08, CH)   # capital bowls
WCA = nib(CS, CH)


def stem(x, y0, y1, w=S):
    return rect(x - w / 2, y0, x + w / 2, y1)


def _lin(v):
    return v if callable(v) else (lambda y, v=v: v)


def slab(xl, xr, y, ll=46, lr=46, t=18, br=44, up=True):
    """Bracketed slab serif. xl/xr are the stem edges (numbers, or
    functions of height for diagonal stems). `up` means the serif sits on
    the line y and the stem rises from it (a foot serif)."""
    s = 1 if up else -1
    fl, fr = _lin(xl), _lin(xr)
    y_t, y_b, y_in = y + s * t, y + s * br, y + s * (br + 30)
    b = PB()
    xa = fl(y) - ll
    xb = fr(y) + lr
    b.m(xa, y).l(xb, y)
    if lr > 0:
        b.l(xb, y_t)
        xe = fr(y_b)
        b.c(fr(y_t) + lr * 0.30, y_t, xe, y_t + s * (br - t) * 0.30, xe, y_b)
    b.l(fr(y_in), y_in).l(fl(y_in), y_in)
    if ll > 0:
        xe = fl(y_b)
        b.l(xe, y_b)
        b.c(xe, y_t + s * (br - t) * 0.30, fl(y_t) - ll * 0.30, y_t, xa, y_t)
    return b.done()


def foot(x, w=S, ll=46, lr=46, y=0):
    return slab(x - w / 2, x + w / 2, y, ll, lr)


def cfoot(x, w=CS, ll=54, lr=54, y=0):
    return slab(x - w / 2, x + w / 2, y, ll, lr, t=19, br=50)


def chead(x, w=CS, ll=50, lr=50, y=CAP):
    return slab(x - w / 2, x + w / 2, y, ll, lr, t=19, br=50, up=False)


def head(x, top, w=S, ln=52, drop=34):
    """Oblique wedge head serif typical of humanist lowercase."""
    xl, xr = x - w / 2, x + w / 2
    tip_t = (xl - ln, top - drop)
    tip_b = (xl - ln, top - drop - 9)
    b = PB().m(xr, top + 4)
    b.l(xr, top - 140).l(xl, top - 140).l(xl, top - 92)
    b.c(xl, top - 66, xl - ln * 0.45, tip_b[1] - 2, *tip_b)
    b.l(*tip_t)
    b.c(xl - ln * 0.4, top - drop + 18, xr - w * 0.5, top + 2, xr, top + 4)
    return b.done()


def dot(x, y, r=47):
    return ellipse(x, y, r * 0.98, r)


def drop(x, y, r=40, ang=0):
    return ellipse(x, y, r, r * 1.08)


def ring(cx, cy, rx, ry, width, k=0.56):
    """Closed elliptical stroke: outer and inner contours."""
    sk = (Sk(cx + rx, cy).vh(cx, cy + ry, k).hv(cx - rx, cy, k)
          .vh(cx, cy - ry, k).hv(cx + rx, cy, k))
    return closed_stroke(sk, width)


def closed_stroke(sk, width):
    import math as _m
    segs = sk.segs

    def side(sgn):
        out = []
        for s in segs:
            def f(t, s=s):
                p = bez(s, t)
                d = tangent(s, t)
                w = width(_m.atan2(d[1], d[0])) if callable(width) else width
                h = w / 2 * sgn
                return (p[0] - d[1] * h, p[1] + d[0] * h)
            out += fit(f)
        return out

    lft, rgt = side(1), side(-1)
    b = PB().m(*lft[0][0])
    for s in lft:
        b.l(*s[0])
        b.c(*s[1], *s[2], *s[3])
    b.z()
    b.m(*rgt[-1][3])
    for s in reversed(rgt):
        b.l(*s[3])
        b.c(*s[2], *s[1], *s[0])
    b.z()
    p = b.path
    p.simplify(fix_winding=True)
    return p


def vterm(path, xcut, keep="left", beak=None, bl=20, reach=62):
    """Cut a stroke end vertically at x=xcut and optionally add a small
    spur ('up' or 'down') on the cut face, as on humanist c, s, C, S."""
    from engine import clip
    if keep == "left":
        p = clip(path, -3000, -3000, xcut, 3000)
        sx = -1
    else:
        p = clip(path, xcut, -3000, 3000, 3000)
        sx = 1
    if beak is None:
        return [p]
    probe = clip(p, xcut - 2, -3000, xcut + 2, 3000)
    _, y0, _, y1 = probe.bounds
    b = PB()
    if beak == "up":
        b.m(xcut, y1 - 34).l(xcut, y1 + bl)
        b.c(xcut + sx * 10, y1 + bl * 0.4, xcut + sx * reach * 0.4, y1 - 2, xcut + sx * reach, y1 - 16)
    else:
        b.m(xcut, y0 + 34).l(xcut, y0 - bl)
        b.c(xcut + sx * 10, y0 - bl * 0.4, xcut + sx * reach * 0.4, y0 + 2, xcut + sx * reach, y0 + 16)
    return [p, b.done()]


def dstroke(xt, yt, xb, yb, hw):
    """Straight diagonal stroke with horizontal ends; hw = horizontal width."""
    return poly((xt - hw / 2, yt), (xt + hw / 2, yt), (xb + hw / 2, yb), (xb - hw / 2, yb))


def edge_fn(p0, p1):
    return lambda y: x_at(p0, p1, y)


def _isect(p1, d1, p2, d2):
    den = d1[0] * d2[1] - d1[1] * d2[0]
    t = ((p2[0] - p1[0]) * d2[1] - (p2[1] - p1[1]) * d2[0]) / den
    return (p1[0] + d1[0] * t, p1[1] + d1[1] * t)


def vee(xl, xr, hwl, hwr, yopen, vx, yv, flat=8):
    """Two diagonals meeting at a vertex (v, A, V, W, M...).
    xl/xr: stroke centres at the open end; hwl/hwr horizontal widths;
    the vertex is at (vx, yv). Returns (path, edges) where edges maps
    'lo','li','ri','ro' to x(y) functions of the outer/inner edges."""
    lo0 = (xl - hwl / 2, yopen)
    li0 = (xl + hwl / 2, yopen)
    ri0 = (xr - hwr / 2, yopen)
    ro0 = (xr + hwr / 2, yopen)
    vl = (vx - flat / 2, yv)
    vr = (vx + flat / 2, yv)
    dl = sub(vl, lo0)
    dr = sub(vr, ro0)
    crotch = _isect(li0, dl, ri0, dr)
    path = poly(lo0, li0, crotch, ri0, ro0, vr, vl)
    edges = {
        "lo": edge_fn(lo0, vl),
        "li": edge_fn(li0, add(li0, dl)),
        "ri": edge_fn(ri0, add(ri0, dr)),
        "ro": edge_fn(ro0, vr),
    }
    return path, edges
