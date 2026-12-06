"""Lining figures, tabular (every figure on a 520-unit advance)."""
from engine import Sk, clip, nib, poly, ramp, rect, stroke, union
from parts import O, drop, dstroke, ring, slab, stem, vterm

G = {}
FH = 630
FW = 520     # advance width
FS = 84
WF = nib(FS * 1.04, 28, angle=16)
TOPF = FH + O - 18
BOTF = -O + 18
NAMES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]


def g(i):
    def deco(fn):
        G[NAMES[i]] = (str(i), fn, None, None)
        return fn
    return deco


@g(0)
def zero():
    return [ring(260, FH / 2, 196, FH / 2 + O - 18, WF)]


@g(1)
def one():
    x = 270
    flag = poly((x - FS / 2, FH - 70), (x - 170, FH - 140), (x - 175, FH - 118), (x - FS / 2, FH - 10))
    return [stem(x, 0, FH + 8, FS), flag, slab(x - FS / 2, x + FS / 2, 0, 90, 90, t=18, br=44)]


@g(2)
def two():
    sk = Sk(86, 470).c(100, 570, 170, TOPF, 250, TOPF).c(350, TOPF, 420, 560, 420, 470)
    sk.c(420, 350, 300, 260, 70, 30)
    st = stroke(sk, WF, ramp((0, 1.15), (0.15, 1), (1, 1)))
    return [st, drop(100, 470, 44), rect(60, 0, 450, 38),
            poly((450, 0), (468, 0), (470, 120), (440, 110), (420, 38))]


@g(3)
def three():
    up = Sk(96, 520).c(120, 600, 190, TOPF, 255, TOPF).c(340, TOPF, 400, 575, 400, 490)
    up.c(400, 400, 320, 352, 210, 352)
    lo = Sk(210, 352).c(340, 352, 430, 290, 430, 185).c(430, 70, 340, BOTF, 230, BOTF)
    lo.c(150, BOTF, 90, 30, 76, 110)
    return [stroke(up, WF, ramp((0, 1.1), (0.15, 1), (1, 0.7))), drop(108, 520, 40),
            stroke(lo, WF, ramp((0, 0.7), (0.15, 1), (1, 1))), drop(92, 120, 44)]


@g(4)
def four():
    x = 350
    dia = clip(dstroke(x - 8, FH + 10, 40, 160, 34), 0, 160, x, FH + 10)
    return [stem(x, 0, FH + 10, FS), dia, rect(40, 160, 480, 194),
            slab(x - FS / 2, x + FS / 2, 0, 70, 70, t=18, br=44)]


@g(5)
def five():
    bar = rect(130, FH - 36, 440, FH)
    flag = poly((440, FH), (440, FH - 36), (420, FH - 36), (450, FH + 30))
    vert = poly((130, FH - 20), (162, FH - 20), (150, 330), (110, 345))
    bowl = Sk(120, 340).c(180, 380, 230, 400, 270, 400).c(380, 400, 440, 320, 440, 210)
    bowl.c(440, 80, 350, BOTF, 230, BOTF).c(150, BOTF, 90, 30, 76, 110)
    return [bar, flag, vert, stroke(bowl, WF, ramp((0, 0.5), (0.2, 1), (1, 1))), drop(92, 120, 44)]


@g(6)
def six():
    sk = Sk(420, 520).c(400, 600, 340, TOPF, 280, TOPF).c(150, TOPF, 70, 480, 70, 260)
    st = stroke(sk, WF, ramp((0, 1.2), (0.2, 1), (1, 1)))
    out = vterm(st, 412, "left", "up", bl=18, reach=50)
    return out + [ring(265, 200, 195, 200 + O - 18, WF)]


@g(7)
def seven():
    bar = rect(70, FH - 36, 460, FH)
    flag = poly((70, FH), (90, FH), (90, FH - 30), (56, FH - 110))
    sk = Sk(460, FH - 30).c(330, 460, 220, 260, 210, 0)
    return [bar, flag, stroke(sk, nib(FS * 1.04, 30, angle=30), ramp((0, 0.5), (0.4, 1), (1, 1)))]


@g(8)
def eight():
    return [ring(260, 478, 152, 150, WF), ring(260, 178, 184, 178 + O - 18, WF)]


@g(9)
def nine():
    sk = Sk(100, 110).c(120, 30, 180, BOTF, 240, BOTF).c(370, BOTF, 450, 150, 450, 370)
    st = stroke(sk, WF, ramp((0, 1.2), (0.2, 1), (1, 1)))
    out = vterm(st, 108, "right", "down", bl=18, reach=50)
    return out + [ring(255, 430, 195, TOPF - 430, WF)]
