"""Roman lowercase."""
from engine import Sk, clip, cut, ellipse, poly, ramp, rect, stroke
from engine import union
from parts import (ASC, DESC, H, O, S, WA, WR, XH, dot, drop, dstroke,
                   edge_fn, foot, head, ring, slab, stem, vee, vterm)

G = {}

# sidebearings
SS = 24    # from serif tip
RD = 40    # from round extreme
DG = 14    # diagonal with serif


def g(name, code, lsb, rsb):
    def deco(fn):
        G[name] = (code, fn, lsb, rsb)
        return fn
    return deco


TOP = XH + O - 19          # centre line of a round top (outer edge = XH+O)
BOT = -O + 19
THIN_IN = ramp((0, 0.42), (0.2, 1.0))   # arch emerging from a stem


def arch(x0, x1, top=XH, y_end=40, bias=18):
    """Branching arch from a stem at x0 down into a stem at x1."""
    tx = (x0 + x1) / 2 + bias
    ty = top + O - 19
    sk = Sk(x0 + 4, top - 140).c(x0 + 22, top - 70, tx - 100, ty, tx, ty)
    sk.hv(x1, top - 170, 0.56).l(x1, y_end)
    return stroke(sk, WA, THIN_IN)


def bowl_right(x0, x1, top=XH):
    """Bowl attached to a stem on its left (b, p)."""
    tx = (x0 + x1) / 2 + 10
    sk = Sk(x0 + 4, top - 135).c(x0 + 24, top - 60, tx - 105, TOP, tx, TOP)
    sk.hv(x1, XH / 2, 0.56).vh(tx - 15, BOT, 0.56)
    sk.c(tx - 90, BOT, x0 + 20, 25, x0 + 4, 70)
    return stroke(sk, WR, ramp((0, 0.45), (0.18, 1.0), (0.85, 1.0), (1, 0.5)))


def bowl_left(x0, x1, top=XH, low=58):
    """Bowl attached to a stem on its right (d, q)."""
    tx = (x0 + x1) / 2 - 5
    sk = Sk(x1 - 4, top - 78).c(x1 - 30, top - 20, tx + 70, TOP, tx, TOP)
    sk.hv(x0, XH / 2, 0.56).vh(tx + 12, BOT, 0.56)
    sk.c(tx + 95, BOT, x1 - 20, 25, x1 - 4, low + 40)
    return stroke(sk, WR, ramp((0, 0.5), (0.18, 1.0), (0.82, 1.0), (1, 0.45)))


@g("n", "n", SS, SS)
def n():
    x0, x1 = 0, 300
    return [stem(x0, 0, XH - 40), head(x0, XH), foot(x0),
            arch(x0, x1), foot(x1)]


@g("m", "m", SS, SS)
def m():
    x0, x1, x2 = 0, 262, 524
    return [stem(x0, 0, XH - 40), head(x0, XH), foot(x0),
            arch(x0, x1, bias=10), foot(x1), arch(x1, x2, bias=10), foot(x2)]


@g("h", "h", SS, SS)
def h():
    x0, x1 = 0, 300
    return [stem(x0, 0, ASC - 40), head(x0, ASC), foot(x0),
            arch(x0, x1), foot(x1)]


@g("u", "u", SS, SS)
def u():
    x0, x1 = 0, 296
    tx = (x0 + x1) / 2 - 14
    sk = Sk(x0, XH - 40).l(x0, 175).vh(tx, BOT, 0.56)
    sk.c(tx + 100, BOT, x1 - 22, 70, x1 - 4, 140)
    return [head(x0, XH), stroke(sk, WA, ramp((0, 1), (0.8, 1), (1, 0.42))),
            stem(x1, 0, XH - 40), head(x1, XH), foot(x1, ll=0, lr=44)]


@g("i", "i", SS, SS)
def i():
    return [stem(0, 0, XH - 40), head(0, XH), foot(0), dot(-4, XH + 178)]


@g("dotlessi", 0x0131, SS, SS)
def dotlessi():
    return [stem(0, 0, XH - 40), head(0, XH), foot(0)]


@g("j", "j", -40, SS)
def j():
    sk = Sk(0, XH - 40).l(0, -40).c(0, -150, -40, DESC + O + 17, -105, DESC + O + 17)
    return [stroke(sk, WA, ramp((0, 1), (0.7, 1), (1, 0.7))), head(0, XH),
            drop(-118, DESC + 60, 38), dot(-4, XH + 178)]


@g("l", "l", SS, SS)
def l_():
    return [stem(0, 0, ASC - 40), head(0, ASC), foot(0)]


@g("o", "o", RD, RD)
def o():
    rx, ry = 182, (XH + 2 * O) / 2 - 19
    return [ring(rx, XH / 2, rx, ry, WR)]


@g("c", "c", RD, 22)
def c():
    cx, cy, rx, ry = 182, XH / 2, 175, (XH + 2 * O) / 2 - 19
    sk = Sk(cx + rx + 6, cy + 92).c(cx + rx - 22, cy + ry - 5, cx + 80, TOP, cx, TOP)
    sk.hv(cx - rx, cy, 0.56).vh(cx + 15, BOT, 0.56)
    sk.c(cx + 95, BOT, cx + rx - 30, 30, cx + rx, 80)
    st = stroke(sk, WR, ramp((0, 1.15), (0.2, 1.0), (0.85, 1.0), (1, 0.7)))
    return vterm(st, cx + rx - 10, "left", "up")


@g("e", "e", RD, 30)
def e():
    cx, cy, rx, ry = 180, XH / 2, 178, (XH + 2 * O) / 2 - 19
    yb = 262
    sk = Sk(cx + rx - 6, yb).c(cx + rx - 6, cy + ry - 30, cx + 85, TOP, cx, TOP)
    sk.hv(cx - rx, cy, 0.56).vh(cx + 15, BOT, 0.56)
    sk.c(cx + 95, BOT, cx + rx - 30, 30, cx + rx, 85)
    bar = rect(cx - rx, yb - 3, cx + rx - 6 + 30, yb + 27)
    return [stroke(sk, nib(S * 1.02, H), ramp((0, 1.0), (0.85, 1.0), (1, 0.7))), bar]


@g("a", "a", 34, 14)
def a():
    x1 = 296
    top = Sk(56, 352).c(66, 420, 120, TOP, 182, TOP).hv(x1, XH - 160, 0.56).l(x1, 40)
    bowl = Sk(x1, 262).c(190, 252, 52, 220, 52, 118)
    bowl.c(52, 45, 100, BOT, 160, BOT).c(220, BOT, 262, 40, x1, 92)
    return [stroke(top, WA, ramp((0, 0.6), (0.2, 1.0))), drop(76, 352, 42),
            stroke(bowl, WR, ramp((0, 0.55), (0.15, 1), (0.85, 1), (1, 0.55))),
            foot(x1, ll=0, lr=36)]


@g("b", "b", SS, RD)
def b():
    x0, x1 = 0, 330
    return [stem(x0, 30, ASC - 40), head(x0, ASC), foot(x0, ll=36, lr=0),
            bowl_right(x0, x1)]


@g("p", "p", SS, RD)
def p():
    x0, x1 = 0, 330
    return [stem(x0, DESC, XH - 40), head(x0, XH), foot(x0, y=DESC),
            bowl_right(x0, x1)]


@g("d", "d", RD, SS)
def d():
    x0, x1 = 0, 320
    return [stem(x1, 0, ASC - 40), head(x1, ASC), foot(x1, ll=0, lr=44),
            bowl_left(x0, x1)]


@g("q", "q", RD, SS)
def q():
    x0, x1 = 0, 320
    spur = poly((x1 - S / 2, XH - 60), (x1 + S / 2, XH - 60), (x1 + S / 2 + 18, XH + 16),
                (x1 - S / 2, XH - 8))
    return [stem(x1, DESC, XH - 40), spur, foot(x1, y=DESC),
            bowl_left(x0, x1, low=50)]


@g("g", "g", 34, 20)
def g_():
    cx = 168
    upper = ring(cx, 312, 124, 136, WR)
    ear = Sk(cx + 60, XH - 34).c(cx + 100, XH - 10, cx + 140, XH - 2, cx + 178, XH + 6)
    ear_drop = drop(cx + 182, XH - 4, 22)
    link = Sk(cx - 50, 196).c(cx - 108, 160, cx - 112, 92, cx - 50, 66)
    link.c(cx - 20, 56, cx + 20, 52, cx + 60, 52)
    lower = ring(cx + 22, -72, 178, 124, WR)
    return [upper, stroke(ear, 32), ear_drop, stroke(link, nib(S * 0.95, H)), lower]


@g("r", "r", SS, 10)
def r():
    x0 = 0
    arm = Sk(x0 + 4, XH - 135).c(x0 + 24, XH - 62, x0 + 90, TOP, x0 + 150, TOP)
    arm.c(x0 + 185, TOP, x0 + 205, XH - 10, x0 + 215, XH - 28)
    return [stem(x0, 0, XH - 40), head(x0, XH), foot(x0, ll=46, lr=58),
            stroke(arm, WA, ramp((0, 0.42), (0.25, 1))), drop(x0 + 200, XH - 52, 40)]


@g("s", "s", 34, 34)
def s():
    sk = Sk(292, 340).c(276, 420, 222, TOP, 160, TOP).c(98, TOP, 56, 402, 56, 345)
    sk.c(56, 280, 110, 252, 162, 230).c(232, 200, 286, 170, 286, 108)
    sk.c(286, 40, 228, BOT, 158, BOT).c(92, BOT, 40, 40, 24, 125)
    st = stroke(sk, nib(S * 1.02, H), ramp((0, 1.1), (0.15, 1), (0.85, 1), (1, 1.1)))
    out = vterm(st, 282, "left", "up", bl=16, reach=50)
    return vterm(union(out), 36, "right", "down", bl=16, reach=50)


@g("t", "t", 18, 14)
def t():
    x0 = 0
    sk = Sk(x0, XH + 60).l(x0, 130).vh(x0 + 92, BOT, 0.56)
    sk.c(x0 + 135, BOT, x0 + 168, 30, x0 + 186, 70)
    top = poly((x0 - 60, XH + 20), (x0 + 60, XH + 20), (x0 + S / 2, 585), (x0 - S / 2 - 4, 548))
    sh = clip(top, x0 - S / 2, XH, x0 + S / 2, 600)
    bar = rect(x0 - 105, XH - 30, x0 + 160, XH)
    return [stroke(sk, WA, ramp((0, 1), (0.82, 1), (1, 0.6))), sh, bar]


@g("f", "f", SS, -18)
def f():
    x0 = 0
    sk = Sk(x0, 60).l(x0, ASC - 150).c(x0, ASC - 60, x0 + 50, ASC + O - 19, x0 + 120, ASC + O - 19)
    sk.c(x0 + 160, ASC + O - 19, x0 + 190, ASC - 20, x0 + 200, ASC - 38)
    bar = rect(x0 - 110, XH - 30, x0 + 150, XH)
    return [stroke(sk, WA, ramp((0, 1), (0.6, 1), (0.8, 0.85), (1, 1))), foot(x0, ll=46, lr=62),
            bar, drop(x0 + 186, ASC - 60, 40)]


@g("k", "k", SS, DG)
def k():
    x0 = 0
    arm_t = (x0 + 238, XH)
    arm_b = (x0 + 20, 150)
    arm = dstroke(arm_t[0], XH, arm_b[0], arm_b[1], 40)
    arm = clip(arm, x0, 0, 1000, XH)
    leg_t = (x0 + 95, 268)
    leg_b = (x0 + 278, 0)
    leg = dstroke(leg_t[0], leg_t[1], leg_b[0], 0, 98)
    al = edge_fn((arm_t[0] - 20, XH), (arm_b[0] - 20, arm_b[1]))
    ar = edge_fn((arm_t[0] + 20, XH), (arm_b[0] + 20, arm_b[1]))
    ll = edge_fn((leg_t[0] - 49, leg_t[1]), (leg_b[0] - 49, 0))
    lr = edge_fn((leg_t[0] + 49, leg_t[1]), (leg_b[0] + 49, 0))
    return [stem(x0, 0, ASC - 40), head(x0, ASC), foot(x0),
            arm, slab(al, ar, XH, 44, 40, t=14, br=34, up=False),
            leg, slab(ll, lr, 0, 30, 40, t=15, br=36)]


def vtop(path, edges, l=True, r=True, y=XH, cap=False):
    from parts import slab as sl
    t, br = (19, 46) if cap else (14, 34)
    lw, rw = (50, 50) if cap else (40, 40)
    out = [path]
    if l:
        out.append(sl(edges["lo"], edges["li"], y, lw, rw * 0.8, t=t, br=br, up=False))
    if r:
        out.append(sl(edges["ri"], edges["ro"], y, lw * 0.8, rw, t=t, br=br, up=False))
    return out


@g("v", "v", DG, DG)
def v():
    path, e = vee(0, 360, 94, 36, XH, 182, -8)
    return vtop(path, e)


@g("w", "w", DG, DG)
def w():
    p1, e1 = vee(0, 280, 92, 34, XH, 142, -8)
    p2, e2 = vee(250, 540, 92, 34, XH, 400, -8)
    from parts import slab as sl
    return [p1, p2,
            sl(e1["lo"], e1["li"], XH, 40, 32, t=14, br=34, up=False),
            sl(e1["ri"], e2["li"], XH, 30, 30, t=14, br=34, up=False),
            sl(e2["ri"], e2["ro"], XH, 32, 40, t=14, br=34, up=False)]


@g("y", "y", DG, DG)
def y_():
    xl, xr = 0, 352
    path, e = vee(xl, xr, 94, 36, XH, 182, -4, flat=6)
    # continue the right stroke below the baseline
    ro, ri = e["ro"], e["ri"]
    yb = -130
    tail = poly((ri(0), 0), (ro(0) + 6, 0), (ro(yb), yb), (ri(yb), yb))
    xc = (ro(yb) + ri(yb)) / 2
    sk = Sk(xc, yb + 10).c(xc - 25, yb - 60, xc - 60, DESC + O + 17, xc - 110, DESC + O + 17)
    return vtop(path, e) + [tail, stroke(sk, nib(46, 26), ramp((0, 1), (1, 0.9))),
                            drop(xc - 128, DESC + 54, 38)]


@g("x", "x", DG, DG)
def x():
    a = dstroke(10, XH, 330, 0, 92)
    b_ = dstroke(330, XH, 10, 0, 36)
    from parts import slab as sl
    ae_l = edge_fn((10 - 46, XH), (330 - 46, 0))
    ae_r = edge_fn((10 + 46, XH), (330 + 46, 0))
    be_l = edge_fn((330 - 18, XH), (10 - 18, 0))
    be_r = edge_fn((330 + 18, XH), (10 + 18, 0))
    return [a, b_,
            sl(ae_l, ae_r, XH, 40, 30, t=14, br=34, up=False),
            sl(be_l, be_r, XH, 30, 40, t=14, br=34, up=False),
            sl(ae_l, ae_r, 0, 30, 42, t=14, br=34),
            sl(be_l, be_r, 0, 42, 30, t=14, br=34)]


@g("z", "z", 30, 30)
def z():
    w = 330
    top = rect(0, XH - 28, w, XH)
    bot = rect(0, 0, w + 10, 32)
    dia = clip(dstroke(w - 48, XH, 48, 0, 96), -10, 0, w + 20, XH)
    beak_t = poly((0, XH), (26, XH), (20, XH - 28), (4, XH - 120))
    beak_b = poly((w + 10, 0), (w - 16, 0), (w - 16, 32), (w + 6, 118))
    return [top, bot, dia, beak_t, beak_b]


from engine import nib  # noqa: E402  (used in glyph bodies above)
