"""Generator: a flat redraw of a King of Hearts playing card (stylized court figure).

Run from the delivery folder:
  uv run --no-project --isolated python -I source/make_graphic.py [out_dir]
Writes <out_dir>/king-of-hearts.svg and <out_dir>/features.json (default out_dir: build/).

Everything is in the cropped reference's pixel space (954 x 1473). The court figure is
two halves that are the same drawing turned half a turn about (CX, CY), so each layer
is written once for the top half and emitted twice. No <text>: the K is drawn from polygons.
All shapes are drawn from the numbers below; nothing is traced or embedded.
"""
import json
import math
import sys
from pathlib import Path

W, H = 954, 1473
CX, CY = 493, 726           # centre the two halves turn about
CARD_R = 42                 # corner radius of the card

# colours sampled from the reference (see SPEC.md)
PAPER = "#d9d5c0"
PANEL = "#d6d2bd"
RED = "#d8504a"
RED_DEEP = "#b8302f"
ORANGE = "#d9694f"
YELLOW = "#e4cb34"
BLUE = "#2f4a8c"
BLUE_FILL = "#2c4d86"
INK = "#1f1d1a"
OLIVE = "#7a783f"
SKIN = "#ddd8c3"
WHITE = "#e6e2d0"

FRAME = [(153, 117), (812, 117), (835, 1345), (158, 1345)]
LINE = 3.6                  # standard blue line weight

features = {}


def tag(name):
    features[name] = features.get(name, 0) + 1
    return f'data-feature="{name}"'


def pts(points):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def poly(points, fill, extra=""):
    return f'<polygon points="{pts(points)}" fill="{fill}" {extra}/>'


def path(d, fill="none", stroke=None, sw=LINE, extra=""):
    s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"' if stroke else ""
    return f'<path d="{d}" fill="{fill}"{s} {extra}/>'


def heart(x, y, w, h, fill, extra=""):
    """Heart whose bounding box is x, y, w, h."""
    def P(u, v):
        return f"{x + u * w:.1f},{y + v * h:.1f}"
    d = (f"M{P(0.5, 1)} C{P(0.30, 0.86)} {P(0, 0.58)} {P(0, 0.30)} "
         f"C{P(0, 0.08)} {P(0.14, 0)} {P(0.28, 0)} "
         f"C{P(0.40, 0)} {P(0.48, 0.07)} {P(0.5, 0.20)} "
         f"C{P(0.52, 0.07)} {P(0.60, 0)} {P(0.72, 0)} "
         f"C{P(0.86, 0)} {P(1, 0.08)} {P(1, 0.30)} "
         f"C{P(1, 0.58)} {P(0.70, 0.86)} {P(0.5, 1)}Z")
    return path(d, fill, extra=extra)


def letter_k(x, y, fill):
    """Slab-serif K, 92 wide and 134 tall with its top-left at x, y, built from bars."""
    def p(pairs):
        return poly([(x + a, y + b) for a, b in pairs], fill)

    def r(a, b, w, h):
        return p([(a, b), (a + w, b), (a + w, b + h), (a, b + h)])
    return "".join([
        r(15, 0, 22, 134),                                  # stem
        r(0, 0, 52, 14), r(0, 120, 56, 14),                 # left serifs
        p([(37, 74), (37, 50), (68, 0), (92, 0)]),          # arm
        r(62, 0, 34, 14),                                   # top-right serif
        p([(37, 64), (60, 52), (96, 134), (70, 134)]),      # leg
        r(60, 120, 40, 14),                                 # foot serif
    ])


# ---------------------------------------------------------------- indices and big heart
def corner_index():
    return "".join([
        letter_k(40, 66, RED),
        heart(36, 228, 94, 98, RED, tag("index-heart")),
        heart(163, 176, 180, 199, RED, tag("pip-heart")),
    ])


# ---------------------------------------------------------------- court figure, top-half layers
def robe():
    out = []
    out.append(poly([(155, 440), (815, 440), (815, 726), (155, 726)], "#8c8a4c"))
    # upper-left shoulder: yellow bands with a white strip between
    out.append(path("M157,505 L246,463", stroke=YELLOW, sw=12))
    out.append(path("M157,550 L262,497", stroke=YELLOW, sw=12))
    out.append(poly([(157, 513), (240, 471), (252, 485), (157, 531)], WHITE))
    # olive field and red-orange panel on the left
    out.append(poly([(157, 556), (300, 548), (345, 726), (157, 726)], OLIVE))
    out.append(poly([(215, 520), (320, 560), (350, 640), (310, 726), (215, 726), (190, 640)], ORANGE))
    out.append(path("M210,580 L255,602 L212,628 L258,652 L214,678 L252,700", stroke=YELLOW, sw=9))
    out.append(path("M300,726 C250,660 275,610 330,590", stroke=YELLOW, sw=7))
    out.append(path("M338,726 C288,660 312,600 372,575", stroke=YELLOW, sw=7))
    # chest: black collar with red shield
    out.append(poly([(360, 478), (412, 450), (468, 462), (472, 548), (420, 566), (366, 524)], RED))
    out.append(path("M372,484 L412,458 L462,484", stroke=WHITE, sw=4))
    # centre: yellow banded leaf
    out.append(path("M452,468 C490,520 530,610 566,726", stroke=YELLOW, sw=15))
    out.append(path("M520,448 C566,528 596,630 606,726", stroke=YELLOW, sw=11))
    out.append(poly([(470, 470), (520, 450), (586, 560), (560, 650), (520, 560)], OLIVE))
    # right: red field, black zigzag strip, yellow arcs, white dots
    out.append(poly([(626, 480), (712, 470), (796, 560), (815, 726), (650, 726)], RED))
    out.append(poly([(702, 498), (772, 560), (742, 622), (798, 690), (770, 726), (690, 726), (718, 640), (680, 560)], INK))
    for dx, dy in ((708, 602), (690, 650), (778, 690)):
        out.append(f'<circle cx="{dx}" cy="{dy}" r="4.5" fill="{WHITE}" {tag("robe-dot")}/>')
    out.append(path("M650,468 C710,520 724,650 704,726", stroke=YELLOW, sw=9))
    out.append(path("M692,452 C772,540 802,640 800,726", stroke=YELLOW, sw=9))
    # white zigzag panel on the right edge
    out.append(poly([(776, 582), (812, 582), (812, 706), (776, 706)], INK))
    out.append(path("M782,588 L806,610 L782,632 L806,654 L782,676 L806,698", stroke=WHITE, sw=5))
    return out


def cuff_sleeve():
    """The right-hand sleeve under the sword hand, yellow zigzag cloth with red and blue bands."""
    out = [poly([(722, 322), (772, 322), (815, 448), (685, 448)], YELLOW),
           path("M706,415 L736,392 L760,415 L788,392 L812,415 M696,440 L736,424 L762,440 L790,424 L812,440", stroke=INK, sw=9),
           path("M703,432 L720,422 L737,432 M770,432 L787,422 L804,432", stroke=WHITE, sw=4),
           poly([(724, 322), (770, 322), (772, 334), (722, 334)], INK),
           poly([(685, 448), (815, 448), (815, 462), (685, 462)], RED),
           poly([(715, 462), (815, 462), (815, 530), (715, 530)], BLUE_FILL)]
    return out


def drop(cx, cy, s=1.0):
    """One ermine tail: a teardrop with its point up."""
    d = (f"M{cx:.1f},{cy - 16 * s:.1f} C{cx - 3 * s:.1f},{cy - 6 * s:.1f} {cx - 11 * s:.1f},{cy + 2 * s:.1f} {cx - 10 * s:.1f},{cy + 12 * s:.1f} "
         f"C{cx - 9 * s:.1f},{cy + 20 * s:.1f} {cx + 9 * s:.1f},{cy + 20 * s:.1f} {cx + 10 * s:.1f},{cy + 12 * s:.1f} "
         f"C{cx + 11 * s:.1f},{cy + 2 * s:.1f} {cx + 3 * s:.1f},{cy - 6 * s:.1f} {cx:.1f},{cy - 16 * s:.1f}Z")
    return path(d, BLUE_FILL, extra=tag("ermine-drop"))


R_DROPS = [(603, 482), (562, 510), (632, 527), (592, 560), (566, 604), (609, 622), (588, 668), (575, 722), (611, 735), (600, 775)]
S_DROPS = [(690, 915), (651, 950), (704, 960), (676, 990)]


def arms():
    out = []
    # long arm from under the hair down to the hand
    out.append(poly([(533, 440), (646, 440), (624, 800), (552, 800)], WHITE, f'stroke="{BLUE}" stroke-width="{LINE}"'))
    out += [drop(x, y) for x, y in R_DROPS]
    # sleeve beyond the hand
    out.append(poly([(612, 892), (690, 866), (762, 992), (668, 1018)], WHITE, f'stroke="{BLUE}" stroke-width="{LINE}"'))
    out += [drop(x, y) for x, y in S_DROPS]
    # hand with four fingers pointing left
    out.append(path("M690,826 C690,800 650,790 618,794 L566,800 C538,804 522,818 530,834 C524,846 528,858 538,864 "
                    "C532,874 540,886 556,888 L640,896 C676,898 696,880 690,826Z", WHITE, BLUE, LINE))
    for fy in (820, 836, 852, 870):
        out.append(path(f"M{538 + (fy % 7)},{fy} L596,{fy - 2}", stroke=BLUE, sw=3, extra=tag("finger-line")))
    return out


def hair_strands():
    """13 strands across the hair mass, each curving from the top edge down to the rounded bottom."""
    out = []
    n = 13
    for i in range(n):
        t = i / (n - 1)
        x0 = 520 + 118 * t
        y0 = 220 + 2 * t
        # strands end along the bottom curve of the hair mass
        x1 = 530 + 150 * t
        y1 = 408 - 120 * t * t + 30 * (1 - t)
        bulge = 20 + 55 * t
        d = f"M{x0:.1f},{y0:.1f} C{x0 + bulge * 0.6:.1f},{y0 + 70:.1f} {x1 + bulge:.1f},{y1 - 85:.1f} {x1:.1f},{y1:.1f}"
        out.append(path(d, stroke=BLUE, sw=3.3, extra=tag("hair-strand")))
    return out


def spiral(cx, cy, r, turns=2.0, clockwise=True, start=0.0):
    """A spiral curl drawn as a polyline."""
    steps = int(24 * turns)
    pts_ = []
    for k in range(steps + 1):
        t = k / steps
        a = start + (1 if clockwise else -1) * 2 * math.pi * turns * t
        rr = r * (1 - 0.82 * t)
        pts_.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts_)
    return path(d, stroke=BLUE, sw=3.4, extra=tag("curl"))


def head():
    out = []
    # crown
    out.append(poly([(290, 118), (688, 118), (640, 206), (346, 206)], YELLOW))
    out.append(poly([(346, 190), (640, 190), (640, 206), (346, 206)], RED_DEEP))
    out.append(poly([(346, 204), (640, 204), (636, 220), (350, 220)], INK))
    out.append(path("M300,128 L680,128", stroke=INK, sw=2))
    leaves = [(357, 148, -35), (396, 142, -10), (436, 148, 38), (532, 148, -38), (572, 142, 12), (612, 148, 40),
              (310, 130, -40), (372, 134, 8), (655, 132, 38)]
    for lx, ly, ang in leaves:
        out.append(f'<ellipse cx="{lx}" cy="{ly}" rx="5" ry="15" fill="{INK}" transform="rotate({ang} {lx} {ly})" {tag("crown-leaf")}/>')
    for dx in (413, 489):
        out.append(f'<circle cx="{dx}" cy="152" r="4.5" fill="{INK}" {tag("crown-dot")}/>')
    out.append(path("M352,172 C420,184 560,184 636,172", stroke=INK, sw=3))
    # hair mass
    out.append(path("M516,220 C610,214 668,240 682,310 C700,372 690,414 636,434 C596,448 548,444 528,420 L516,380Z",
                    WHITE, BLUE, LINE))
    out += hair_strands()
    # sword: blade, grip, guard and fist
    out.append(poly([(636, 192), (704, 226), (700, 268), (636, 232)], "#d0cdbb", f'stroke="{BLUE}" stroke-width="1.8"'))
    out.append(path("M744,172 C760,160 786,166 784,184 C782,200 764,200 760,192", stroke=YELLOW, sw=11))
    out.append(path("M752,186 C730,216 712,262 686,298", stroke=YELLOW, sw=15))
    out.append(path("M672,296 L704,304", stroke=YELLOW, sw=12))
    out.append(f'<circle cx="797" cy="262" r="13" fill="{YELLOW}" stroke="{BLUE}" stroke-width="2"/>')
    out.append(path("M702,240 C702,222 722,212 752,216 C778,214 788,230 786,268 L784,300 C770,312 730,318 716,308 C706,284 700,262 702,240Z",
                    WHITE, BLUE, LINE))
    for fx in (726, 746, 766):
        out.append(path(f"M{fx},218 L{fx + 2},258", stroke=BLUE, sw=3, extra=tag("finger-line")))
    # face
    out.append(path("M350,222 C348,300 346,370 360,408 C390,436 450,450 504,420 C520,380 522,300 516,222 C470,214 400,214 350,222Z",
                    SKIN, BLUE, LINE))
    out.append(path("M358,262 C350,300 350,330 356,370", stroke=BLUE, sw=3))
    # brows, eyes, nose, moustache, mouth
    out.append(path("M364,252 C386,238 410,240 430,246", stroke=BLUE, sw=4))
    out.append(path("M446,240 C470,238 492,246 506,258", stroke=BLUE, sw=4))
    for ex in (390, 478):
        out.append(path(f"M{ex - 26},284 C{ex - 12},268 {ex + 12},268 {ex + 28},286 C{ex + 12},296 {ex - 12},296 {ex - 26},284Z",
                        "#e8e4d4", BLUE, 2.4))
        out.append(f'<circle cx="{ex + 2}" cy="283" r="9" fill="#5b6ea2"/>')
        out.append(f'<circle cx="{ex + 2}" cy="283" r="4" fill="{BLUE}"/>')
    out.append(path("M416,300 C406,322 400,340 410,350 C422,358 438,352 440,340", stroke=BLUE, sw=3))
    out.append(path("M396,382 C412,366 440,368 466,378 C448,392 418,396 396,382Z", BLUE_FILL, BLUE, 2))
    out.append(path("M420,398 C428,404 440,404 448,398", stroke=BLUE, sw=2.4))
    # beard dots and curls (5 per head)
    for i in range(7):
        out.append(path(f"M{380 + i * 17},{410 + (i % 3) * 3} L{384 + i * 17},{428 + (i % 3) * 3}", stroke=BLUE, sw=2.2))
    out.append(spiral(367, 404, 36, 2.1, True, 3.4))
    out.append(spiral(338, 295, 17, 1.8, False, 0.4))
    out.append(spiral(353, 358, 18, 1.8, True, 3.0))
    out.append(spiral(497, 405, 25, 1.9, False, 3.2))
    out.append(spiral(570, 408, 42, 2.0, False, 4.4))
    # shadow under the chin
    out.append(poly([(362, 440), (470, 452), (470, 480), (366, 482)], INK))
    return out


def figure():
    top = lambda items: "".join(items)
    flip = f'transform="rotate(180 {CX} {CY})"'
    clip_top = f'<clipPath id="top"><rect x="0" y="0" width="{W}" height="{CY}"/></clipPath>'
    clip_bot = f'<clipPath id="bot"><rect x="0" y="{CY}" width="{W}" height="{H}"/></clipPath>'
    frame_clip = f'<clipPath id="frame"><polygon points="{pts(FRAME)}"/></clipPath>'
    parts = [f"<defs>{clip_top}{clip_bot}{frame_clip}</defs>",
             f'<g clip-path="url(#frame)">']
    # robes, each held to its own half so they do not overlap
    parts.append(f'<g clip-path="url(#top)">{top(robe() + cuff_sleeve())}</g>')
    parts.append(f'<g {flip}><g clip-path="url(#top)">{top(robe() + cuff_sleeve())}</g></g>')
    # centre bar with three dots
    parts.append(f'<rect x="{CX - 70}" y="{CY - 12}" width="140" height="24" fill="{RED}"/>')
    parts.append(f'<rect x="{CX - 70}" y="{CY - 17}" width="140" height="4" fill="{YELLOW}"/><rect x="{CX - 70}" y="{CY + 13}" width="140" height="4" fill="{YELLOW}"/>')
    for dx in (-36, 0, 36):
        parts.append(f'<circle cx="{CX + dx}" cy="{CY}" r="4.5" fill="{WHITE}" {tag("bar-dot")}/>')
    # arms, then heads
    parts.append(top(arms()))
    parts.append(f'<g {flip}>{top(arms_flipped())}</g>')
    parts.append(top(head()))
    parts.append(f'<g {flip}>{top(head_flipped())}</g>')
    parts.append("</g>")
    return "".join(parts)


def _quiet(fn):
    """Run a layer a second time for the turned half without counting its features twice
    as a different feature: counts are for the whole card, so they are counted."""
    return fn()


def arms_flipped():
    return _quiet(arms)


def head_flipped():
    return _quiet(head)


def build():
    features.clear()
    frame = (f'<polygon points="{pts(FRAME)}" fill="{PANEL}" stroke="{BLUE}" stroke-width="3.4" stroke-linejoin="round"/>')
    turned = f'<g transform="rotate(180 {CX} {CY})">{corner_index()}</g>'
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        f'<defs><linearGradient id="paper" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e0dcc4"/><stop offset="1" stop-color="#c3bdae"/></linearGradient></defs>',
        f'<rect x="0" y="0" width="{W}" height="{H}" rx="{CARD_R}" fill="url(#paper)"/>',
        frame,
        corner_index(),
        turned,
        figure(),
        "</svg>",
    ]
    # index features appear twice (the turned copy re-ran corner_index)
    return "\n".join(parts)


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "build")
    out.mkdir(parents=True, exist_ok=True)
    svg = build()
    (out / "king-of-hearts.svg").write_text(svg)
    (out / "features.json").write_text(json.dumps(features, indent=1, sort_keys=True))
    print(out / "king-of-hearts.svg")
    print(json.dumps(features, sort_keys=True))
