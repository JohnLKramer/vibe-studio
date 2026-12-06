"""Italic lowercase: a true cursive (chancery) design, not a slanted roman.
Drawn upright here; build.py slants the finished outlines by 9 degrees.
Differences from the roman: narrower, single-storey a and g, arches that
branch low from the stem, exit flicks instead of foot serifs, descending f.
"""
from engine import Sk, clip, nib, poly, ramp, rect, stroke, union
from parts import ASC, DESC, O, XH, dot, drop, dstroke, edge_fn, ring, slab, vee, vterm
from parts import head as _head
from parts import stem as _stem

G = {}
S = 76
H = 22
WA = nib(S, H, angle=24)
WR = nib(S * 1.06, H, angle=24)
TOP = XH + O - 18
BOT = -O + 18
SB = 18    # straight side
RD = 24    # round side
FL = -2    # side with an exit flick (flicks reach into the next letter)


def g(name, code, lsb, rsb):
    def deco(fn):
        G[name] = (code, fn, lsb, rsb)
        return fn
    return deco


def stem(x, y0, y1):
    return _stem(x, y0, y1, S)


def head(x, top):
    return _head(x, top, S, ln=40, drop=30)


def flick(x, top=XH - 40, reach=105):
    """Stem coming down to the baseline and turning out to the right."""
    sk = Sk(x, top).l(x, 120).vh(x + 62, BOT, 0.6).c(x + 85, BOT, x + reach - 10, 30, x + reach, 70)
    return stroke(sk, WA, ramp((0, 1), (0.75, 1), (1, 0.55)))


def foot_plain(x, y=0):
    return slab(x - S / 2, x + S / 2, y, 34, 34, t=16, br=36)


def arch(x0, x1, top=XH):
    """Low-branching arch with an acute join, typical of chancery hands."""
    tx = (x0 + x1) / 2 + 22
    sk = Sk(x0 + 2, top - 250).c(x0 + 20, top - 120, tx - 80, TOP, tx, TOP)
    sk.hv(x1, top - 150, 0.6)
    return stroke(sk, WA, ramp((0, 0.35), (0.3, 1)))


def bowl(x0, x1, top=XH):
    """Oval bowl closing into a stem on its right (a, d, g, q)."""
    tx = (x0 + x1) / 2 + 10
    sk = Sk(x1 - 2, top - 70).c(x1 - 30, top - 10, tx + 60, TOP, tx, TOP)
    sk.c(tx - 120, TOP, x0, 300, x0, 170).c(x0, 60, x0 + 50, BOT, x0 + 110, BOT)
    sk.c(x0 + 180, BOT, x1 - 30, 90, x1 - 2, 220)
    return stroke(sk, WR, ramp((0, 0.45), (0.15, 1), (0.85, 1), (1, 0.45)))


@g("n", "n", SB, FL)
def n():
    x0, x1 = 0, 250
    return [stem(x0, 0, XH - 40), head(x0, XH), arch(x0, x1), flick(x1, XH - 150)]


@g("m", "m", SB, FL)
def m():
    x0, x1, x2 = 0, 230, 460
    return [stem(x0, 0, XH - 40), head(x0, XH), arch(x0, x1), stem(x1, 0, XH - 150),
            arch(x1, x2), flick(x2, XH - 150)]


@g("h", "h", SB, FL)
def h():
    x0, x1 = 0, 250
    return [stem(x0, 0, ASC - 40), head(x0, ASC), arch(x0, x1), flick(x1, XH - 150)]


@g("u", "u", SB, FL)
def u():
    x0, x1 = 0, 250
    tx = (x0 + x1) / 2 - 16
    sk = Sk(x0, XH - 40).l(x0, 180).vh(tx, BOT, 0.6).c(tx + 90, BOT, x1 - 10, 120, x1 - 2, 230)
    return [head(x0, XH), stroke(sk, WA, ramp((0, 1), (0.7, 1), (1, 0.4))),
            head(x1, XH), flick(x1)]


@g("i", "i", SB, FL)
def i():
    return [head(0, XH), flick(0), dot(10, XH + 170, 44)]


@g("dotlessi", 0x0131, SB, FL)
def dotlessi():
    return [head(0, XH), flick(0)]


@g("j", "j", -70, SB)
def j():
    sk = Sk(0, XH - 40).l(0, -40).c(0, -150, -40, DESC + O + 17, -100, DESC + O + 17)
    return [stroke(sk, WA, ramp((0, 1), (0.7, 1), (1, 0.7))), head(0, XH),
            drop(-112, DESC + 58, 36), dot(10, XH + 170, 44)]


@g("l", "l", SB, FL)
def l_():
    return [head(0, ASC), flick(0, ASC - 40)]


@g("o", "o", RD, RD)
def o():
    rx, ry = 160, (XH + 2 * O) / 2 - 18
    return [ring(rx, XH / 2, rx, ry, WR)]


@g("c", "c", RD, 20)
def c():
    cx, cy, rx = 160, XH / 2, 152
    sk = Sk(cx + rx + 4, cy + 100).c(cx + rx - 20, TOP - 10, cx + 70, TOP, cx, TOP)
    sk.hv(cx - rx, cy, 0.58).vh(cx + 15, BOT, 0.58)
    sk.c(cx + 85, BOT, cx + rx - 25, 30, cx + rx + 5, 85)
    st = stroke(sk, WR, ramp((0, 1.15), (0.2, 1.0), (0.85, 1.0), (1, 0.6)))
    return vterm(st, cx + rx - 8, "left", "up", bl=16, reach=48)


@g("e", "e", RD, 24)
def e():
    cx, cy, rx = 158, XH / 2, 152
    yb = 250
    # the eye is closed by a diagonal hairline: a cursive e
    sk = Sk(cx - rx + 10, yb - 20).c(cx - 20, yb, cx + rx - 10, 300, cx + rx - 10, 360)
    sk.c(cx + rx - 10, 420, cx + 60, TOP, cx - 10, TOP)
    sk.c(cx - 110, TOP, cx - rx, 340, cx - rx, cy).c(cx - rx, 90, cx - 70, BOT, cx + 15, BOT)
    sk.c(cx + 85, BOT, cx + rx - 25, 30, cx + rx + 5, 85)
    return [stroke(sk, WR, ramp((0, 0.35), (0.12, 0.6), (0.3, 1), (0.88, 1), (1, 0.6)))]


@g("a", "a", RD, FL)
def a():
    x0, x1 = 0, 270
    return [bowl(x0, x1), stem(x1, 150, XH + O - 4), flick(x1, 160)]


@g("d", "d", RD, FL)
def d():
    x0, x1 = 0, 270
    return [bowl(x0, x1), head(x1, ASC), stem(x1, 150, ASC - 40), flick(x1, 160)]


@g("g", "g", RD, SB)
def g_():
    x0, x1 = 0, 270
    sk = Sk(x1, XH - 20).l(x1, -60).c(x1, -170, x1 - 60, DESC + O + 17, x1 - 140, DESC + O + 17)
    sk.c(x1 - 200, DESC + O + 17, x1 - 240, DESC + 40, x1 - 250, DESC + 70)
    return [bowl(x0, x1), stem(x1, 150, XH + O - 4),
            stroke(sk, WA, ramp((0, 1), (0.6, 1), (1, 0.6))), drop(x1 - 238, DESC + 72, 36)]


@g("q", "q", RD, SB)
def q():
    x0, x1 = 0, 270
    return [bowl(x0, x1), stem(x1, DESC, XH + O - 4), foot_plain(x1, DESC)]


@g("b", "b", SB, RD)
def b():
    x0, x1 = 0, 280
    tx = (x0 + x1) / 2 + 10
    sk = Sk(x0 + 2, XH - 240).c(x0 + 20, XH - 90, tx - 80, TOP, tx, TOP)
    sk.c(tx + 100, TOP, x1, 330, x1, 220).c(x1, 90, tx + 30, BOT, tx - 30, BOT)
    sk.c(tx - 80, BOT, x0 + 20, 25, x0 + 2, 60)
    return [stem(x0, 30, ASC - 40), head(x0, ASC),
            stroke(sk, WR, ramp((0, 0.35), (0.25, 1), (0.88, 1), (1, 0.5)))]


@g("p", "p", SB, RD)
def p():
    x0, x1 = 0, 280
    tx = (x0 + x1) / 2 + 10
    sk = Sk(x0 + 2, XH - 240).c(x0 + 20, XH - 90, tx - 80, TOP, tx, TOP)
    sk.c(tx + 100, TOP, x1, 330, x1, 220).c(x1, 90, tx + 30, BOT, tx - 30, BOT)
    sk.c(tx - 80, BOT, x0 + 20, 25, x0 + 2, 60)
    return [stem(x0, DESC, XH - 40), head(x0, XH), foot_plain(x0, DESC),
            stroke(sk, WR, ramp((0, 0.35), (0.25, 1), (0.88, 1), (1, 0.5)))]


@g("r", "r", SB, 4)
def r():
    arm = Sk(2, XH - 230).c(20, XH - 100, 70, TOP, 130, TOP).c(160, TOP, 180, XH - 10, 190, XH - 26)
    return [stem(0, 0, XH - 40), head(0, XH), stroke(arm, WA, ramp((0, 0.35), (0.35, 1))),
            drop(176, XH - 46, 36)]


@g("s", "s", 30, 30)
def s():
    sk = Sk(252, 340).c(240, 420, 196, TOP, 140, TOP).c(84, TOP, 48, 402, 48, 348)
    sk.c(48, 285, 96, 255, 142, 232).c(204, 202, 254, 172, 254, 110)
    sk.c(254, 42, 202, BOT, 138, BOT).c(80, BOT, 34, 40, 20, 120)
    st = stroke(sk, nib(S, H, angle=24), ramp((0, 1.1), (0.15, 1), (0.85, 1), (1, 1.1)))
    out = vterm(st, 244, "left", "up", bl=14, reach=44)
    return vterm(union(out), 30, "right", "down", bl=14, reach=44)


@g("t", "t", 20, 10)
def t():
    sk = Sk(0, XH + 50).l(0, 120).vh(62, BOT, 0.6).c(85, BOT, 110, 30, 120, 70)
    top = poly((-60, XH + 20), (60, XH + 20), (S / 2, 570), (-S / 2 - 4, 535))
    sh = clip(top, -S / 2, XH, S / 2, 600)
    return [stroke(sk, WA, ramp((0, 1), (0.8, 1), (1, 0.55))), sh, rect(-90, XH - 28, 140, XH)]


@g("f", "f", -95, -75)
def f():
    """Descending chancery f."""
    sk = Sk(-40, DESC + O + 17).c(20, DESC + O + 17, 40, DESC + 60, 40, -40)
    sk.l(40, ASC - 140).c(40, ASC - 50, 90, ASC + O - 18, 160, ASC + O - 18)
    sk.c(195, ASC + O - 18, 220, ASC - 20, 228, ASC - 36)
    return [stroke(sk, WA, ramp((0, 0.5), (0.15, 1), (0.85, 1), (1, 1))),
            drop(-52, DESC + 58, 36), drop(216, ASC - 56, 36), rect(-60, XH - 28, 170, XH)]


@g("k", "k", SB, FL)
def k():
    loop = Sk(2, 120).c(60, 260, 130, TOP, 190, TOP).c(240, TOP, 260, 410, 250, 380)
    loop.c(240, 320, 160, 270, 40, 250)
    leg = Sk(120, 262).c(170, 250, 190, 200, 190, 130).vh(240, BOT, 0.6).c(260, BOT, 280, 40, 290, 70)
    return [stem(0, 0, ASC - 40), head(0, ASC), stroke(loop, WA, ramp((0, 0.4), (0.3, 1), (1, 0.6))),
            stroke(leg, WA, ramp((0, 0.6), (0.3, 1), (0.8, 1), (1, 0.55)))]


@g("v", "v", 20, 16)
def v():
    sk = Sk(0, XH - 40).l(0, 300).c(0, 150, 80, 40, 150, BOT).c(220, 80, 260, 240, 260, 340)
    sk.c(260, 400, 240, XH, 220, XH + 4)
    return [head(0, XH), stroke(sk, WA, ramp((0, 1), (0.45, 1), (0.6, 0.5), (1, 0.5)))]


@g("w", "w", 20, 16)
def w():
    sk1 = Sk(0, XH - 40).l(0, 300).c(0, 150, 60, 40, 120, BOT).c(170, 60, 200, 200, 205, 330)
    sk2 = Sk(205, 330).l(205, 250).c(210, 150, 260, 40, 320, BOT).c(380, 80, 410, 240, 410, 340)
    sk2.c(410, 400, 390, XH, 370, XH + 4)
    return [head(0, XH), head(205, XH), stem(205, 280, XH - 40),
            stroke(sk1, WA, ramp((0, 1), (0.6, 1), (0.75, 0.5), (1, 0.6))),
            stroke(sk2, WA, ramp((0, 1), (0.45, 1), (0.6, 0.5), (1, 0.5)))]


@g("y", "y", SB, 20)
def y_():
    x0, x1 = 0, 250
    tx = (x0 + x1) / 2 - 16
    sk = Sk(x0, XH - 40).l(x0, 180).vh(tx, BOT, 0.6).c(tx + 90, BOT, x1 - 10, 120, x1 - 2, 230)
    tail = Sk(x1, XH - 40).l(x1, -60).c(x1, -170, x1 - 60, DESC + O + 17, x1 - 140, DESC + O + 17)
    tail.c(x1 - 200, DESC + O + 17, x1 - 240, DESC + 40, x1 - 250, DESC + 70)
    return [head(x0, XH), stroke(sk, WA, ramp((0, 1), (0.7, 1), (1, 0.4))), head(x1, XH),
            stroke(tail, WA, ramp((0, 1), (0.6, 1), (1, 0.6))), drop(x1 - 238, DESC + 72, 36)]


@g("x", "x", 16, 16)
def x():
    a = Sk(-10, XH - 50).c(40, XH, 80, XH - 30, 100, XH - 120).l(190, 120)
    a.c(210, 30, 250, -10, 300, 50)
    b_ = dstroke(290, XH, 10, 0, 34)
    return [stroke(a, nib(S * 1.05, H, angle=24), ramp((0, 0.5), (0.25, 1), (0.8, 1), (1, 0.5))), b_]


@g("z", "z", 26, 26)
def z():
    wd = 290
    top = rect(10, XH - 26, wd, XH)
    bot = rect(0, 0, wd, 30)
    dia = clip(dstroke(wd - 44, XH, 44, 0, 88), -10, 0, wd + 20, XH)
    return [top, bot, dia, poly((10, XH), (30, XH), (26, XH - 26), (0, XH - 90)),
            poly((wd, 0), (wd - 20, 0), (wd - 20, 30), (wd + 4, 100))]
