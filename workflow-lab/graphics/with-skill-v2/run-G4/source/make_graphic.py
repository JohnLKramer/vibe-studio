"""Generator for the Joker card graphic. Every shape is drawn here from parameters.

Run (from the delivery folder):
  uv run --no-project --isolated python -I source/make_graphic.py <out_dir> [--seed]
Writes <out_dir>/joker.svg and <out_dir>/features.json.
--seed draws only the card and the king/bicycle region (Phase 3 seed).
Standard library only. No <text>, no fonts, no raster: all lettering is paths.
"""
import json
import math
import sys
from pathlib import Path

W, H = 600, 916
CARD = "#d4ceb4"
EDGE = "#b3ad92"
INK = "#0a0805"
CARD_RADIUS = 28


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def pts(points):
    return " ".join(f"{f(x)},{f(y)}" for x, y in points)


def poly(points, fill=CARD, stroke=INK, sw=3, extra=""):
    return f'<polygon points="{pts(points)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" {extra}/>'


def fillpoly(points, extra=""):
    return f'<polygon points="{pts(points)}" fill="{INK}" {extra}/>'


def line(x1, y1, x2, y2, sw=2, extra=""):
    return f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{INK}" stroke-width="{sw}" stroke-linecap="round" {extra}/>'


def stroke_path(d, sw=3, fill="none", extra="", color=INK):
    return f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def rect(x, y, w, h, fill=INK, extra=""):
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" fill="{fill}" {extra}/>'


def ellipse(cx, cy, rx, ry, fill="none", stroke=INK, sw=3, extra=""):
    return f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


# ---------------------------------------------------------------- spade / small marks
def spade(cx, cy, s, rot=0, feature="sleeve_spade"):
    """A spade about s tall, centred on cx, cy, rotated rot degrees."""
    d = (f"M0,{-s*0.5:.1f} C{s*0.55:.1f},{-s*0.1:.1f} {s*0.5:.1f},{s*0.3:.1f} {s*0.2:.1f},{s*0.28:.1f} "
         f"C{s*0.14:.1f},{s*0.27:.1f} {s*0.1:.1f},{s*0.3:.1f} {s*0.14:.1f},{s*0.5:.1f} L{-s*0.14:.1f},{s*0.5:.1f} "
         f"C{-s*0.1:.1f},{s*0.3:.1f} {-s*0.14:.1f},{s*0.27:.1f} {-s*0.2:.1f},{s*0.28:.1f} "
         f"C{-s*0.5:.1f},{s*0.3:.1f} {-s*0.55:.1f},{-s*0.1:.1f} 0,{-s*0.5:.1f}Z")
    return f'<path data-feature="{feature}" transform="translate({f(cx)} {f(cy)}) rotate({f(rot)})" d="{d}" fill="{INK}"/>'


# ---------------------------------------------------------------- king and bicycle (hard region, stylized)
def hatch_fan(x0, x1, ybase, ytop, n, lean=0.0, sw=2.0):
    """Grass tuft: n strokes fanning up from a base line."""
    out = []
    for i in range(n):
        t = i / (n - 1)
        xb = x0 + (x1 - x0) * t
        top = ytop + 10 * math.sin(i * 2.3)
        xt = xb + lean + ((xb - (x0 + x1) / 2) * 0.4)
        out.append(line(xb, ybase, xt, top, sw))
    return "".join(out)


def ground_hatch(rows, x_left, x_right, y0, dy, seg, gap, sw=1.8, slope=-0.12):
    out = []
    for r in range(rows):
        y = y0 + r * dy
        x = x_left + (r % 3) * 7
        # the strokes thin out toward both ends of each row
        while x < x_right:
            edge = min(x - x_left, x_right - x) / (x_right - x_left)
            if edge > 0.06 * (1 + (r % 2)):
                out.append(line(x, y, x + seg, y + slope * seg, sw))
            x += seg + gap
    return "".join(out)


def spokes(cx, cy, rx, ry, n, tag):
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n + 0.1
        out.append(line(cx, cy, cx + rx * math.cos(a), cy + ry * math.sin(a), 1.7, f'data-feature="{tag}"'))
    return "".join(out)


def king():
    p = []
    # ground first so the wheels sit on top of it
    p.append(hatch_fan(72, 146, 652, 566, 14, lean=6))
    
    p.append(ground_hatch(13, 70, 505, 650, 9.5, 17, 4, sw=2.0))
    p.append(ellipse(232, 722, 40, 9, fill=INK, stroke="none", sw=0))
    # milestone
    p.append(poly([(418, 608), (446, 593), (498, 593), (471, 606)], sw=3))
    p.append(poly([(471, 606), (498, 593), (528, 642), (526, 684), (473, 693)], sw=3))
    for i in range(9):
        p.append(line(478 + i * 5, 612 + i * 6.5, 498 + i * 3.4, 640 + i * 6, 1.6))
    p.append(poly([(418, 608), (471, 606), (473, 693), (421, 699)], sw=3))
    for i, cx in enumerate((429, 444, 459)):
        digit = ("eight", "zero", "eight")[i]
        if digit == "eight":
            g = ellipse(cx, 631, 4, 4.2, sw=2.2) + ellipse(cx, 640, 4.6, 4.8, sw=2.2)
        else:
            g = ellipse(cx, 636, 4.6, 8.5, sw=2.4)
        p.append(f'<g data-feature="milestone_digit">{g}</g>')
    p.append(hatch_fan(430, 505, 716, 668, 12, lean=2))
    # rear wheel (behind the trousers)
    p.append(ellipse(368, 604, 41, 101, sw=7, extra='data-feature="wheel"'))
    p.append(ellipse(368, 604, 33, 92, sw=1.8))
    p.append(spokes(368, 604, 34, 93, 24, "spoke_rear"))
    p.append(ellipse(372, 604, 7, 8, fill=INK, sw=0))
    # frame behind the legs
    p.append(line(262, 540, 372, 604, 5))
    p.append(line(214, 618, 372, 604, 3.5))
    # left leg and shoe behind the front wheel
    p.append(fillpoly([(172, 470), (226, 494), (246, 548), (206, 566), (170, 524)]))
    p.append(poly([(180, 470), (214, 488), (226, 530)], fill="none", sw=3))
    # right leg: striped trousers
    p.append('<clipPath id="trousers"><polygon points="282,462 330,454 386,476 384,534 352,572 300,566 284,520"/></clipPath>')
    p.append(poly([(282, 462), (330, 454), (386, 476), (384, 534), (352, 572), (300, 566), (284, 520)], sw=3.5))
    p.append('<g clip-path="url(#trousers)">' + "".join(line(270 + i * 12, 440, 250 + i * 12, 590, 7.5) for i in range(14)) + "</g>")
    p.append('<clipPath id="shin"><polygon points="286,568 332,570 320,612 276,612"/></clipPath>')
    p.append(poly([(286, 568), (332, 570), (320, 612), (276, 612)], sw=3))
    p.append('<g clip-path="url(#shin)">' + "".join(line(280 + i * 8, 566, 274 + i * 8, 614, 4.6) for i in range(7)) + "</g>")
    p.append(ellipse(308, 566, 25, 6, fill=INK, stroke="none", sw=0))
    p.append(poly([(268, 628), (312, 604), (326, 632), (282, 666)], sw=3))
    p.append(poly([(300, 640), (324, 650), (318, 660), (294, 652)], fill=INK, sw=2))
    # torso: striped vest
    p.append('<clipPath id="vest"><polygon points="236,392 322,392 320,466 240,466"/></clipPath>')
    p.append(poly([(236, 392), (322, 392), (320, 466), (240, 466)], sw=3))
    p.append('<g clip-path="url(#vest)">' + "".join(rect(240 + i * 11, 388, 5.5, 84) for i in range(8)) + "</g>")
    p.append(ellipse(274, 410, 11, 8, fill=CARD, sw=3))
    p.append(line(262, 410, 286, 410, 2.5))
    # V collar with teeth
    p.append(fillpoly([(230, 334), (277, 392), (358, 332), (342, 332), (277, 372), (246, 334)]))
    for i in range(6):
        t = i / 5
        p.append(fillpoly([(236 + t * 34, 342 + t * 28), (246 + t * 34, 342 + t * 28), (241 + t * 34, 356 + t * 28)], ""))
    # left sleeve with three spades
    p.append(poly([(184, 342), (216, 334), (248, 360), (240, 410), (206, 422), (180, 404), (176, 368)], sw=4))
    p.append(stroke_path("M182,350 C172,372 174,394 184,408", 7))
    p.append('<clipPath id="lsleeve"><polygon points="184,342 216,334 248,360 240,410 206,422 180,404 176,368"/></clipPath>')
    p.append('<g clip-path="url(#lsleeve)">' + "".join(line(160 + i * 9, 430, 200 + i * 9, 330, 2.6) for i in range(12)) + "</g>")
    p.append(spade(194, 352, 14, -30))
    p.append(spade(209, 369, 14, -35))
    p.append(spade(223, 384, 14, -40))
    # right sleeve with three spades and ruffle
    p.append(poly([(322, 352), (352, 336), (398, 338), (438, 340), (446, 372), (432, 404), (410, 432), (380, 454), (344, 460), (318, 432), (316, 384)], sw=4))
    for i in range(6):
        p.append(line(404 + i * 6, 342 + i * 3, 414 + i * 5, 410 + i * 5, 2.4))
    p.append('<clipPath id="rsleeve"><polygon points="322,352 352,336 398,338 438,340 446,372 432,404 410,432 380,454 344,460 318,432 316,384"/></clipPath>')
    p.append('<g clip-path="url(#rsleeve)">' + "".join(line(300 + i * 10, 470, 340 + i * 10, 330, 2.4) for i in range(16)) + "</g>")
    p.append(ellipse(364, 378, 28, 27, fill=CARD, sw=3))
    p.append(spade(384, 360, 17, 25))
    p.append(spade(361, 374, 17, 20))
    p.append(spade(346, 392, 17, 10))
    p.append(stroke_path("M330,440 C350,456 392,444 408,424", 4))
    # arms to the handlebar
    p.append(poly([(186, 440), (226, 436), (240, 470), (200, 482), (184, 466)], sw=3.5))
    p.append(poly([(318, 450), (344, 440), (352, 466), (326, 478)], sw=3))
    p.append(stroke_path("M188,474 C214,440 272,444 322,462", 5))
    # head: hair, face, beard, crown
    p.append(poly([(243, 288), (278, 280), (279, 338), (260, 344), (244, 322)], sw=3))
    for x in (252, 260, 268, 275):
        p.append(line(x, 290, x - 1, 334, 2))
    p.append(stroke_path("M246,318 C238,308 252,300 258,308 C262,316 250,322 246,314", 3))
    p.append(stroke_path("M270,342 C290,356 330,352 340,330", 3))
    p.append(poly([(278, 282), (336, 280), (338, 318), (304, 332), (280, 318)], sw=3))
    p.append(ellipse(302, 296, 8, 3, fill=INK, sw=0))
    p.append(ellipse(325, 296, 6, 2.6, fill=INK, sw=0))
    p.append(stroke_path("M314,298 C312,306 310,310 308,312 C312,316 318,314 318,312", 2.2))
    p.append(fillpoly([(272, 322), (300, 316), (338, 314), (336, 340), (306, 354), (280, 344)]))
    p.append(stroke_path("M296,320 C306,314 318,320 332,312", 3, color=CARD))
    p.append(ellipse(310, 338, 5, 5, fill="none", stroke=CARD, sw=2))
    p.append(ellipse(328, 330, 4, 4, fill="none", stroke=CARD, sw=2))
    p.append(poly([(218, 246), (252, 262), (284, 238), (318, 262), (348, 238), (338, 278), (230, 278)], sw=3.5))
    for i, cx in enumerate((218, 284, 348)):
        p.append(f'<circle data-feature="crown_peak" cx="{cx}" cy="{[246,238,238][i]}" r="2.5" fill="{INK}"/>')
    p.append(rect(232, 268, 104, 5))
    p.append(fillpoly([(244, 255), (252, 246), (260, 255)]))
    p.append(fillpoly([(308, 255), (316, 246), (324, 255)]))
    # front wheel (in front of the left leg)
    p.append(ellipse(212, 616, 64, 120, sw=8, extra='data-feature="wheel"'))
    p.append(ellipse(212, 616, 55, 110, sw=1.8))
    p.append(spokes(214, 618, 56, 111, 28, "spoke_front"))
    p.append(line(236, 472, 214, 618, 7))
    p.append(ellipse(214, 618, 13, 13, fill=CARD, sw=4))
    p.append(ellipse(214, 618, 5, 5, fill=INK, sw=0))
    return "".join(p)



# ---------------------------------------------------------------- lettering (JOKER) and monograms
def letter_j():
    d = "".join([
        rect(130, 106, 34, 6), rect(160, 106, 4, 14), rect(143, 110, 11, 92),
        stroke_path("M149,196 C150,232 130,246 110,242 C88,236 84,208 102,200 C116,194 130,206 122,218", 8),
        f'<circle cx="119" cy="218" r="5" fill="{INK}"/>',
    ])
    return f'<g data-feature="letter">{d}</g>'


def letter_o():
    outer = ellipse_path(204, 159, 32, 33)
    inner = ellipse_path(205, 159, 19.5, 28.5)
    return f'<path data-feature="letter" fill-rule="evenodd" fill="{INK}" d="{outer} {inner}"/>'


def ellipse_path(cx, cy, rx, ry):
    return (f"M{f(cx-rx)},{f(cy)} A{f(rx)},{f(ry)} 0 1,0 {f(cx+rx)},{f(cy)} A{f(rx)},{f(ry)} 0 1,0 {f(cx-rx)},{f(cy)}Z")


def letter_k():
    d = "".join([
        rect(245, 126, 26, 6), rect(245, 183, 26, 6), rect(252, 130, 11, 56),
        fillpoly([(262, 158), (296, 128), (304, 131), (270, 168)]), rect(296, 125, 17, 6),
        fillpoly([(272, 156), (286, 149), (312, 183), (298, 187)]), rect(294, 182, 24, 6),
    ])
    return f'<g data-feature="letter">{d}</g>'


def letter_e():
    d = "".join([
        rect(324, 129, 26, 6), rect(324, 186, 26, 6), rect(331, 132, 11, 56),
        rect(340, 129, 36, 6), rect(369, 129, 7, 16), rect(340, 187, 40, 6), rect(373, 172, 7, 21),
        rect(342, 158, 24, 5), rect(358, 152, 8, 17),
    ])
    return f'<g data-feature="letter" transform="rotate(2 352 160)">{d}</g>'


def letter_r():
    d = "".join([
        rect(385, 136, 28, 6), rect(385, 198, 28, 6), rect(392, 140, 11, 60),
        stroke_path("M403,141 C440,134 450,172 414,178", 9),
        fillpoly([(412, 172), (426, 170), (452, 200), (450, 209), (443, 209), (438, 204)]),
    ])
    return f'<g data-feature="letter" transform="rotate(4 420 170)">{d}</g>'


def monogram(x, y, turned=False):
    """The US mark: two stems with serifs, a crossbar, an S and a U at the foot. 64 x 153."""
    parts = "".join([
        rect(7, 0, 22, 6), rect(38, 0, 18, 6), rect(21, 4, 8, 138), rect(42, 4, 8, 138),
        rect(24, 27, 20, 5), rect(2, 118, 20, 5),
        stroke_path("M30,34 C8,24 -2,52 18,66 C38,78 62,88 58,110 C54,132 30,130 12,114", 9),
        stroke_path("M22,138 C22,158 49,158 49,138", 7),
    ])
    rot = f' rotate(180 32 76.5)' if turned else ""
    return f'<g data-feature="monogram" transform="translate({x} {y}){rot}">{parts}</g>'


def build(seed=False):
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
             f'<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="{CARD_RADIUS}" fill="{CARD}" stroke="{EDGE}" stroke-width="1.5"/>',
             king()]
    if not seed:
        parts += [letter_j(), letter_o(), letter_k(), letter_e(), letter_r(), monogram(12, 31), monogram(524, 709, True)]
    parts.append("</svg>")
    return "\n".join(parts)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    out = Path(args[0])
    out.mkdir(parents=True, exist_ok=True)
    (out / "joker.svg").write_text(build("--seed" in sys.argv))
    print(out / "joker.svg")
