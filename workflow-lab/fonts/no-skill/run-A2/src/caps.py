"""Capitals (shared by Regular and Italic; Italic slants them)."""
from engine import PB, Sk, clip, nib, poly, ramp, rect, stroke, union
from parts import (CAP, CH, CS, O, cfoot, chead, drop, dstroke, edge_fn,
                   ring, slab, stem, vee, vterm)

G = {}
CSB = 28   # serif side
CRD = 42   # round side
CDG = 10   # diagonal

WCB = nib(CS * 1.06, CH, angle=14)   # cap bowls
WCH = nib(CS, CH, angle=14)
TOPC = CAP + O - 18
BOTC = -O + 18


def g(name, lsb, rsb):
    def deco(fn):
        G[name] = (name, fn, lsb, rsb)
        return fn
    return deco


def cstem(x, w=CS):
    return [stem(x, 0, CAP), chead(x, w), cfoot(x, w)]


def beak(x, y, up, w=30, h=70, side=1):
    """Vertical serif at the end of a horizontal arm (E, F, L, T, Z)."""
    s = 1 if up else -1
    b = PB().m(x, y).l(x, y + s * h).l(x - side * 18, y + s * h * 0.75)
    b.c(x - side * 24, y + s * h * 0.4, x - side * 40, y + s * 4, x - side * 70, y)
    return b.done()


def cserif(edges_l, edges_r, y, up, ll=50, lr=50):
    return slab(edges_l, edges_r, y, ll, lr, t=19, br=50, up=up)


@g("A", CDG, CDG)
def A():
    path, e = vee(40, 600, 36, 100, 0, 326, CAP + 10, flat=10)
    bar_y = 205
    bar = rect(e["li"](bar_y + 34) - 5, bar_y, e["ri"](bar_y) + 5, bar_y + 34)
    return [path, bar, cserif(e["lo"], e["li"], 0, True, 52, 40),
            cserif(e["ri"], e["ro"], 0, True, 40, 54)]


@g("B", CSB, 30)
def B():
    x0 = 0
    up = Sk(x0, CAP - 18).l(x0 + 230, CAP - 18).hv(x0 + 378, 500, 0.6).vh(x0 + 240, 350, 0.6).l(x0, 350)
    lo = Sk(x0, 350).l(x0 + 260, 350).hv(x0 + 430, 178, 0.6).vh(x0 + 250, 18, 0.6).l(x0, 18)
    return [stem(x0, 0, CAP), chead(x0, lr=0), cfoot(x0, lr=0),
            stroke(up, WCB), stroke(lo, WCB)]


@g("C", CRD, 24)
def C():
    cx, cy, rx, ry = 320, CAP / 2, 300, (CAP + 2 * O) / 2 - 18
    sk = Sk(cx + rx - 14, cy + 140).c(cx + rx - 40, cy + ry - 10, cx + 150, TOPC, cx + 10, TOPC)
    sk.hv(cx - rx, cy, 0.56).vh(cx + 20, BOTC, 0.56)
    sk.c(cx + 150, BOTC, cx + rx - 30, 30, cx + rx + 10, 120)
    st = stroke(sk, WCB, ramp((0, 1.0), (0.15, 1.0), (0.85, 1.0), (1, 0.9)))
    out = vterm(st, cx + rx - 10, "left", "up", bl=26, reach=70)
    return vterm(union(out), cx + rx - 6, "left", "down", bl=14, reach=50)


@g("D", CSB, CRD)
def D():
    x0 = 0
    sk = Sk(x0, CAP - 18).l(x0 + 230, CAP - 18).hv(x0 + 560, CAP / 2, 0.58).vh(x0 + 230, 18, 0.58).l(x0, 18)
    return [stem(x0, 0, CAP), chead(x0, lr=0), cfoot(x0, lr=0), stroke(sk, WCB)]


@g("E", CSB, 22)
def E():
    x0 = 0
    return [stem(x0, 0, CAP), chead(x0, lr=0), cfoot(x0, lr=0),
            rect(x0, CAP - 34, x0 + 430, CAP), beak(x0 + 430, CAP, False, h=100),
            rect(x0, 315, x0 + 350, 349), rect(x0 + 330, 270, x0 + 350, 394),
            poly((x0 + 330, 270), (x0 + 350, 270), (x0 + 350, 300), (x0 + 300, 315)),
            poly((x0 + 330, 394), (x0 + 350, 394), (x0 + 350, 360), (x0 + 300, 349)),
            rect(x0, 0, x0 + 470, 36), beak(x0 + 470, 0, True, h=130)]


@g("F", CSB, 12)
def F():
    x0 = 0
    return [stem(x0, 0, CAP), chead(x0, lr=0), cfoot(x0, lr=60),
            rect(x0, CAP - 34, x0 + 420, CAP), beak(x0 + 420, CAP, False, h=100),
            rect(x0, 305, x0 + 330, 339), rect(x0 + 310, 260, x0 + 330, 384),
            poly((x0 + 310, 260), (x0 + 330, 260), (x0 + 330, 290), (x0 + 280, 305)),
            poly((x0 + 310, 384), (x0 + 330, 384), (x0 + 330, 350), (x0 + 280, 339))]


@g("G", CRD, 30)
def G_():
    cx, cy, rx, ry = 330, CAP / 2, 305, (CAP + 2 * O) / 2 - 18
    sk = Sk(cx + rx - 14, cy + 140).c(cx + rx - 40, cy + ry - 10, cx + 150, TOPC, cx + 10, TOPC)
    sk.hv(cx - rx, cy, 0.56).vh(cx + 30, BOTC, 0.56)
    sk.c(cx + 150, BOTC, cx + rx - 20, 30, cx + rx - 6, 60)
    st = stroke(sk, WCB, ramp((0, 1.0), (0.15, 1.0), (0.85, 1.0), (1, 0.6)))
    out = vterm(st, cx + rx - 10, "left", "up", bl=26, reach=70)
    xs = cx + rx - 40
    return out + [stem(xs, 20, 280, 84), slab(xs - 42, xs + 42, 300, 46, 40, t=18, br=44, up=False)]


@g("H", CSB, CSB)
def H():
    return cstem(0) + cstem(520) + [rect(0, 330, 520, 364)]


@g("I", CSB, CSB)
def I_():
    return cstem(0)


@g("J", CSB, CSB)
def J():
    sk = Sk(0, CAP - 40).l(0, 30).c(0, -80, -40, -150, -110, -150)
    return [stroke(sk, CS, ramp((0, 1), (0.7, 1), (1, 0.55))), chead(0),
            drop(-115, -118, 42)]


@g("K", CSB, CDG)
def K():
    x0 = 0
    at, ab = (x0 + 470, CAP), (x0 + 30, 210)
    arm = clip(dstroke(at[0], CAP, ab[0], ab[1], 40), x0, 0, 1000, CAP)
    lt, lb = (x0 + 150, 380), (x0 + 520, 0)
    leg = dstroke(lt[0], lt[1], lb[0], 0, 104)
    al = edge_fn((at[0] - 20, CAP), (ab[0] - 20, ab[1]))
    ar = edge_fn((at[0] + 20, CAP), (ab[0] + 20, ab[1]))
    ll = edge_fn((lt[0] - 52, lt[1]), (lb[0] - 52, 0))
    lr = edge_fn((lt[0] + 52, lt[1]), (lb[0] + 52, 0))
    return cstem(x0) + [arm, cserif(al, ar, CAP, False, 50, 46), leg,
                        cserif(ll, lr, 0, True, 36, 50)]


@g("L", CSB, 18)
def L():
    x0 = 0
    return [stem(x0, 0, CAP), chead(x0), cfoot(x0, lr=0),
            rect(x0, 0, x0 + 450, 36), beak(x0 + 450, 0, True, h=150)]


@g("M", CSB, CSB)
def M():
    x0, x1 = 0, 680
    path, e = vee(x0 + 30, x1 - 22, 98, 36, CAP, 340, -6, flat=8)
    left = stem(x0, 0, CAP, 38)
    return [path, left, cfoot(x0, 38), slab(x0 - 19, e["li"], CAP, 54, 0, t=19, br=50, up=False),
            stem(x1, 0, CAP), cfoot(x1), chead(x1, ll=0)]


@g("N", CSB, CSB)
def N():
    x0, x1 = 0, 540
    dia = dstroke(x0 + 26, CAP, x1 - 30, -10, 100)
    dia = clip(dia, x0 - 20, -10, x1 + 20, CAP)
    return [stem(x0, 0, CAP - 20, 38), cfoot(x0, 38), dia,
            slab(x0 - 19, x0 + 76, CAP, 54, 0, t=19, br=50, up=False),
            stem(x1, 10, CAP, 38), chead(x1, 38)]


@g("O", CRD, CRD)
def O_():
    rx, ry = 318, (CAP + 2 * O) / 2 - 18
    return [ring(rx, CAP / 2, rx, ry, WCB)]


@g("P", CSB, 20)
def P():
    x0 = 0
    sk = Sk(x0, CAP - 18).l(x0 + 230, CAP - 18).hv(x0 + 420, 462, 0.6).vh(x0 + 230, 282, 0.6).l(x0, 282)
    return [stem(x0, 0, CAP), chead(x0, lr=0), cfoot(x0), stroke(sk, WCB)]


@g("Q", CRD, CRD)
def Q():
    rx, ry = 318, (CAP + 2 * O) / 2 - 18
    tail = Sk(rx - 30, 10).c(rx + 60, -30, rx + 200, -120, rx + 360, -150)
    return [ring(rx, CAP / 2, rx, ry, WCB),
            stroke(tail, 66, ramp((0, 1), (0.4, 0.9), (1, 0.35)))]


@g("R", CSB, CDG)
def R():
    x0 = 0
    sk = Sk(x0, CAP - 18).l(x0 + 230, CAP - 18).hv(x0 + 410, 480, 0.6).vh(x0 + 230, 318, 0.6).l(x0, 318)
    lt, lb = (x0 + 210, 335), (x0 + 470, 0)
    leg = dstroke(lt[0], lt[1], lb[0], 0, 98)
    ll = edge_fn((lt[0] - 49, lt[1]), (lb[0] - 49, 0))
    lr = edge_fn((lt[0] + 49, lt[1]), (lb[0] + 49, 0))
    return [stem(x0, 0, CAP), chead(x0, lr=0), cfoot(x0), stroke(sk, WCB),
            leg, cserif(ll, lr, 0, True, 30, 54)]


@g("S", 44, 44)
def S_():
    sk = Sk(392, 470).c(380, 580, 300, TOPC, 220, TOPC).c(130, TOPC, 68, 570, 68, 492)
    sk.c(68, 400, 150, 370, 220, 340).c(310, 300, 392, 260, 392, 170)
    sk.c(392, 70, 310, BOTC, 210, BOTC).c(120, BOTC, 52, 60, 34, 180)
    st = stroke(sk, nib(CS * 1.02, CH, angle=18), ramp((0, 1.1), (0.12, 1), (0.88, 1), (1, 1.1)))
    out = vterm(st, 382, "left", "up", bl=22, reach=60)
    return vterm(union(out), 46, "right", "down", bl=22, reach=60)


@g("T", 16, 16)
def T():
    cx, w = 290, 580
    return [rect(0, CAP - 36, w, CAP), beak(0, CAP, False, h=110, side=-1),
            beak(w, CAP, False, h=110), stem(cx, 0, CAP - 10), cfoot(cx)]


@g("U", CSB, CSB)
def U():
    x0, x1 = 0, 540
    cx = (x0 + x1) / 2 - 10
    sk = Sk(x0, CAP - 40).l(x0, 230).vh(cx, BOTC, 0.56).c(cx + 160, BOTC, x1, 90, x1, 230)
    return [stroke(sk, WCH, ramp((0, 1), (0.6, 1), (0.85, 0.45), (1, 0.42))), chead(x0),
            stem(x1, 200, CAP, 38), chead(x1, 38)]


@g("V", CDG, CDG)
def V():
    path, e = vee(40, 600, 100, 36, CAP, 314, -10, flat=10)
    return [path, cserif(e["lo"], e["li"], CAP, False, 52, 40),
            cserif(e["ri"], e["ro"], CAP, False, 40, 52)]


@g("W", CDG, CDG)
def W():
    p1, e1 = vee(40, 470, 96, 34, CAP, 240, -10, flat=10)
    p2, e2 = vee(390, 820, 96, 34, CAP, 590, -10, flat=10)
    return [p1, p2, cserif(e1["lo"], e1["li"], CAP, False, 50, 36),
            cserif(e1["ri"], e1["ro"], CAP, False, 36, 30),
            cserif(e2["lo"], e2["li"], CAP, False, 30, 36),
            cserif(e2["ri"], e2["ro"], CAP, False, 36, 50)]


@g("X", CDG, CDG)
def X():
    a, b = (30, 560), (560, 30)
    s1 = dstroke(a[0], CAP, a[1], 0, 100)
    s2 = dstroke(b[0], CAP, b[1], 0, 38)
    e1l, e1r = edge_fn((a[0] - 50, CAP), (a[1] - 50, 0)), edge_fn((a[0] + 50, CAP), (a[1] + 50, 0))
    e2l, e2r = edge_fn((b[0] - 19, CAP), (b[1] - 19, 0)), edge_fn((b[0] + 19, CAP), (b[1] + 19, 0))
    return [s1, s2, cserif(e1l, e1r, CAP, False, 50, 36), cserif(e2l, e2r, CAP, False, 36, 50),
            cserif(e1l, e1r, 0, True, 36, 52), cserif(e2l, e2r, 0, True, 52, 36)]


@g("Y", CDG, CDG)
def Y():
    cx = 300
    path, e = vee(40, 570, 98, 36, CAP, cx, 290, flat=CS - 4)
    return [path, cserif(e["lo"], e["li"], CAP, False, 50, 40),
            cserif(e["ri"], e["ro"], CAP, False, 40, 50), stem(cx, 0, 300), cfoot(cx)]


@g("Z", 30, 30)
def Z():
    w = 500
    return [rect(0, CAP - 34, w, CAP), rect(0, 0, w + 10, 38),
            clip(dstroke(w - 56, CAP, 56, 0, 104), -10, 0, w + 20, CAP),
            beak(0, CAP, False, h=120, side=-1), beak(w + 10, 0, True, h=150)]
