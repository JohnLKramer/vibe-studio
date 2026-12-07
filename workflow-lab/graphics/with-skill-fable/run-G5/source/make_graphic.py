"""King of Hearts: a flat SVG drawn from parameters.

Run:  uv run --no-project --isolated python -I source/make_graphic.py [out_dir]
Writes <out_dir>/king-of-hearts.svg and <out_dir>/features.json (default out_dir: build/).

Coordinates are card pixels of reference/cropped.png (964 x 1475). The court figure is
symmetric under a half turn about the inner frame's centre, so `half()` draws the upper
half once and the file holds it twice, the second copy rotated and clipped to the lower
territory. Every piece of lettering is a polygon; nothing comes from a font.
Feature counts in features.json come from SPEC.md (read off the reference), not from here.
"""
import json
import math
import sys
from pathlib import Path

W, H = 964, 1475
CORNER = 40
FRAME = (155, 119, 818, 1345)            # x0 y0 x1 y1 of the inner frame
CX, CY = (FRAME[0] + FRAME[2]) / 2, (FRAME[1] + FRAME[3]) / 2

PAPER = "#e2dbc0"
RED = "#c8232f"
YELLOW = "#e0cc3e"
BLUE = "#1f3350"
INK = "#2a3352"
BLACK = "#262a22"
WHITE = "#ecebe3"

# Point-symmetric boundary between the upright king and the turned one, left frame to centre.
HALF_BOUNDARY = [(155, 934), (370, 934), (370, 990), (465, 990), (465, 810), (CX, CY)]


def pts(points):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def poly(points, fill, stroke=None, sw=0, extra=""):
    s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else ""
    return f'<polygon points="{pts(points)}" fill="{fill}"{s}{extra}/>'


def line(points, stroke, sw, extra="", close=False):
    tag = "polygon" if close else "polyline"
    return f'<{tag} points="{pts(points)}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"{extra}/>'


def path(d, fill="none", stroke=None, sw=0, extra=""):
    s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"' if stroke else ""
    return f'<path d="{d}" fill="{fill}"{s}{extra}/>'


def rot(p):
    """The half turn about the frame centre."""
    return 2 * CX - p[0], 2 * CY - p[1]


def heart(cx, cy, w, h):
    """A heart with a deep narrow notch and nearly straight lower sides, as on the reference."""
    y0 = cy - h / 2
    return (f"M{cx},{y0 + 0.21 * h} "
            f"C{cx - 0.06 * w},{y0 + 0.02 * h} {cx - 0.52 * w},{y0 - 0.08 * h} {cx - 0.5 * w},{y0 + 0.24 * h} "
            f"C{cx - 0.49 * w},{y0 + 0.46 * h} {cx - 0.2 * w},{y0 + 0.7 * h} {cx},{y0 + h} "
            f"C{cx + 0.2 * w},{y0 + 0.7 * h} {cx + 0.49 * w},{y0 + 0.46 * h} {cx + 0.5 * w},{y0 + 0.24 * h} "
            f"C{cx + 0.52 * w},{y0 - 0.08 * h} {cx + 0.06 * w},{y0 + 0.02 * h} {cx},{y0 + 0.21 * h}Z")


def drop(cx, cy, s, angle, feature):
    """An ermine drop: round head at (cx, cy), tail of length s pointing up, turned by angle degrees."""
    r = 0.42 * s
    d = (f"M0,{-s} C{-0.12 * s},{-0.55 * s} {-r},{-0.45 * s} {-r},0 "
         f"A{r},{r} 0 1 0 {r},0 C{r},{-0.45 * s} {0.12 * s},{-0.55 * s} 0,{-s}Z")
    return f'<path data-feature="{feature}" transform="translate({cx} {cy}) rotate({angle})" d="{d}" fill="{BLUE}"/>'


def spiral(cx, cy, r0, r1, turns, sw, start_deg=0, feature="curl"):
    """A curl: a polyline spiral from radius r0 to r1 over `turns` turns."""
    n = int(40 * turns)
    points = []
    for i in range(n + 1):
        t = i / n
        a = math.radians(start_deg) + t * turns * 2 * math.pi
        r = r0 + (r1 - r0) * t
        points.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return line(points, INK, sw, extra=f' data-feature="{feature}"' if feature else "")


def arc(cx, cy, rx, ry, a0, a1, sw, stroke=INK, n=24, extra=""):
    points = [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
               cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    return line(points, stroke, sw, extra=extra)


# ---------------------------------------------------------------- index and pips

def letter_k(x, y, w, h):
    """A serif capital K filling the box x, y, w, h, as polygons."""
    sx = x + 0.12 * w                     # stem left
    st = 0.22 * w                         # stem width
    serif = 0.08 * h
    parts = [
        poly([(sx, y), (sx + st, y), (sx + st, y + h), (sx, y + h)], RED),
        poly([(x, y), (sx + st + 0.14 * w, y), (sx + st + 0.14 * w, y + serif), (x, y + serif)], RED),
        poly([(x, y + h - serif), (sx + st + 0.14 * w, y + h - serif), (sx + st + 0.14 * w, y + h), (x, y + h)], RED),
        # upper arm
        poly([(sx + st, y + 0.46 * h), (x + 0.74 * w, y), (x + w, y), (x + w, y + serif), (sx + st + 0.14 * w, y + 0.6 * h),
              (sx + st, y + 0.66 * h)], RED),
        # lower leg
        poly([(sx + st + 0.04 * w, y + 0.5 * h), (sx + st + 0.22 * w, y + 0.44 * h), (x + w, y + h - serif), (x + w, y + h),
              (x + 0.72 * w, y + h), (sx + st, y + 0.64 * h)], RED),
    ]
    return f'<g data-feature="index-k">{"".join(parts)}</g>'


def index_corner():
    return (letter_k(41, 67, 92, 136)
            + path(heart(84.5, 278.5, 93, 99), RED, extra=' data-feature="index-heart"'))


def big_heart():
    return path(heart(254.5, 277, 180, 198), RED, extra=' data-feature="pip"')


# ---------------------------------------------------------------- crown

def crown():
    """A yellow band whose lower edge bows down in the middle, with sprays, dots and stripes."""
    top_l, top_r, y_top = 283, 700, FRAME[1] - 1
    bot_l, bot_r = 326, 660
    sag = 6                                     # how far the lower edge dips at the centre
    mid = (bot_l + bot_r) / 2

    def bowed_band(y_a, y_b, color, grow=0):
        """A band between two bowed edges at y_a (top) and y_b (bottom); grow widens the lower edge."""
        return path(f"M{bot_l},{y_a} Q{mid},{y_a + sag * 2} {bot_r},{y_a} L{bot_r + grow},{y_b} "
                    f"Q{mid},{y_b + sag * 2} {bot_l - grow},{y_b} Z", color)

    body = path(f"M{top_l},{y_top} L{top_r},{y_top} L{bot_r},201 Q{mid},{201 + sag * 2} {bot_l},201 Z", YELLOW)
    red = bowed_band(201, 211, RED, 1)
    blk = bowed_band(211, 223, BLACK, 3)
    out = [body, red, blk]
    centres = [318, 418, 518, 618]
    for cx in centres:
        leaves = []
        for ang, dx, dy in ((0, 0, 0), (-32, -19, 6), (32, 19, 6), (-62, -36, 19), (62, 36, 19)):
            leaves.append(f'<ellipse cx="{cx + dx}" cy="{152 + dy}" rx="7" ry="22" fill="{BLACK}" '
                          f'transform="rotate({ang} {cx + dx} {152 + dy})"/>')
        out.append(f'<g data-feature="crown-spray">{"".join(leaves)}</g>')
        # scallop under each spray, sagging with the band
        dip = sag * (1 - ((cx - 490) / 170) ** 2)
        out.append(arc(cx, 176 + dip * 0.5, 46, 14, 200, 340, 5, stroke=BLACK))
        out.append(poly([(cx - 48, 183 + dip * 0.5), (cx - 56, 183 + dip * 0.5), (cx - 52, 195 + dip * 0.5)], BLACK))
    out.append(poly([(664, 183), (672, 183), (668, 195)], BLACK))
    for cx in (368, 468, 568):
        out.append(f'<circle data-feature="crown-dot" cx="{cx}" cy="146" r="7.5" fill="{BLACK}"/>')
    return "".join(out)


# ---------------------------------------------------------------- face and hair (the seed region)

def hair():
    """The mane falling to the right: one white shape, dense curved hatching, one big curl."""
    shape = ("M520,205 C600,196 692,230 692,330 C692,405 672,450 620,460 C580,468 556,450 556,425 "
             "L552,212 Z")
    out = [path(shape, WHITE, INK, 3)]
    # hatch lines spread across the whole mane: each starts along the top edge and
    # falls to the bottom edge, bowing gently to the right like the mane's outline
    n = 20
    for i in range(n):
        t = i / (n - 1)
        sx, sy = 526 + 160 * t, 210 + 8 * math.sin(math.pi * t) - 4 * t
        ex, ey = 566 + 110 * t, 452 - 14 * t
        bow = 22 + 18 * t
        d = f"M{sx:.1f},{sy:.1f} C{sx + bow:.1f},{sy + 80:.1f} {ex + bow * 0.6:.1f},{ey - 90:.1f} {ex:.1f},{ey:.1f}"
        out.append(path(d, stroke=INK, sw=2.4))
    out.append(spiral(600, 420, 2, 30, 1.75, 3.2, start_deg=90))
    return "".join(out)


def face():
    out = []
    # head and left strands
    out.append(path("M376,214 C364,290 368,380 402,422 C436,454 520,454 548,422 C564,390 562,300 554,214 Z", WHITE, INK, 3))
    out.append(path("M374,250 C350,270 348,340 362,400", stroke=INK, sw=2.5))
    out.append(spiral(350, 292, 2, 16, 1.5, 2.5, start_deg=180))
    # brows: outer ends low, inner ends high (the worried look)
    out.append(path("M392,280 C404,254 434,248 454,258", stroke=INK, sw=4.5))
    out.append(path("M480,258 C500,248 528,254 544,282", stroke=INK, sw=4.5))
    # eyes: heavy upper lids, the pupil half covered
    for cx in (424, 514):
        out.append(path(f"M{cx - 22},{280} C{cx - 10},{266} {cx + 10},{266} {cx + 22},{280} "
                        f"C{cx + 10},{290} {cx - 10},{290} {cx - 22},{280}Z", WHITE, INK, 2.5, extra=' data-feature="eye"'))
        out.append(f'<circle cx="{cx}" cy="280" r="7" fill="{INK}"/>')
        out.append(path(f"M{cx - 22},{280} C{cx - 10},{268} {cx + 10},{268} {cx + 22},{280}", WHITE, INK, 3))
        out.append(path(f"M{cx - 26},{272} C{cx - 12},{258} {cx + 12},{258} {cx + 26},{272}", stroke=INK, sw=2.5))
        out.append(path(f"M{cx - 24},{294} C{cx - 10},{302} {cx + 10},{302} {cx + 24},{294}", stroke=INK, sw=2))
    # nose: long, with a curled nostril on the left
    out.append(path("M468,264 C462,300 456,322 462,340 C470,348 482,342 480,334", stroke=INK, sw=3))
    out.append(spiral(448, 338, 1, 8, 1.2, 2.5, start_deg=90, feature=None))
    # mustache and mouth
    out.append(path("M466,358 C451,352 434,356 426,372 C438,368 454,368 466,364 C478,368 494,368 506,372 "
                    "C498,356 481,352 466,358Z", INK))
    out.append(path("M446,388 C458,384 474,384 486,388", stroke=INK, sw=3))
    # beard: a few hatch strokes radiating down from the jaw
    for i in range(9):
        t = i / 8
        x0 = 384 + 150 * t
        bow = (t - 0.5) * 30
        out.append(path(f"M{x0:.1f},{398 + 12 * math.sin(math.pi * t):.1f} C{x0 + bow:.1f},{420} {x0 + bow:.1f},{430} {x0 + bow * 0.6:.1f},{442}",
                        stroke=INK, sw=2))
    # beard lobes with curls
    out.append(path("M352,400 C330,420 345,455 380,450 C410,446 415,415 400,400", WHITE, INK, 2.5))
    out.append(spiral(368, 428, 2, 15, 1.5, 2.5, start_deg=0))
    out.append(path("M478,415 C463,445 488,462 513,452 C538,442 538,415 523,402", WHITE, INK, 2.5))
    out.append(spiral(501, 436, 2, 15, 1.5, 2.5, start_deg=0))
    return "".join(out)


def collar():
    return (poly([(338, 445), (540, 445), (505, 505), (375, 505)], BLACK)
            + line([(365, 452), (440, 492), (515, 452)], RED, 9))


# ---------------------------------------------------------------- sword, fist and sleeve

def sword():
    out = []
    # blade from the frame top to the guard
    ax, ay, bx, by = 652, 128, 706, 243     # the tip sits behind the crown's right end
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy)
    nx, ny = -dy / L * 17, dx / L * 17
    out.append(poly([(ax + nx, ay + ny), (bx + nx, by + ny), (bx - nx, by - ny), (ax - nx, ay - ny)], WHITE, INK, 3,
                    extra=' data-feature="sword"'))
    out.append(line([(ax, ay), (bx, by)], INK, 2))
    # crossguard
    gx0, gy0, gx1, gy1 = 748, 182, 686, 305
    gdx, gdy = gx1 - gx0, gy1 - gy0
    gl = math.hypot(gdx, gdy)
    gnx, gny = -gdy / gl * 9, gdx / gl * 9
    out.append(poly([(gx0 + gnx, gy0 + gny), (gx1 + gnx, gy1 + gny), (gx1 - gnx, gy1 - gny), (gx0 - gnx, gy0 - gny)], YELLOW, INK, 2.5))
    out.append(f'<circle cx="{gx0 + 4}" cy="{gy0 - 4}" r="9" fill="{YELLOW}" stroke="{INK}" stroke-width="2.5"/>')
    out.append(f'<circle cx="{gx1 - 4}" cy="{gy1 + 4}" r="9" fill="{YELLOW}" stroke="{INK}" stroke-width="2.5"/>')
    # handle and pommel
    out.append(line([(717, 243), (806, 268)], INK, 16))
    out.append(line([(717, 243), (806, 268)], YELLOW, 11))
    out.append(f'<circle cx="810" cy="269" r="12" fill="{YELLOW}" stroke="{INK}" stroke-width="2.5"/>')
    # fist, narrower than the handle so the pommel shows beyond it
    out.append(path("M724,238 C722,222 736,214 752,216 L778,223 C792,227 798,240 795,256 L792,300 "
                    "C790,312 780,316 770,314 L738,310 C726,308 720,296 722,284 Z", WHITE, INK, 3,
                    extra=' data-feature="hand"'))
    for x in (736, 752, 768, 784):
        out.append(path(f"M{x - 7},{240} C{x - 5},{230} {x + 5},{230} {x + 7},{240}", stroke=INK, sw=2.5))
    out.append(path("M726,262 C740,256 758,258 768,266", stroke=INK, sw=2))
    # wrist and bracelet
    out.append(poly([(732, 300), (790, 300), (790, 338), (732, 338)], WHITE, INK, 3))
    out.append(poly([(724, 334), (798, 334), (800, 352), (722, 352)], YELLOW, INK, 2.5))
    return "".join(out)


def sword_sleeve():
    top_l, top_r, y0 = 700, 803, 350
    bot_l, bot_r, y1 = 684, 816, 462
    trap = [(top_l, y0), (top_r, y0), (bot_r, y1), (bot_l, y1)]
    out = [f'<clipPath id="sleeveClip"><polygon points="{pts(trap)}"/></clipPath>',
           poly(trap, BLACK)]
    inner = []
    for row, y in enumerate((356, 386, 416)):
        zig = []
        x0, x1 = 676, 824
        n = 4
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            zig.append((x, y + (18 if i % 2 else 0)))
        inner.append(line(zig, YELLOW, 11))
    for cx in (717, 783):
        inner.append(line([(cx - 14, 456), (cx, 440), (cx + 14, 456)], WHITE, 5, extra=' data-feature="white-chevron"'))
    out.append(f'<g clip-path="url(#sleeveClip)">{"".join(inner)}</g>')
    out.append(poly(trap, "none", INK, 3))
    out.append(poly([(682, 462), (818, 462), (818, 477), (680, 477)], RED, INK, 2))
    # blue band running right from the sleeve, red robe to its left
    out.append(poly([(594, 474), (690, 476), (700, 532), (594, 532)], RED))
    out.append(line([(604, 476), (640, 532)], YELLOW, 7))
    out.append(poly([(690, 476), (818, 470), (818, 532), (700, 532)], BLUE, INK, 2.5))
    return "".join(out)


# ---------------------------------------------------------------- robe, sleeve, hand, stole

def robe():
    region = [(155, 380), (258, 380), (340, 445), (520, 445), (560, 480), (508, 480), (508, 654), (CX, CY),
              (465, 810), (465, 990), (370, 990), (370, 934), (155, 934)]
    out = [f'<clipPath id="robeClip"><polygon points="{pts(region)}"/></clipPath>']
    inner = [poly(region, RED)]
    # shoulder: yellow and black diagonals
    for i, (c, w) in enumerate(((YELLOW, 14), (BLACK, 10), (YELLOW, 14), (BLACK, 10))):
        off = 24 * i
        inner.append(line([(150 + off, 380), (260 + off, 480)], c, w))
    # bands running down the left robe, slightly bowed
    def band(x, w, color, bow=18):
        return path(f"M{x},470 Q{x - bow},700 {x + 10},940", stroke=color, sw=w)
    inner.append(band(165, 14, YELLOW))
    inner.append(band(185, 36, BLACK))
    inner.append(band(205, 8, YELLOW))
    inner.append(band(236, 30, YELLOW))
    inner.append(band(258, 10, BLACK))
    inner.append(band(296, 46, BLACK))
    inner.append(band(328, 10, YELLOW))
    inner.append(band(352, 24, YELLOW))
    # the strip between the stole and the centre, and the torso under the collar
    inner.append(line([(470, 640), (492, 820)], YELLOW, 30))
    inner.append(line([(455, 470), (560, 470)], BLACK, 40))
    inner.append(poly([(340, 380), (560, 380), (560, 470), (340, 470)], BLACK))
    # white zigzag on the black edge band
    zig = [(178 + (14 if i % 2 else 0) - 10 * (i / 8), 600 + i * 30) for i in range(9)]
    inner.append(line(zig, WHITE, 5))
    # red triangles and white dots on the inner black band
    for i, y in enumerate((700, 770, 840, 910)):
        bx = 296 - 18 * math.sin(math.pi * (y - 470) / 470)
        inner.append(poly([(bx - 23, y - 26), (bx + 23, y - 26), (bx, y + 2)], RED))
        inner.append(f'<circle data-feature="robe-dot" cx="{bx:.1f}" cy="{y + 16}" r="6" fill="{WHITE}"/>')
    # chevron ornament at the shoulder, under the sleeve edge
    inner.append(poly([(215, 545), (310, 545), (310, 660), (215, 660)], BLACK))
    for k in range(3):
        y = 560 + k * 26
        inner.append(line([(222, y), (262, y + 40), (302, y)], YELLOW, 7))
    # yellow line between torso and stole
    inner.append(line([(478, 500), (492, 650)], YELLOW, 6))
    out.append(f'<g clip-path="url(#robeClip)">{"".join(inner)}</g>')
    return "".join(out)


def ermine_sleeve():
    out = [poly([(236, 416), (374, 416), (456, 560), (456, 606), (300, 606), (300, 560)], WHITE, INK, 3)]
    for (x, y, a) in ((263, 468, -20), (305, 446, -15), (310, 492, -10), (312, 532, -10), (352, 522, -15)):
        out.append(drop(x, y, 22, a, "drop-sleeve"))
    return "".join(out)


def hand():
    out = [path("M300,560 C300,548 312,542 330,542 L440,546 C462,548 470,566 468,584 L466,636 "
                "C464,654 450,660 432,660 L318,660 C304,660 298,648 298,636 Z", WHITE, INK, 3, extra=' data-feature="hand"')]
    for i, y in enumerate((566, 590, 614, 638)):
        out.append(path(f"M{372 + 4 * i},{y} L{452 - 6 * i},{y + 2}", stroke=INK, sw=2.5, extra=' data-feature="finger"'))
    out.append(path("M312,556 C330,548 350,552 362,570", stroke=INK, sw=2.5))
    return "".join(out)


def stole():
    out = [poly([(375, 655), (460, 655), (460, 986), (375, 986)], WHITE, INK, 3)]
    rows = ((665, (415,)), (715, (392, 440)), (770, (415,)), (825, (392, 440)), (880, (415,)), (935, (392, 440)), (975, (415,)))
    for y, xs in rows:
        for x in xs:
            out.append(drop(x, y, 24, -8 if x < 415 else 8, "drop-stole"))
    return "".join(out)


# ---------------------------------------------------------------- assembly

def full_boundary():
    b = HALF_BOUNDARY
    return b + [rot(p) for p in reversed(b[:-1])]


def offset_polyline(points, d):
    """Shift a polyline by d along its right-hand normal, with mitred corners."""
    normals = []
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        normals.append((-dy / L, dx / L))
    out = []
    for i, p in enumerate(points):
        if i == 0:
            n = normals[0]
        elif i == len(points) - 1:
            n = normals[-1]
        else:
            ax, ay = normals[i - 1]
            bx, by = normals[i]
            mx, my = ax + bx, ay + by
            m = math.hypot(mx, my)
            cos_half = (1 + ax * bx + ay * by) / m if m else 1
            n = (mx / m / cos_half, my / m / cos_half) if m else (ax, ay)
        out.append((p[0] + n[0] * d, p[1] + n[1] * d))
    return out


def clip_polygon(overlap=0.0):
    """The upright king's territory. With overlap > 0 the boundary moves that far into the
    other half, so the second copy overpaints the seam instead of leaving an anti-aliased gap."""
    boundary = full_boundary()
    if overlap:
        boundary = offset_polyline(boundary, overlap)
    return [(FRAME[0], FRAME[1]), (FRAME[2], FRAME[1])] + list(reversed(boundary))


def half(clip_id):
    """Everything the upright king owns, in upright coordinates."""
    figure = "".join([robe(), collar(), face(), hair(), sword_sleeve(), sword(), crown(), ermine_sleeve(), hand(), stole()])
    return (big_heart() + index_corner()
            + f'<g clip-path="url(#{clip_id})">{figure}</g>')


def build():
    x0, y0, x1, y1 = FRAME
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
             f'<defs><clipPath id="halfClip"><polygon points="{pts(clip_polygon())}"/></clipPath>'
             f'<clipPath id="halfClipWide"><polygon points="{pts(clip_polygon(1.5))}"/></clipPath></defs>',
             f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="{CORNER}" fill="{PAPER}"/>',
             half("halfClip"),
             f'<g transform="rotate(180 {CX} {CY})">{half("halfClipWide")}</g>',
             f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="none" stroke="{INK}" stroke-width="3"/>',
             "</svg>"]
    svg = "\n".join(parts)
    # the rotated copy repeats clipPath ids; make them unique
    second = svg.rfind('<g transform="rotate(180')
    tail = svg[second:].replace('id="sleeveClip"', 'id="sleeveClip2"').replace('url(#sleeveClip)', 'url(#sleeveClip2)')
    tail = tail.replace('id="robeClip"', 'id="robeClip2"').replace('url(#robeClip)', 'url(#robeClip2)')
    return svg[:second] + tail


FEATURES = {"index-k": 2, "index-heart": 2, "pip": 2, "crown-spray": 8, "crown-dot": 6, "drop-sleeve": 10,
            "drop-stole": 20, "curl": 8, "eye": 4, "hand": 4, "finger": 8, "robe-dot": 8, "white-chevron": 4, "sword": 2}


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "build"
    out.mkdir(parents=True, exist_ok=True)
    (out / "king-of-hearts.svg").write_text(build())
    (out / "features.json").write_text(json.dumps(FEATURES))
    print(out / "king-of-hearts.svg")
