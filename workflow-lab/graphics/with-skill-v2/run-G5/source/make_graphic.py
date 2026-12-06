"""Generator: King of Hearts card, drawn from parameters in the reference's own pixel coordinates.

Run from the delivery folder:
  uv run --no-project --isolated python -I source/make_graphic.py [out_dir]
Writes <out_dir>/king-of-hearts.svg and <out_dir>/features.json (default out_dir: build/).

Coordinates are pixels of reference/reference.png, so the SVG viewBox is the crop box.
The card is a double-ended court card: one figure is drawn in "half A" (the upper half)
and the lower figure is the same group turned half a turn with a slight shear, because the
photo is a mild perspective view. No text, no fonts: the K is built from polygons.
"""
import json
import math
import sys
from pathlib import Path

# ---- palette (see SPEC.md Colors) ----
PAPER = "#d6d0b9"
PAPER_EDGE = "#c9c3a8"
RED = "#d6403d"
RED_DEEP = "#b8232f"
ORANGE = "#df6248"
YELLOW = "#c6a816"
CROWN_YELLOW = "#d8bc24"
INK = "#2d4a80"
DARK = "#2e2b1f"
BLACK = "#1c1a22"
OLIVE = "#a09d62"
BLUE_BLOCK = "#26457c"
SKIN = "#d4cfba"
GRAYBLUE = "#9c9aae"
WHITE = "#cfcbb8"

# the lower half is printed lighter in the photo (glare on the left): same design, lighter inks
PAL_LEFT_LIGHT = dict(olive="#8f8c52", yellow="#d4bc3a", orange=ORANGE)
PAL_LEFT_DARK = dict(olive="#8a8854", yellow="#c6a816", orange="#d65a40")
PAL_RIGHT_DARK = dict(dark=DARK, black=BLACK, red=RED_DEEP, blue=BLUE_BLOCK, yellow=YELLOW)
PAL_RIGHT_LIGHT = dict(dark="#b3b07c", black="#8c8a5c", red="#e87a5c", blue="#b8b6c8", yellow="#dcc850")

# ---- geometry ----
VIEW = (104, 58, 964, 1480)
CARD = (104, 60, 1068, 1535)          # x0 y0 x1 y1
CARD_R = 52
FRAME = [(258, 178), (919, 178), (941, 1400), (264, 1399)]
CX, CY = 590.5, 789.0                  # centre of the half turn
SHEAR = 0.012                          # lower half drifts right with depth (photo perspective)


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def pts(points):
    return " ".join(f"{f(x)},{f(y)}" for x, y in points)


def poly(points, fill, stroke=None, sw=0, extra=""):
    s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else ""
    return f'<polygon points="{pts(points)}" fill="{fill}"{s} {extra}/>'


def path(d, fill="none", stroke=None, sw=0, cap="round", extra=""):
    s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linecap="{cap}" stroke-linejoin="round"' if stroke else ""
    return f'<path d="{d}" fill="{fill}"{s} {extra}/>'


def line(x1, y1, x2, y2, stroke, sw):
    return path(f"M{f(x1)},{f(y1)} L{f(x2)},{f(y2)}", stroke=stroke, sw=sw)


def polyline(points, stroke, sw):
    return path("M" + " L".join(f"{f(x)},{f(y)}" for x, y in points), stroke=stroke, sw=sw)


def circle(cx, cy, r, fill, extra=""):
    return f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{fill}" {extra}/>'


def ellipse(cx, cy, rx, ry, fill, rot=0, extra=""):
    t = f' transform="rotate({rot} {f(cx)} {f(cy)})"' if rot else ""
    return f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" fill="{fill}"{t} {extra}/>'


def spiral(cx, cy, r, turns, stroke, sw, start=0.0, ccw=False):
    """Archimedean spiral from the centre out to radius r."""
    n = int(turns * 24)
    out = []
    for i in range(n + 1):
        t = i / n
        a = start + (-1 if ccw else 1) * t * turns * 2 * math.pi
        out.append((cx + r * t * math.cos(a), cy + r * t * math.sin(a)))
    return polyline(out, stroke, sw)


def zigzag(x0, y0, x1, y1, amp, n, stroke, sw, vertical=False):
    """Zigzag from (x0,y0) to (x1,y1) with n teeth of amplitude amp."""
    points = []
    for i in range(2 * n + 1):
        t = i / (2 * n)
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        off = amp if i % 2 else -amp
        points.append((x + off, y) if vertical else (x, y + off))
    return polyline(points, stroke, sw)


def drop(hx, hy, tx, ty, r=7):
    """One ermine drop: round head at (hx,hy), tail to (tx,ty)."""
    d = math.hypot(tx - hx, ty - hy)
    ux, uy = (tx - hx) / d, (ty - hy) / d
    nx, ny = -uy, ux
    tri = [(hx + nx * r, hy + ny * r), (tx, ty), (hx - nx * r, hy - ny * r)]
    return f'<g data-feature="ermine_drop">{circle(hx, hy, r, INK)}{poly(tri, INK)}</g>'


# ---------------------------------------------------------------- unit shapes
def heart_path(a, b, c, d):
    """Heart in bbox a,b,c,d (upright, tip down)."""
    w, h = c - a, d - b
    X = lambda u: f(a + u * w)
    Y = lambda v: f(b + v * h)
    return (f"M{X(.5)},{Y(.17)} C{X(.38)},{Y(-.04)} {X(0)},{Y(-.04)} {X(0)},{Y(.32)} "
            f"C{X(0)},{Y(.60)} {X(.40)},{Y(.80)} {X(.5)},{Y(1)} "
            f"C{X(.60)},{Y(.80)} {X(1)},{Y(.60)} {X(1)},{Y(.32)} "
            f"C{X(1)},{Y(-.04)} {X(.62)},{Y(-.04)} {X(.5)},{Y(.17)} Z")


K_BOX = (143, 127, 236, 262)
K_POLYS = [
    [(143, 127), (180, 127), (180, 137), (171, 137), (171, 252), (180, 252), (180, 262), (143, 262), (143, 252), (156, 252), (156, 137), (143, 137)],
    [(201, 127), (236, 127), (236, 137), (231, 137), (187, 192), (172, 188), (172, 176), (202, 137), (201, 137)],
    [(180, 194), (195, 184), (227, 252), (236, 252), (236, 262), (199, 262), (199, 252), (205, 252)],
]


def place(inner, src, dst, turned):
    """Map content drawn in box src onto box dst, optionally turned half a turn."""
    a, b, c, d = src
    A, B, C, D = dst
    sx, sy = (C - A) / (c - a), (D - B) / (d - b)
    if turned:
        t = f"translate({f(C)} {f(D)}) scale({-sx:.4f} {-sy:.4f}) translate({-a} {-b})"
    else:
        t = f"translate({f(A)} {f(B)}) scale({sx:.4f} {sy:.4f}) translate({-a} {-b})"
    return f'<g transform="{t}">{inner}</g>'


def k_index(dst, turned):
    inner = "".join(poly(p, RED) for p in K_POLYS)
    return f'<g data-feature="k_index">{place(inner, K_BOX, dst, turned)}</g>'


def heart(dst, feature, turned):
    a, b, c, d = dst
    inner = f'<path d="{heart_path(a, b, c, d)}" fill="{RED}" data-feature="{feature}"/>'
    if not turned:
        return inner
    return f'<g transform="rotate(180 {f((a + c) / 2)} {f((b + d) / 2)})">{inner}</g>'


# ---------------------------------------------------------------- half A layers
def robe_layer(LZ, RP):
    """Everything behind the figures' bodies in the upper half (clipped to y <= CY).

    LZ colours the left zone, RP the right panel. The photo is lit from the left, so the
    left side of the card prints light and the right side dark in both halves; the lower
    figure therefore swaps which palette goes with which zone.
    """
    o = []
    # dark base across the lower part of the half
    o.append(poly([(258, 540), (330, 520), (465, 480), (600, 480), (650, 495), (740, 480), (745, 516), (919, 516), (919, 800), (258, 800)], RP["dark"]))
    # --- left zone
    o.append(poly([(258, 556), (330, 522), (445, 640), (470, 800), (258, 800)], LZ["olive"]))
    o.append(poly([(258, 530), (322, 520), (352, 548), (258, 600)], LZ["yellow"]))          # cuff stripes
    o.append(polyline([(262, 548), (325, 523)], DARK, 4))
    o.append(polyline([(262, 566), (338, 536)], DARK, 4))
    o.append(poly([(330, 586), (358, 566), (421, 632), (419, 646), (400, 646)], LZ["orange"]))   # band along the sleeve
    for yb in (600, 620, 640, 660, 680, 700):                                               # yellow chevron stack
        o.append(polyline([(292, yb + 30), (324, yb), (356, yb + 30)], LZ["yellow"], 9))
    o.append(line(266, 600, 266, 790, LZ["yellow"], 7))
    o.append(line(310, 700, 310, 790, LZ["yellow"], 7))
    o.append(poly([(352, 740), (440, 700), (466, 800), (352, 800)], LZ["orange"]))
    o.append(poly([(318, 566), (358, 566), (330, 592), (318, 592)], LZ["yellow"]))
    o.append(zigzag(272, 670, 290, 785, 12, 5, WHITE, 6, vertical=True))                   # white zigzag strip
    o.append(path("M338,712 C318,760 330,790 345,800 L450,800 L430,740 C405,700 360,690 338,712 Z", LZ["orange"]))
    for dx, dy, x1 in ((372, 640, 336), (392, 640, 356), (412, 650, 376)):
        o.append(path(f"M{dx},{dy} C{x1},700 {x1},760 {dx + 8},800", stroke=LZ["yellow"], sw=8))
    o.append(path("M300,600 C280,680 290,740 330,800", stroke=LZ["yellow"], sw=8))
    # --- centre
    o.append(poly([(462, 484), (570, 484), (520, 532)], BLACK))
    o.append(poly([(468, 515), (505, 497), (562, 520), (575, 540), (560, 595), (500, 605), (470, 560)], ORANGE))
    o.append(polyline([(506, 524), (532, 508), (556, 528)], WHITE, 5))
    o.append(poly([(540, 500), (655, 488), (650, 700), (610, 722), (538, 640)], YELLOW))
    for i in range(5):
        o.append(poly([(545 + i * 18, 505 + i * 36), (650, 520 + i * 36), (590 + i * 6, 545 + i * 36)], DARK))
    o.append(poly([(572, 640), (612, 632), (602, 722), (560, 722)], RED_DEEP))
    o.append(line(578, 700, 598, 650, WHITE, 5))
    # --- right panel
    y_, dk, rd = RP["yellow"], RP["black"], RP["red"]
    o.append(poly([(797, 376), (888, 376), (912, 470), (919, 516), (745, 516), (745, 486)], y_))   # cuff
    o.append(line(802, 392, 884, 392, dk, 5))
    for yb in (404, 432, 460):
        o.append(polyline([(768, yb + 30), (830, yb + 4), (895, yb + 30)], dk, 9))
    o.append(poly([(748, 516), (919, 516), (919, 530), (748, 530)], rd))
    o.append(poly([(792, 532), (919, 532), (919, 660), (860, 652)], RP["blue"]))
    o.append(line(790, 532, 905, 656, y_, 10))
    o.append(poly([(882, 660), (916, 660), (916, 800), (882, 800)], WHITE))
    o.append(zigzag(890, 665, 905, 790, 10, 5, INK, 3, vertical=True))
    o.append(line(878, 660, 878, 800, y_, 6))
    o.append(line(918, 660, 918, 800, y_, 6))
    o.append(poly([(768, 545), (808, 560), (855, 650), (872, 740), (840, 800), (792, 800), (808, 710), (782, 625)], rd))
    for k in range(3):
        o.append(path(f"M{738 + k * 14},525 C{690 + k * 14},600 {690 + k * 14},700 {745 + k * 14},800", stroke=y_, sw=7))
    o.append(poly([(800, 612), (838, 640), (800, 668)], dk))
    o.append(poly([(806, 700), (850, 730), (810, 764)], dk))
    for (x, y) in ((723, 571), (768, 614), (780, 696), (753, 758)):
        o.append(circle(x, y, 4, WHITE))
    o.append(poly([(655, 520), (690, 540), (690, 640), (660, 640)], rd))
    return "".join(o)


def arms_layer():
    o = []
    # sleeve (left, ermine)
    sleeve = [(321, 521), (445, 478), (468, 520), (470, 620), (430, 642), (418, 632), (356, 568), (335, 545)]
    o.append(poly(sleeve, SKIN))
    o.append(polyline([(321, 521), (400, 492), (445, 478)], INK, 3))
    o.append(polyline([(335, 545), (356, 568), (418, 632), (430, 642)], INK, 3))
    for (hx, hy, tx, ty) in ((368, 523, 392, 550), (404, 494, 430, 521), (404, 540, 430, 571), (405, 583, 426, 611), (453, 578, 464, 604)):
        o.append(drop(hx, hy, tx, ty))
    # long arm (right) of this figure, runs down behind the other figure's hand
    left = [(652, 505), (645, 600), (642, 657), (646, 782), (658, 850), (664, 905)]
    right = [(706, 905), (712, 850), (714, 780), (718, 660), (718, 600), (730, 505)]
    o.append(poly(left + right, SKIN))
    o.append(polyline(left, INK, 3))
    o.append(polyline(right, INK, 3))
    for (hx, hy) in ((695, 523), (661, 557), (708, 564), (675, 610), (659, 654), (689, 660), (677, 720), (670, 770), (689, 762), (686, 817)):
        o.append(drop(hx, hy, hx + 3, hy + 30))
    return "".join(o)


def hand_layer():
    o = []
    palm = ("M410,650 C408,632 440,618 470,618 C500,618 530,626 552,636 C570,644 570,660 556,664 "
            "C566,672 562,688 540,690 C500,704 460,712 425,704 C408,696 408,670 410,650 Z")
    o.append(f'<g data-feature="hand">{path(palm, SKIN, INK, 3.5)}')
    for k, y in enumerate((640, 654, 668, 682)):
        o.append(line(480, y, 548 - k * 2, y, INK, 3))
    o.append(line(470, 630, 520, 630, INK, 3))
    o.append("</g>")
    return "".join(o)


def head_layer():
    o = ['<g data-feature="head">']
    # hair mass with long lines
    hair = "M612,284 L770,284 C800,330 805,400 760,470 C735,500 690,515 650,505 C620,500 600,490 598,470 L596,300 Z"
    o.append(path(hair, WHITE, INK, 3))
    n = 21
    for i in range(n):
        t = i / (n - 1)
        x0 = 618 + t * 148
        # bottom point follows the lower and right contour of the hair
        ang = math.pi * (0.62 - 0.9 * t)
        bx = 678 + 112 * math.cos(ang) * (0.55 + 0.45 * t)
        by = 400 + 108 * math.sin(ang)
        by = min(by, 498)
        o.append(path(f"M{f(x0)},286 C{f(x0)},{f(340 + 40 * t)} {f(bx - 8)},{f(by - 80)} {f(bx)},{f(by)}", stroke=INK, sw=3.8))
    # face
    o.append(path("M455,284 L598,284 L598,440 C590,465 560,470 520,470 C490,468 470,450 462,430 Z", "#cbc6b0"))
    o.append(polyline([(456, 286), (452, 340)], INK, 3.5))
    o.append(polyline([(598, 286), (598, 440)], INK, 3))
    o.append(spiral(452, 358, 11, 1.6, INK, 3))
    o.append(polyline([(450, 370), (448, 424)], INK, 3.5))
    o.append(spiral(447, 440, 16, 2.0, INK, 3))
    # beard
    beard = "M440,432 C470,448 520,462 560,458 C600,452 630,446 646,436 L650,480 C625,505 590,505 560,500 C520,505 480,512 450,498 C430,480 430,450 440,432 Z"
    o.append(path(beard, "#c8c4af"))
    for i in range(14):
        x = 478 + i * 10
        o.append(line(x, 462 + (i % 3) * 3, x - 4, 490 + (i % 4) * 3, INK, 2.2))
    o.append(spiral(455, 474, 34, 3.0, INK, 3))
    o.append(spiral(646, 456, 30, 2.8, INK, 3, ccw=True))
    o.append(spiral(594, 481, 20, 2.2, INK, 3))
    # features
    o.append(path("M496,434 Q516,418 538,432 Q560,418 580,432", stroke=INK, sw=10))
    o.append(path("M470,330 Q495,316 520,331 Q496,346 470,330 Z", WHITE, INK, 4))
    o.append(ellipse(495, 333, 11, 8, INK))
    o.append(path("M560,326 Q585,312 612,326 Q586,342 560,326 Z", WHITE, INK, 3))
    o.append(ellipse(587, 329, 11, 8, INK))
    o.append(path("M464,308 Q494,292 524,306", stroke=INK, sw=6))
    o.append(path("M554,304 Q586,292 614,310", stroke=INK, sw=6))
    o.append(path("M522,346 Q524,376 506,396 Q526,410 542,394", stroke=INK, sw=5))
    o.append(path("M470,340 Q472,360 480,372", stroke=INK, sw=3))
    o.append("</g>")
    return "".join(o)


def crown_layer(crown_y):
    o = ['<g data-feature="crown">']
    body = "M388,179 L797,181 L747,254 Q592,272 452,250 Z"
    o.append(path(body, crown_y, BLACK, 6))
    o.append(path("M453,254 Q592,272 747,254 L746,263 Q592,281 454,264 Z", RED_DEEP))
    o.append(path("M454,264 Q592,281 746,263 L740,284 Q592,292 458,284 Z", BLACK))
    o.append(path("M418,216 Q470,242 520,232 Q560,224 588,246 Q615,226 652,236 Q700,246 745,226", stroke=BLACK, sw=6))
    for cx in (473, 602, 722):
        o.append(ellipse(cx, 203, 6.5, 21, BLACK, extra='data-feature="crown_leaf"'))
        o.append(ellipse(cx - 29, 208, 6, 21, BLACK, rot=-58, extra='data-feature="crown_leaf"'))
        o.append(ellipse(cx + 29, 208, 6, 21, BLACK, rot=58, extra='data-feature="crown_leaf"'))
    for (x, y) in ((539, 205), (665, 208)):
        o.append(circle(x, y, 7, BLACK, extra='data-feature="crown_dot"'))
    o.append("</g>")
    return "".join(o)


def sword_layer():
    o = ['<g data-feature="sword">']
    o.append(poly([(743, 252), (818, 278), (796, 334), (766, 332)], SKIN, INK, 3))
    for k in range(3):
        o.append(line(752 + k * 6, 262 + k * 12, 806 - k * 4, 284 + k * 14, INK, 2.5))
    o.append(path("M779,362 C768,332 800,290 838,248", stroke=YELLOW, sw=19))
    o.append(path("M838,250 C852,232 868,246 850,262", stroke=YELLOW, sw=12))
    o.append(circle(776, 366, 14, YELLOW))
    o.append(path("M778,362 C768,332 800,290 838,248", stroke=DARK, sw=2))
    o.append(ellipse(905, 322, 8, 13, "none", extra=f'stroke="{YELLOW}" stroke-width="7"'))
    o.append("</g>")
    # fist
    o.append('<g data-feature="fist">')
    o.append(path("M822,305 C820,284 836,276 852,278 L884,284 C896,300 896,330 890,376 L826,376 C824,350 824,326 822,305 Z", SKIN, INK, 3.5))
    for x in (840, 853, 866, 879):
        o.append(line(x, 286, x, 312, INK, 2.5))
    o.append(path("M834,330 Q860,340 888,326", stroke=INK, sw=3))
    o.append("</g>")
    return "".join(o)


def half_a(LZ, RP, crown_y):
    return [robe_layer(LZ, RP), arms_layer(), hand_layer(), head_layer(), crown_layer(crown_y), sword_layer()]


def build():
    x0, y0, w, h = VIEW
    clip_a = f'<clipPath id="clipA"><rect x="250" y="170" width="680" height="{f(CY - 170)}"/></clipPath>'
    clip_frame = f'<clipPath id="clipFrame"><polygon points="{pts(FRAME)}"/></clipPath>'
    layers = half_a(PAL_LEFT_LIGHT, PAL_RIGHT_DARK, CROWN_YELLOW)
    layers_b = half_a(PAL_LEFT_DARK, PAL_RIGHT_LIGHT, "#c4a616")
    top, bottom = [], []
    for i, (layer, layer_b) in enumerate(zip(layers, layers_b)):
        if i == 0:
            top.append(f'<g clip-path="url(#clipA)">{layer}</g>')
            bottom.append(f'<g clip-path="url(#clipA)">{layer_b}</g>')
        else:
            top.append(layer)
            bottom.append(layer_b)
    # lower figure: same drawing turned half a turn, with a small shear (photo perspective)
    b_tf = f"matrix(-1 0 {-SHEAR} -1 {f(2 * CX + CY * SHEAR)} {f(2 * CY)})"
    # interleave so that layer order holds across both figures
    body = []
    for t, b in zip(top, bottom):
        body.append(t)
        body.append(f'<g transform="{b_tf}">{b}</g>')
    centre_band = (poly([(545, 757), (650, 757), (650, 762), (545, 762)], YELLOW) +
                   poly([(545, 770), (650, 770), (650, 791), (545, 791)], RED_DEEP) +
                   poly([(545, 795), (650, 795), (650, 801), (545, 801)], YELLOW) +
                   "".join(circle(x, 781, 4.5, WHITE, extra='data-feature="dot_center"') for x in (570, 597, 627)))
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {w} {h}" width="{w}" height="{h}">',
        f"<defs>{clip_a}{clip_frame}</defs>",
        f'<rect x="{CARD[0]}" y="{CARD[1]}" width="{CARD[2] - CARD[0]}" height="{CARD[3] - CARD[1]}" rx="{CARD_R}" fill="{PAPER}" stroke="{PAPER_EDGE}" stroke-width="3"/>',
        k_index((143, 127, 236, 262), False),
        heart((140, 290, 234, 388), "heart_small", False),
        heart((268, 238, 448, 435), "heart_large", False),
        k_index((962, 1308, 1056, 1455), True),
        heart((958, 1178, 1047, 1275), "heart_small", True),
        heart((746, 1125, 930, 1333), "heart_large", True),
        f'<g clip-path="url(#clipFrame)">{"".join(body)}{centre_band}</g>',
        f'<polygon points="{pts(FRAME)}" fill="none" stroke="{INK}" stroke-width="4"/>',
        "</svg>",
    ]
    return "\n".join(parts)


COUNTS = {"k_index": 2, "heart_small": 2, "heart_large": 2, "crown": 2, "crown_leaf": 18, "crown_dot": 4,
          "head": 2, "fist": 2, "hand": 2, "sword": 2, "ermine_drop": 30, "dot_center": 3}

if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "build"
    out.mkdir(parents=True, exist_ok=True)
    (out / "king-of-hearts.svg").write_text(build())
    (out / "features.json").write_text(json.dumps(COUNTS))
    print(out / "king-of-hearts.svg")
