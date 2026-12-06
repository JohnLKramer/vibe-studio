"""Generator: the Joker playing card as a flat SVG, 600x900 units.

Run from the delivery folder:
  uv run --no-project --isolated python -I source/make_graphic.py [out_dir]
Writes <out_dir>/joker.svg and <out_dir>/features.json (default out_dir: build).

Every shape comes from the code and parameters here; nothing is traced or embedded.
All lettering is drawn as shapes (no <text>). Hatching uses a seeded random so a
re-run gives the same file. Feature counts in features.json come from the reference
(see SPEC.md), not from loops in this script.
"""
import json
import math
import random
import sys
from pathlib import Path

W, H = 600, 900
PAPER = "#d5d0b8"
INK = "#1b160f"
EDGE = "#bdb7a0"
RADIUS = 36
rng = random.Random(7)


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def path(d, fill="none", stroke=None, sw=0, extra=""):
    s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"' if stroke else ""
    return f'<path d="{d}" fill="{fill}"{s} {extra}/>'


def line(x1, y1, x2, y2, sw=2.5, col=INK):
    return path(f"M{f(x1)},{f(y1)}L{f(x2)},{f(y2)}", stroke=col, sw=sw)


def poly(pts, fill=INK, stroke=None, sw=0, extra=""):
    return path("M" + "L".join(f"{f(x)},{f(y)}" for x, y in pts) + "Z", fill, stroke, sw, extra)


def ell(cx, cy, rx, ry, fill="none", stroke=None, sw=0, rot=0, extra=""):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    t = f' transform="rotate({rot} {f(cx)} {f(cy)})"' if rot else ""
    return f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" fill="{fill}"{s}{t} {extra}/>'


def spade(cx, cy, s, extra=""):
    """A small spade, s tall."""
    d = (f"M{f(cx)},{f(cy - s / 2)} C{f(cx + s * .7)},{f(cy - s * .1)} {f(cx + s * .55)},{f(cy + s * .35)} {f(cx + s * .12)},{f(cy + s * .22)} "
         f"L{f(cx + s * .22)},{f(cy + s / 2)} L{f(cx - s * .22)},{f(cy + s / 2)} L{f(cx - s * .12)},{f(cy + s * .22)} "
         f"C{f(cx - s * .55)},{f(cy + s * .35)} {f(cx - s * .7)},{f(cy - s * .1)} {f(cx)},{f(cy - s / 2)}Z")
    return path(d, INK, extra=extra)


def hatch(x0, y0, x1, y1, n, lean=0.0, sw=2.2, jitter=0.25):
    """n near-parallel strokes from the bottom edge up to a ragged top, all leaning the same way."""
    out = []
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n + rng.uniform(-3, 3)
        top = y0 + (y1 - y0) * rng.uniform(0, jitter)
        out.append(line(x, y1 - rng.uniform(0, 6), x + lean * (y1 - top), top, sw))
    return "".join(out)


def stroke_run(x0, x1, y0, y1, n, length=26, slope=-0.12, sw=2.4):
    """Short near-horizontal strokes scattered in a band (ground engraving)."""
    out = []
    for _ in range(n):
        x = rng.uniform(x0, x1)
        y = rng.uniform(y0, y1)
        l = rng.uniform(length * .5, length)
        out.append(line(x, y, x + l, y + slope * l, sw))
    return "".join(out)


# ---------------------------------------------------------------- lettering
def index_mark(tx, ty, rot=False):
    """The 'SI$' index: an S wound round a tall I with slab serifs, 65 x 155."""
    body = (f'<rect x="27" y="0" width="14" height="155" fill="{INK}"/>'
            f'<rect x="12" y="-1" width="45" height="5" fill="{INK}"/><rect x="12" y="151" width="45" height="5" fill="{INK}"/>'
            + path("M60,30 C52,6 10,8 10,36 C10,64 60,72 60,102 C60,136 14,140 8,112", stroke=INK, sw=13)
            + path("M60,30 C56,16 44,12 40,12", stroke=INK, sw=3)
            + f'<rect x="4" y="106" width="16" height="4" fill="{INK}"/><rect x="50" y="26" width="14" height="4" fill="{INK}"/>')
    t = f"translate({tx} {ty})" + (" rotate(180 32.5 77.5)" if rot else "")
    return f'<g data-feature="index-mark" transform="{t}">{body}</g>'


def letter(ch, x, y):
    """One drawn capital, cap height 62, left edge at x, baseline y."""
    g = []
    if ch == "O":
        d = ("M33,-63 C52,-63 66,-50 66,-31 C66,-12 52,1 33,1 C14,1 0,-12 0,-31 C0,-50 14,-63 33,-63Z "
             "M33,-52 C24,-52 17,-42 17,-31 C17,-20 24,-9 33,-9 C42,-9 49,-20 49,-31 C49,-42 42,-52 33,-52Z")
        g.append(f'<path d="{d}" fill="{INK}" fill-rule="evenodd" transform="rotate(8 33 -31)"/>')
    elif ch == "K":
        g.append(f'<rect x="4" y="-62" width="13" height="62" fill="{INK}"/><rect x="0" y="-65" width="30" height="5" fill="{INK}"/><rect x="0" y="-4" width="30" height="5" fill="{INK}"/>')
        g.append(line(17, -26, 56, -61, 4, INK) + f'<rect x="44" y="-66" width="26" height="5" fill="{INK}"/>')
        g.append(path("M30,-30 L60,-2", stroke=INK, sw=13) + f'<rect x="46" y="-4" width="26" height="5" fill="{INK}"/>')
    elif ch == "E":
        g.append(f'<rect x="4" y="-62" width="13" height="62" fill="{INK}"/><rect x="0" y="-65" width="26" height="5" fill="{INK}"/><rect x="0" y="-4" width="26" height="5" fill="{INK}"/>')
        g.append(f'<rect x="17" y="-62" width="38" height="4" fill="{INK}"/><rect x="17" y="-4" width="40" height="4" fill="{INK}"/><rect x="17" y="-33" width="28" height="4" fill="{INK}"/>')
        g.append(f'<rect x="51" y="-62" width="5" height="18" fill="{INK}"/><rect x="53" y="-22" width="5" height="18" fill="{INK}"/><rect x="41" y="-38" width="4" height="10" fill="{INK}"/>')
    elif ch == "R":
        g.append(f'<rect x="4" y="-62" width="13" height="62" fill="{INK}"/><rect x="0" y="-65" width="30" height="5" fill="{INK}"/><rect x="0" y="-4" width="30" height="5" fill="{INK}"/>')
        g.append(path("M17,-60 H38 C66,-60 66,-27 38,-27 H17", stroke=INK, sw=4))
        g.append(path("M50,-55 C62,-48 62,-38 50,-32", stroke=INK, sw=11))
        g.append(path("M34,-27 L60,-2", stroke=INK, sw=12) + f'<rect x="46" y="-4" width="26" height="5" fill="{INK}"/>')
    return f'<g data-feature="title-letter" transform="translate({f(x)} {f(y)})">{"".join(g)}</g>'


def letter_j():
    """The tall J with a curled tail, in global coordinates."""
    return ('<g data-feature="title-letter">'
            f'<rect x="141" y="106" width="16" height="104" fill="{INK}"/><rect x="118" y="103" width="52" height="6" fill="{INK}"/>'
            + path("M149,196 C152,236 104,248 92,226 C84,208 106,200 112,212", stroke=INK, sw=9)
            + ell(100, 227, 6, 6, INK) + '</g>')


def title():
    return ('<g transform="translate(0 -7) rotate(4 175 190)">' + letter_j() + letter("O", 175, 188) + letter("K", 247, 189)
            + letter("E", 326, 190) + letter("R", 391, 190) + "</g>")


# ---------------------------------------------------------------- the king
def crown():
    tips = [(220, 243), (267, 235), (310, 235), (353, 236)]
    out = [poly([(224, 250), (350, 244), (338, 266), (240, 268)], INK)]
    out += [poly([(x - 9, y + 16), (x, y), (x + 9, y + 14)], INK, extra='data-feature="crown-point"') for x, y in tips]
    out += [poly([(236, 268), (338, 266), (334, 276), (244, 278)], PAPER, INK, 3)]
    out += [path("M255,252 q8,-9 16,0 M298,252 q8,-9 16,0", stroke=PAPER, sw=3)]
    out += [line(x, 270, x + 2, 276, 1.6) for x in range(252, 332, 9)]
    return "".join(out)


def head():
    o = []
    o.append(poly([(243, 272), (279, 268), (281, 322), (250, 328)], PAPER, INK, 3))
    o.append("".join(line(x, 272, x - 1, 322, 2.4) for x in (251, 258, 265, 272)))
    o.append(path("M252,322 C232,324 232,306 246,304 C256,303 258,316 249,317", stroke=INK, sw=5))
    o.append(poly([(279, 270), (336, 270), (339, 310), (322, 326), (292, 322), (279, 304)], PAPER, INK, 3))
    o.append(path("M287,290 q10,-8 20,0 q-10,6 -20,0Z M316,290 q10,-8 18,0 q-9,6 -18,0Z", INK))
    o.append(path("M286,282 q10,-6 22,-2 M316,281 q10,-4 20,1", stroke=INK, sw=2.5))
    o.append(path("M312,292 q-3,10 -6,16 q5,3 12,1", stroke=INK, sw=2.5))
    o.append(path("M290,314 q8,-6 16,-1 q8,-6 18,3", stroke=INK, sw=4))
    o.append(poly([(283, 322), (337, 318), (348, 332), (336, 348), (314, 356), (294, 346), (284, 334)], INK))
    o.append(path("M325,336 C338,336 340,348 330,350 C324,351 322,342 328,341", stroke=PAPER, sw=3))
    o.append(path("M342,326 C358,324 362,342 350,344 C342,345 340,334 348,333", stroke=INK, sw=5))
    o.append(path("M296,336 C304,330 312,336 306,342", stroke=PAPER, sw=3))
    return "".join(o)


def sleeves_and_torso():
    o = []
    o.append(poly([(176, 380), (240, 340), (350, 340), (440, 360), (452, 420), (420, 466), (340, 480), (250, 480), (190, 456)], INK))
    # striped waist and tunic body
    o.append(poly([(238, 398), (342, 398), (350, 476), (244, 476)], PAPER, INK, 4))
    o.append("".join(poly([(x, 402), (x + 6, 402), (x + 7, 474), (x + 1, 474)], INK) for x in range(250, 340, 13)))
    o.append(f'<rect x="258" y="404" width="32" height="24" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>')
    o.append(path("M280,410 C268,407 266,416 274,418 C282,420 280,426 268,424", stroke=INK, sw=2.5))
    o.append(line(274, 405, 274, 427, 2.5))
    # collar V
    o.append(poly([(230, 340), (354, 340), (292, 404)], INK))
    o.append(path("M246,350 L292,394 L338,350", stroke=PAPER, sw=6))
    o.append("".join(poly([(x, 342), (x + 8, 342), (x + 4, 352)], INK) for x in range(228, 262, 10)))
    o.append("".join(poly([(x, 342), (x + 8, 342), (x + 4, 352)], PAPER) for x in range(230, 262, 10)))
    # left sleeve
    o.append(path("M172,372 C176,344 208,336 236,346 L254,424 C244,456 206,464 182,450 C164,430 168,396 172,372Z", PAPER, INK, 6))
    o.append("".join(line(x, 360 + abs(x - 205) * .3, x - 3, 440 - abs(x - 205) * .2, 3.2) for x in (180, 188, 196, 234, 242, 248)))
    for cx, cy in ((200, 352), (213, 365), (225, 377)):
        o.append(spade(cx, cy, 19, 'data-feature="sleeve-spade"'))
    # right sleeve with ruffle
    o.append(poly([(404, 340), (448, 346), (440, 372), (452, 390), (442, 412), (448, 430), (420, 454)], PAPER, INK, 5))
    o.append("".join(line(412, y, 444, y - 2, 4.5) for y in range(356, 440, 11)))
    o.append(path("M338,346 C380,326 412,332 428,356 C444,392 440,432 410,456 C382,472 346,452 340,422 C334,392 334,366 338,346Z", PAPER, INK, 6))
    o.append(path("M346,372 C336,404 348,440 378,452 C352,430 348,400 358,372Z", INK))
    o.append("".join(line(350 + i * 4, 456 - i * 3, 372 + i * 4, 470 - i * 5, 2) for i in range(5)))
    for cx, cy in ((350, 382), (367, 368), (383, 358)):
        o.append(spade(cx, cy, 19, 'data-feature="sleeve-spade"'))
    return "".join(o)


def legs():
    o = []
    clip = '<clipPath id="legclip"><path d="M272,462 L394,472 C400,512 376,546 358,564 L338,640 L302,640 L296,566 C282,540 276,500 272,462Z"/></clipPath>'
    o.append(clip)
    o.append(path("M272,462 L394,472 C400,512 376,546 358,564 L338,640 L302,640 L296,566 C282,540 276,500 272,462Z", PAPER, INK, 5))
    stripes = "".join(path(f"M{x},458 C{x + 8},500 {x - 6},540 {x + 6},590 C{x + 10},610 {x + 2},630 {x + 4},650", stroke=INK, sw=5) for x in range(274, 404, 11))
    o.append(f'<g clip-path="url(#legclip)">{stripes}</g>')
    o.append(poly([(298, 556), (362, 556), (360, 576), (300, 578)], INK))
    o.append(ell(330, 566, 6, 4, PAPER))
    o.append(poly([(262, 668), (300, 644), (336, 652), (342, 672), (294, 686)], PAPER, INK, 5))
    o.append(f'<rect x="270" y="668" width="26" height="9" fill="{PAPER}" stroke="{INK}" stroke-width="3" transform="rotate(-18 283 672)"/>')
    return "".join(o)


# ---------------------------------------------------------------- bicycle
def wheel(cx, cy, rx, ry, rot, spokes, hub_r):
    o = [ell(cx, cy, rx, ry, "none", INK, 9, rot), ell(cx, cy, rx - 11, ry - 11, "none", INK, 2, rot)]
    for i in range(spokes):
        a = 2 * math.pi * i / spokes
        o.append(line(cx + hub_r * math.cos(a), cy + hub_r * 1.4 * math.sin(a), cx + (rx - 11) * math.cos(a), cy + (ry - 11) * math.sin(a), 1.4))
    o.append(ell(cx, cy, hub_r + 3, hub_r + 1, PAPER, INK, 4))
    return f'<g data-feature="wheel" transform="rotate({rot} {cx} {cy})">' + "".join(o[:-1]).replace(f'transform="rotate({rot} {f(cx)} {f(cy)})"', "") + o[-1].replace(f'transform="rotate({rot} {f(cx)} {f(cy)})"', "") + "</g>"


def bicycle_back():
    o = [ell(385, 705, 44, 8, INK, rot=-8), wheel(373, 600, 42, 98, 4, 12, 10),
         line(373, 602, 304, 650, 4), line(373, 602, 318, 636, 3), line(300, 560, 372, 600, 3)]
    return "".join(o)


def bicycle_front():
    o = [ell(272, 733, 54, 10, INK, rot=-12), wheel(213, 615, 63, 120, -3, 18, 12),
         path("M246,436 C242,500 228,560 218,612", stroke=INK, sw=8), path("M258,440 C254,504 238,562 228,610", stroke=INK, sw=3),
         path("M184,438 C206,424 288,424 332,456", stroke=INK, sw=8), ell(190, 442, 9, 11, INK)]
    return "".join(o)


def forearm():
    o = [poly([(404, 440), (440, 452), (400, 478), (336, 486), (322, 468), (340, 458)], PAPER, INK, 5)]
    o += [line(352 + i * 14, 460 - i * 2, 346 + i * 17, 484, 3.6) for i in range(5)]
    o += [poly([(318, 462), (338, 456), (344, 490), (322, 492)], INK), ell(331, 474, 4, 6, PAPER)]
    return "".join(o)


# ---------------------------------------------------------------- ground
def digit(ch, x, y):
    if ch == "8":
        d = ell(x, y - 5.5, 4.2, 4.6, "none", INK, 2.2) + ell(x, y + 3.5, 5, 5.2, "none", INK, 2.2)
    else:
        d = ell(x, y - 1, 5, 9, "none", INK, 2.4)
    return f'<g data-feature="milestone-digit">{d}</g>'


def milestone():
    o = [poly([(420, 614), (470, 596), (508, 592), (482, 612)], PAPER, INK, 4)]
    o.append(poly([(482, 612), (508, 592), (530, 666), (516, 704), (480, 690)], PAPER, INK, 4))
    o.append("".join(line(486 + i * 7, 616 + i * 2, 500 + i * 6, 690 - i * 4, 1.8) for i in range(5)))
    o.append(poly([(420, 614), (482, 612), (480, 690), (420, 692)], PAPER, INK, 4))
    o.append(digit("8", 434, 632) + digit("0", 451, 632) + digit("8", 467, 632))
    o.append("".join(line(430 + i * 11, 603 - i * 3, 436 + i * 11, 608 - i * 3, 1.6) for i in range(5)))
    return "".join(o)


def ground():
    o = [hatch(72, 568, 168, 652, 18, lean=0.12, jitter=0.5)]
    o.append(stroke_run(62, 215, 656, 725, 34, 34, -0.1))
    o.append(stroke_run(160, 420, 735, 778, 40, 38, -0.08))
    o.append(stroke_run(280, 420, 700, 730, 18, 30, -0.1))
    o.append(hatch(418, 648, 512, 712, 16, lean=-0.1, jitter=0.45))
    o.append(stroke_run(430, 505, 715, 740, 8, 26, -0.1))
    return "".join(o)


def build():
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
             f'<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="{RADIUS}" fill="{PAPER}" stroke="{EDGE}" stroke-width="2"/>',
             index_mark(10, 31), index_mark(528, 703, rot=True), title(),
             ground(), milestone(), bicycle_back(), legs(), bicycle_front(), sleeves_and_torso(), forearm(), head(), crown(),
             "</svg>"]
    return "\n".join(parts)


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "build")
    out.mkdir(parents=True, exist_ok=True)
    (out / "joker.svg").write_text(build())
    (out / "features.json").write_text(json.dumps({"index-mark": 2, "title-letter": 5, "crown-point": 4,
                                                   "sleeve-spade": 6, "wheel": 2, "milestone-digit": 3}))
    print(out / "joker.svg")
