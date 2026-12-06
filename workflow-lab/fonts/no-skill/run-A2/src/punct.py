"""Punctuation, symbols and accents."""
from engine import PB, Sk, clip, ellipse, nib, poly, ramp, rect, stroke, union, cut
from parts import CAP, O, XH, S, dot, drop, ring, stem, slab, vterm

G = {}
D = 46          # dot radius
MATH_Y = 300    # centre of math signs


def g(name, code, lsb=60, rsb=60):
    def deco(fn):
        G[name] = (code, fn, lsb, rsb)
        return fn
    return deco


def comma_shape(x, y):
    """A dot with a tail curling down-left, centred on (x, y)."""
    tail = Sk(x + 30, y + 10).c(x + 40, y - 50, x + 10, y - 110, x - 40, y - 150)
    return [dot(x, y, D), stroke(tail, 40, ramp((0, 1.4), (0.4, 1), (1, 0.4)))]


@g("period", ".", 70, 70)
def period():
    return [dot(0, D - 2)]


@g("comma", ",", 70, 70)
def comma():
    return comma_shape(0, D - 2)


@g("colon", ":", 70, 70)
def colon():
    return [dot(0, D - 2), dot(0, XH - D + 4)]


@g("semicolon", ";", 70, 70)
def semicolon():
    return comma_shape(0, D - 2) + [dot(0, XH - D + 4)]


@g("ellipsis", 0x2026, 80, 80)
def ellipsis():
    return [dot(0, D - 2), dot(300, D - 2), dot(600, D - 2)]


@g("exclam", "!", 80, 80)
def exclam():
    shaft = poly((-42, CAP), (42, CAP), (12, 180), (-12, 180))
    return [shaft, ellipse(0, CAP, 42, 20), dot(0, D - 2)]


@g("question", "?", 50, 50)
def question():
    sk = Sk(40, 520).c(50, 610, 120, CAP + O - 18, 190, CAP + O - 18)
    sk.c(290, CAP + O - 18, 340, 580, 340, 500).c(340, 400, 200, 360, 200, 190)
    return [stroke(sk, nib(80, 26), ramp((0, 1), (0.8, 1), (1, 0.5))), drop(56, 520, 42),
            dot(200, D - 2)]


@g("quotesingle", "'", 70, 70)
def quotesingle():
    return [poly((-34, CAP + 20), (34, CAP + 20), (12, 430), (-12, 430)), ellipse(0, CAP + 20, 34, 16)]


@g("quotedbl", '"', 70, 70)
def quotedbl():
    out = []
    for x in (0, 150):
        out += [poly((x - 34, CAP + 20), (x + 34, CAP + 20), (x + 12, 430), (x - 12, 430)),
                ellipse(x, CAP + 20, 34, 16)]
    return out


def turned(parts_):
    """Rotate shapes 180 degrees about the origin."""
    from fontTools.pens.transformPen import TransformPen
    import pathops
    out = []
    for p in parts_:
        q = pathops.Path()
        p.draw(TransformPen(q.getPen(), (-1, 0, 0, -1, 0, 0)))
        q.simplify(fix_winding=True)
        out.append(q)
    return out


def shift(parts_, dx, dy):
    from fontTools.pens.transformPen import TransformPen
    import pathops
    out = []
    for p in parts_:
        q = pathops.Path()
        p.draw(TransformPen(q.getPen(), (1, 0, 0, 1, dx, dy)))
        q.simplify(fix_winding=True)
        out.append(q)
    return out


QY = 560   # centre of a quote dot


@g("quoteright", 0x2019, 70, 70)
def quoteright():
    return comma_shape(0, QY)


@g("quoteleft", 0x2018, 70, 70)
def quoteleft():
    return shift(turned(comma_shape(0, 0)), 0, QY - 60)


@g("quotedblright", 0x201D, 70, 70)
def quotedblright():
    return comma_shape(0, QY) + comma_shape(170, QY)


@g("quotedblleft", 0x201C, 70, 70)
def quotedblleft():
    return shift(turned(comma_shape(0, 0) + comma_shape(-170, 0)), 0, QY - 60)


@g("quotesinglbase", 0x201A, 70, 70)
def quotesinglbase():
    return comma_shape(0, D - 2)


@g("quotedblbase", 0x201E, 70, 70)
def quotedblbase():
    return comma_shape(0, D - 2) + comma_shape(170, D - 2)


@g("hyphen", "-", 50, 50)
def hyphen():
    return [rect(0, 205, 230, 245)]


@g("endash", 0x2013, 30, 30)
def endash():
    return [rect(0, 210, 440, 244)]


@g("emdash", 0x2014, 30, 30)
def emdash():
    return [rect(0, 210, 940, 244)]


@g("underscore", "_", 0, 0)
def underscore():
    return [rect(0, -120, 500, -86)]


def paren_shape(sign=1):
    sk = Sk(sign * 140, CAP + 60).c(sign * 20, 560, -sign * 30, 400, -sign * 30, 240)
    sk.c(-sign * 30, 80, sign * 20, -80, sign * 140, -180)
    return [stroke(sk, 64, ramp((0, 0.45), (0.5, 1), (1, 0.45)))]


@g("parenleft", "(", 80, 30)
def parenleft():
    return paren_shape(1)


@g("parenright", ")", 30, 80)
def parenright():
    return paren_shape(-1)


@g("bracketleft", "[", 90, 40)
def bracketleft():
    return [rect(0, -170, 64, CAP + 60), rect(0, CAP + 26, 170, CAP + 60), rect(0, -170, 170, -136)]


@g("bracketright", "]", 40, 90)
def bracketright():
    return [rect(106, -170, 170, CAP + 60), rect(0, CAP + 26, 170, CAP + 60), rect(0, -170, 170, -136)]


def brace(sign):
    s = sign
    up = Sk(s * 150, CAP + 60).c(s * 70, CAP + 56, s * 60, CAP, s * 60, 480).l(s * 60, 330)
    up.c(s * 60, 260, s * 30, 245, 0, 240)
    lo = Sk(0, 240).c(s * 30, 235, s * 60, 220, s * 60, 150).l(s * 60, 0)
    lo.c(s * 60, -120, s * 70, -166, s * 150, -170)
    return [stroke(up, 56, ramp((0, 0.6), (0.3, 1), (1, 0.7))),
            stroke(lo, 56, ramp((0, 0.7), (0.7, 1), (1, 0.6)))]


@g("braceleft", "{", 70, 30)
def braceleft():
    return brace(1)


@g("braceright", "}", 30, 70)
def braceright():
    return brace(-1)


@g("slash", "/", 20, 20)
def slash():
    return [poly((0, -150), (46, -150), (340, CAP + 60), (294, CAP + 60))]


@g("backslash", "\\", 20, 20)
def backslash():
    return [poly((294, -150), (340, -150), (46, CAP + 60), (0, CAP + 60))]


@g("bar", "|", 110, 110)
def bar():
    return [rect(0, -200, 50, CAP + 80)]


@g("plus", "+", 60, 60)
def plus():
    return [rect(0, MATH_Y - 19, 440, MATH_Y + 19), rect(201, MATH_Y - 220, 239, MATH_Y + 220)]


@g("minus", 0x2212, 60, 60)
def minus():
    return [rect(0, MATH_Y - 19, 440, MATH_Y + 19)]


@g("equal", "=", 60, 60)
def equal():
    return [rect(0, MATH_Y + 62, 440, MATH_Y + 98), rect(0, MATH_Y - 98, 440, MATH_Y - 62)]


@g("less", "<", 60, 60)
def less():
    return [poly((0, MATH_Y + 20), (420, MATH_Y + 210), (420, MATH_Y + 170), (60, MATH_Y),
                 (420, MATH_Y - 170), (420, MATH_Y - 210), (0, MATH_Y - 20))]


@g("greater", ">", 60, 60)
def greater():
    return [poly((420, MATH_Y + 20), (0, MATH_Y + 210), (0, MATH_Y + 170), (360, MATH_Y),
                 (0, MATH_Y - 170), (0, MATH_Y - 210), (420, MATH_Y - 20))]


@g("multiply", 0xD7, 70, 70)
def multiply():
    a = poly((0, MATH_Y - 170), (27, MATH_Y - 197), (367, MATH_Y + 143), (340, MATH_Y + 170))
    b = poly((340, MATH_Y - 170), (367, MATH_Y - 143), (27, MATH_Y + 197), (0, MATH_Y + 170))
    return [a, b]


@g("asterisk", "*", 50, 50)
def asterisk():
    import math
    out = []
    cx, cy = 0, CAP - 120
    for k in range(5):
        a = math.radians(90 + 72 * k)
        tip = (cx + 130 * math.cos(a), cy + 130 * math.sin(a))
        sk = Sk(cx, cy).l(*tip)
        out.append(stroke(sk, 44, ramp((0, 0.5), (1, 1.2)), cap1="round"))
    return out


@g("numbersign", "#", 40, 40)
def numbersign():
    return [poly((110, 0), (150, 0), (230, CAP), (190, CAP)),
            poly((290, 0), (330, 0), (410, CAP), (370, CAP)),
            rect(20, 200, 470, 236), rect(60, 420, 510, 456)]


@g("percent", "%", 40, 40)
def percent():
    return [ring(110, 500, 92, 135, nib(64, 22)), ring(500, 140, 92, 135, nib(64, 22)),
            poly((90, 0), (140, 0), (530, CAP), (480, CAP))]


@g("ampersand", "&", 40, 30)
def ampersand():
    loop = Sk(380, 0).c(300, 80, 120, 300, 110, 420).c(100, 560, 160, CAP + O - 18, 240, CAP + O - 18)
    loop.c(320, CAP + O - 18, 360, 590, 360, 530).c(360, 440, 260, 400, 180, 340)
    loop.c(100, 280, 60, 220, 60, 160).c(60, 60, 140, -O + 18, 250, -O + 18)
    loop.c(400, -O + 18, 480, 120, 520, 260)
    arm = rect(440, 262, 610, 294)
    return [stroke(loop, nib(84, 26), ramp((0, 0.7), (0.1, 1), (0.9, 1), (1, 0.8))), arm]


@g("at", "@", 50, 50)
def at():
    outer = ring(380, 240, 340, 340, nib(50, 22))
    outer = cut(outer, poly((380, 240), (900, 140), (900, -40), (520, -200)))
    inner = ring(350, 240, 110, 150, nib(66, 22))
    st = Sk(470, 390).l(460, 140).c(455, 80, 490, 60, 540, 60).c(640, 60, 700, 150, 715, 220)
    return [outer, inner, stroke(st, nib(66, 24), ramp((0, 1), (0.5, 1), (1, 0.5)))]


@g("dollar", "$", 50, 50)
def dollar():
    sk = Sk(392, 470).c(380, 560, 300, 600, 220, 600).c(130, 600, 68, 550, 68, 482)
    sk.c(68, 400, 150, 370, 220, 335).c(310, 295, 392, 250, 392, 165)
    sk.c(392, 60, 310, 12, 210, 12).c(120, 12, 52, 60, 34, 170)
    st = stroke(sk, nib(78, 26, angle=18))
    out = vterm(st, 382, "left", "up", bl=18, reach=50)
    out = vterm(union(out), 46, "right", "down", bl=18, reach=50)
    return out + [rect(203, -90, 237, 700)]


@g("asciicircum", "^", 50, 50)
def asciicircum():
    return [poly((0, 380), (44, 380), (200, 600), (356, 380), (400, 380), (220, 650), (180, 650))]


@g("asciitilde", "~", 50, 50)
def asciitilde():
    sk = Sk(0, 270).c(30, 340, 80, 350, 140, 320).c(220, 280, 280, 250, 340, 330)
    return [stroke(sk, 44)]


@g("bullet", 0x2022, 70, 70)
def bullet():
    return [dot(0, 300, 80)]


@g("periodcentered", 0xB7, 70, 70)
def periodcentered():
    return [dot(0, 300)]


@g("degree", 0xB0, 50, 50)
def degree():
    return [ring(0, 560, 80, 80, 32)]


@g("copyright", 0xA9, 50, 50)
def copyright():
    c = Sk(450, 410).c(420, 470, 380, 490, 330, 490).c(250, 490, 200, 420, 200, 330)
    c.c(200, 240, 250, 170, 330, 170).c(380, 170, 420, 190, 450, 245)
    return [ring(325, 330, 300, 300, 32), stroke(c, nib(56, 22))]


@g("section", 0xA7, 60, 60)
def section():
    s1 = Sk(300, 600).c(280, 650, 240, 670, 190, 670).c(120, 670, 80, 630, 80, 580)
    s1.c(80, 450, 330, 440, 330, 300).c(330, 240, 290, 200, 240, 180)
    s2 = Sk(60, 0).c(80, -50, 120, -70, 170, -70).c(240, -70, 280, -30, 280, 20)
    s2.c(280, 150, 30, 160, 30, 300).c(30, 360, 70, 400, 120, 420)
    return [stroke(s1, nib(70, 24)), stroke(s2, nib(70, 24))]


# ---------------------------------------------------------------- accents
# Drawn centred on x=0 just above the x-height; composites move them.
AY = XH + 60


@g("acute", 0xB4, 60, 60)
def acute():
    return [poly((-30, AY), (-6, AY), (110, AY + 150), (50, AY + 170))]


@g("grave", "`", 60, 60)
def grave():
    return [poly((30, AY), (6, AY), (-110, AY + 150), (-50, AY + 170))]


@g("circumflex", 0x2C6, 60, 60)
def circumflex():
    return [poly((-130, AY), (-95, AY), (0, AY + 100), (95, AY), (130, AY), (24, AY + 160), (-24, AY + 160))]


@g("caron", 0x2C7, 60, 60)
def caron():
    y = AY + 160
    return [poly((-130, y), (-95, y), (0, y - 100), (95, y), (130, y), (24, y - 160), (-24, y - 160))]


@g("dieresis", 0xA8, 60, 60)
def dieresis():
    return [dot(-95, AY + 70, 42), dot(95, AY + 70, 42)]


@g("tilde", 0x2DC, 60, 60)
def tilde():
    sk = Sk(-140, AY + 30).c(-120, AY + 110, -70, AY + 120, -20, AY + 95)
    sk.c(50, AY + 60, 90, AY + 40, 140, AY + 120)
    return [stroke(sk, 38)]


@g("ring", 0x2DA, 60, 60)
def ring_():
    return [ring(0, AY + 85, 62, 62, 30)]


@g("macron", 0xAF, 60, 60)
def macron():
    return [rect(-130, AY + 60, 130, AY + 96)]


@g("cedilla", 0xB8, 60, 60)
def cedilla():
    sk = Sk(0, 10).l(10, -70).c(80, -70, 110, -100, 110, -140).c(110, -190, 50, -220, -40, -215)
    return [stroke(sk, nib(46, 22))]
