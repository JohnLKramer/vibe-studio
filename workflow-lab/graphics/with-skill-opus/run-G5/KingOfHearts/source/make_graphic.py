"""King of Hearts card, drawn from parameters as a flat SVG.

Run from the delivery folder:
    uv run --no-project --isolated python -I source/make_graphic.py <out_dir> [--seed]

Writes <out_dir>/king-of-hearts.svg and <out_dir>/features.json.

Coordinates are pixels of reference/cropped.png (the front card straightened to
654 x 1000). The court design is point-symmetric, so the generator draws the top
half once (figure clipped to the top half of the frame, the big heart and the
corner index) and repeats it turned half a turn about the frame centre.
All lettering is drawn as polygons; the file holds no text and names no font.
--seed draws only the head and crown (the hard region), for the Phase 3 seed.
"""
import json
import math
import sys
from pathlib import Path

W, H = 654, 1000
RADIUS = 24                      # card corner radius
FRAME = (102, 82, 555, 915)      # x0, y0, x1, y1 of the blue frame line
CX, CY = (FRAME[0] + FRAME[2]) / 2, (FRAME[1] + FRAME[3]) / 2
# The printed indexes and big hearts sit a few px off the frame centre; these centres
# come from the red bounding boxes of the top and bottom copies in cropped.png.
INDEX_C = (333.0, 497.0)
HEART_C = (332.0, 494.0)

# Flat colours, sampled from the cleanly lit right side of reference/cropped.png
PAPER = "#e1dabb"     # median of light pixels in 20,250-95,800 (V4 tried the all-margin median #cdc7b0; see VERIFICATION.md)
RED = "#d33e3c"       # median of the top big heart and index (hearts, K)
ROBE_RED = "#c12030"  # median of red pixels in 330,500-560,900 (robe)
YELLOW = "#cbb01b"    # median of yellow pixels in the top crown
BLUE = "#1a3257"      # median of the blue panel 480,315-555,360
LINE = "#2b3a66"      # frame and figure line work (navy)
BLACK = "#222216"     # median of dark pixels in 430,300-555,500

LW = 2.6              # figure line width


def P(points, close=True):
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return d + ("Z" if close else "")


def poly(points, fill, stroke=None, sw=LW, extra=""):
    s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else ""
    return f'<path d="{P(points)}" fill="{fill}"{s}{extra}/>'


def path(d, fill="none", stroke=LINE, sw=LW, extra=""):
    s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"' if stroke else ""
    return f'<path d="{d}" fill="{fill}"{s}{extra}/>'


def heart(cx, ty, w, h, notch=0.18):
    """Heart with lobes on top: centre x, top y, width, height, notch depth as a fraction of h."""
    l, r, b = cx - w / 2, cx + w / 2, ty + h
    return (f"M{cx:.1f},{b:.1f} "
            f"C{cx - 0.20 * w:.1f},{ty + 0.78 * h:.1f} {l:.1f},{ty + 0.40 * h:.1f} {l:.1f},{ty + 0.27 * h:.1f} "
            f"C{l:.1f},{ty + 0.08 * h:.1f} {cx - 0.37 * w:.1f},{ty:.1f} {cx - 0.25 * w:.1f},{ty:.1f} "
            f"C{cx - 0.10 * w:.1f},{ty:.1f} {cx - 0.02 * w:.1f},{ty + 0.08 * h:.1f} {cx:.1f},{ty + notch * h:.1f} "
            f"C{cx + 0.02 * w:.1f},{ty + 0.08 * h:.1f} {cx + 0.10 * w:.1f},{ty:.1f} {cx + 0.25 * w:.1f},{ty:.1f} "
            f"C{cx + 0.37 * w:.1f},{ty:.1f} {r:.1f},{ty + 0.08 * h:.1f} {r:.1f},{ty + 0.27 * h:.1f} "
            f"C{r:.1f},{ty + 0.40 * h:.1f} {cx + 0.20 * w:.1f},{ty + 0.78 * h:.1f} {cx:.1f},{b:.1f}Z")


def letter_k(x, y, s=1.0):
    """Serif K as polygons, top-left at x, y; s scales from the 63 x 94 px index letter."""
    def t(pts):
        return [(x + px * s, y + py * s) for px, py in pts]
    parts = [
        t([(9, 0), (19, 0), (19, 94), (9, 94)]),               # stem
        t([(0, 0), (27, 0), (27, 8), (0, 8)]),                 # top-left serif
        t([(0, 86), (27, 86), (27, 94), (0, 94)]),             # bottom-left serif
        t([(38, 0), (63, 0), (63, 8), (38, 8)]),               # top-right serif
        t([(38, 86), (63, 86), (63, 94), (38, 94)]),           # bottom-right serif
        t([(46, 7), (54, 7), (19, 56), (19, 45)]),             # thin arm
        t([(24, 40), (33, 32), (57, 87), (44, 87)]),           # thick leg
    ]
    return '<g data-feature="index_k">' + "".join(poly(p, RED) for p in parts) + "</g>"


def spiral(cx, cy, r, turns=2.2, start=0.0, sw=LW, cw=True):
    pts = []
    n = int(40 * turns)
    for i in range(n + 1):
        t = i / n
        a = start + (1 if cw else -1) * t * turns * 2 * math.pi
        rr = r * (1 - t * 0.85)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return path(P(pts, close=False), sw=sw)


def drop(x, y, r=4.6, tail=15, lean=1.5, feature="ermine_drop"):
    """Ermine tail: a round head at x, y with a tapering tail below."""
    d = (f"M{x - r:.1f},{y:.1f} A{r:.1f},{r:.1f} 0 1 1 {x + r:.1f},{y:.1f} "
         f"Q{x + r * 0.3 + lean:.1f},{y + tail * 0.6:.1f} {x + lean:.1f},{y + tail:.1f} "
         f"Q{x - r * 0.4 + lean:.1f},{y + tail * 0.6:.1f} {x - r:.1f},{y:.1f}Z")
    return f'<path data-feature="{feature}" d="{d}" fill="{LINE}"/>'


def zigzag(x0, x1, y, amp, n, color, sw):
    pts = [(x0 + (x1 - x0) * i / n, y + (amp if i % 2 else -amp)) for i in range(n + 1)]
    return path(P(pts, close=False), stroke=color, sw=sw)


def vzigzag(y0, y1, x, amp, n, color, sw):
    pts = [(x + (amp if i % 2 else -amp), y0 + (y1 - y0) * i / n) for i in range(n + 1)]
    return path(P(pts, close=False), stroke=color, sw=sw)


# ---------------------------------------------------------------- crown and head
def crown():
    out = [poly([(197, 82), (466, 82), (431, 137), (237, 137)], YELLOW, LINE, 1.6)]
    # three leaf sprays: an upright leaf and a side leaf to each side
    for i, (lx, ly) in enumerate([(245, 101), (336, 101), (418, 101)]):
        g = [f'<g data-feature="crown_spray">']
        g.append(path(f"M{lx},{ly + 12} C{lx - 5},{ly} {lx - 2},{ly - 10} {lx},{ly - 15} C{lx + 2},{ly - 10} {lx + 5},{ly} {lx},{ly + 12}Z", fill=BLACK, stroke=None))
        for sgn in (-1, 1):
            ex = lx + sgn * 26
            g.append(path(f"M{lx + sgn * 4},{ly + 12} C{lx + sgn * 10},{ly - 2} {ex - sgn * 6},{ly - 10} {ex},{ly - 12} C{ex - sgn * 4},{ly - 2} {lx + sgn * 14},{ly + 10} {lx + sgn * 4},{ly + 12}Z", fill=BLACK, stroke=None))
        g.append("</g>")
        out.append("".join(g))
    for dx, dy in [(292, 98), (379, 101)]:
        out.append(f'<circle data-feature="crown_dot" cx="{dx}" cy="{dy}" r="4.2" fill="{BLACK}"/>')
    # ornament band: a wave with small diamonds where it rises
    wave = "M224,118 " + " ".join(f"Q{x + 22},{128 if k % 2 == 0 else 112} {x + 44},120" for k, x in enumerate(range(224, 444, 44)))
    out.append(path(wave, stroke=BLACK, sw=3.2))
    for x in (268, 337, 404):
        out.append(poly([(x, 112), (x + 6, 119), (x, 126), (x - 6, 119)], BLACK))
    out.append(path("M232,128 Q335,124 437,128", stroke=BLACK, sw=2))
    out.append(poly([(236, 135), (432, 135), (432, 141), (236, 141)], RED))
    out.append(poly([(236, 141), (432, 141), (431, 152), (238, 152)], BLACK))
    return out


def head():
    out = []
    # hair block behind the face's right side
    hair_outline = [(330, 152), (431, 152), (443, 200), (447, 255), (447, 300), (395, 302), (372, 290), (352, 262), (338, 232)]
    out.append(poly(hair_outline, PAPER))
    out.append('<clipPath id="hairclip"><path d="' + P(hair_outline) + '"/></clipPath>')
    strokes = []
    for i in range(16):
        x0 = 334 + 7.2 * i
        bend = 6 + i * 0.6
        strokes.append(path(f"M{x0 + 4:.1f},150 C{x0 - 4:.1f},{205:.1f} {x0 - 6:.1f},{262:.1f} {x0 + bend:.1f},{305:.1f}", sw=3.0))
    out.append('<g clip-path="url(#hairclip)">' + "".join(strokes) + "</g>")
    out.append(path(P(hair_outline[1:], close=False), sw=2.0))
    # beard area under the face
    beard = [(238, 252), (350, 246), (372, 290), (395, 302), (225, 304), (222, 270)]
    out.append(poly(beard, PAPER))
    for x in range(248, 340, 9):
        out.append(path(f"M{x},270 L{x + 2},298", sw=1.6, extra=' stroke-dasharray="2.5 3"'))
    out.append(poly([(268, 304), (287, 280), (306, 304)], BLACK))
    out.append(f'<g data-feature="beard_spiral">{spiral(233, 286, 15, start=-1.2)}</g>')
    out.append(f'<g data-feature="beard_spiral">{spiral(334, 287, 13, start=3.6, cw=False)}</g>')
    out.append(f'<g data-feature="beard_spiral">{spiral(364, 274, 20, start=3.3, cw=False)}</g>')
    # ear lock: two vertical lines with a small curl
    out.append(path("M238,152 L238,262 C238,270 230,272 224,276", sw=2.0))
    out.append(path("M245,152 L245,250", sw=2.0))
    out.append(spiral(233, 204, 7, turns=1.6, start=0.3, sw=1.8))
    # brows
    out.append(path("M250,172 C262,168 274,163 283,162", sw=3.0))
    out.append(path("M297,160 C314,157 333,162 346,172", sw=3.4))
    # eyes: lids, lower lids, irises
    out.append(path("M248,183 C258,178 274,179 284,182", sw=2.8))
    out.append(path("M252,186 C260,196 274,196 282,186", sw=1.8))
    out.append(f'<circle cx="267" cy="188" r="5" fill="{LINE}"/>')
    out.append(path("M302,181 C316,177 334,182 347,190", sw=3.0))
    out.append(path("M306,186 C314,197 332,198 342,190", sw=1.8))
    out.append(f'<circle cx="323" cy="189" r="5.2" fill="{LINE}"/>')
    out.append(path("M262,198 L250,204", sw=1.5))
    # nose, nostril, mustache, mouth
    out.append(path("M281,176 C278,195 274,212 271,226 C276,234 284,238 291,240", sw=2.6))
    out.append(path("M296,222 C302,218 313,222 309,230 C306,236 296,234 300,228", sw=2.2))
    out.append(path("M268,262 C276,252 290,248 297,252 C303,248 314,248 320,256 C312,258 302,258 296,257 C288,259 278,262 268,262Z", fill=LINE, sw=1.5))
    out.append(path("M280,268 C288,273 296,273 302,268", sw=2.0))
    return out


# ---------------------------------------------------------------- sword arm (upper right)
def sword_arm():
    out = []
    # blade behind the hair, rising behind the crown
    out.append(poly([(436, 140), (446, 130), (503, 183), (492, 194)], PAPER, LINE, 1.8))
    out.append(path("M441,142 L497,190", sw=1.2))
    # sleeve below the fist: black with yellow cuff bands and chevrons
    sleeve = [(484, 214), (530, 214), (540, 250), (555, 296), (462, 296), (473, 250)]
    out.append(poly(sleeve, BLACK))
    out.append('<clipPath id="sleeveclip"><path d="' + P(sleeve) + '"/></clipPath>')
    sl = [poly([(470, 217), (545, 217), (545, 222), (470, 222)], YELLOW),
          poly([(470, 227), (545, 227), (545, 232), (470, 232)], YELLOW)]
    for y in (247, 264):
        sl.append(zigzag(462, 556, y, 7, 6, YELLOW, 5))
    sl.append(zigzag(468, 552, 289, 5, 6, PAPER, 2.5))
    out.append('<g clip-path="url(#sleeveclip)">' + "".join(sl) + "</g>")
    # cross guard with ball ends, and the grip to the pommel
    out.append(path("M505,118 C500,145 488,175 471,203", stroke=YELLOW, sw=7))
    out.append(f'<circle cx="506" cy="115" r="7.5" fill="{YELLOW}" stroke="{LINE}" stroke-width="1.2"/>')
    out.append(f'<circle cx="470" cy="205" r="7" fill="{YELLOW}" stroke="{LINE}" stroke-width="1.2"/>')
    out.append(path("M490,165 L544,173", stroke=YELLOW, sw=6))
    out.append(f'<circle cx="547" cy="173" r="7.5" fill="{YELLOW}" stroke="{LINE}" stroke-width="1.2"/>')
    # fist
    fist = [(486, 146), (500, 140), (520, 141), (534, 147), (540, 160), (540, 178), (534, 192), (524, 204), (494, 206), (486, 190), (482, 170)]
    out.append(f'<g data-feature="hand">{poly(fist, PAPER, LINE, 2.0)}'
               + path("M500,141 C502,150 500,158 497,164", sw=1.6)
               + path("M516,141 C518,150 516,158 513,164", sw=1.6)
               + path("M530,146 C532,154 530,160 527,166", sw=1.6)
               + path("M492,186 L524,186", sw=1.4) + "</g>")
    out.append(poly([(478, 205), (540, 205), (536, 216), (482, 216)], PAPER, LINE, 1.6))
    return out


# ---------------------------------------------------------------- robe (top half body)
def robe():
    out = []
    body = [(102, 348), (150, 320), (240, 289), (300, 298), (460, 296), (555, 296), (555, 500), (102, 500)]
    out.append(poly(body, BLACK))
    # --- left side (read from the evenly lit bottom-right copy, turned: reference/g_rot_left.png)
    out.append(poly([(102, 340), (140, 320), (150, 334), (102, 360)], YELLOW))
    out.append(path("M104,352 L146,330", stroke=BLACK, sw=5, extra=' stroke-dasharray="3 3.5"'))
    out.append(poly([(102, 362), (150, 338), (154, 345), (102, 370)], PAPER))
    out.append(poly([(102, 372), (156, 346), (164, 356), (102, 386)], YELLOW))
    out.append(poly([(128, 372), (160, 356), (200, 392), (200, 410), (150, 400)], ROBE_RED))
    # nested yellow chevrons pointing left, below the shoulder
    for k in range(3):
        o = k * 13
        out.append(path(f"M{205 - o * 0.4:.1f},{398 + o * 0.5:.1f} L{112 + o:.1f},{428:.1f} L{205 - o * 0.4:.1f},{466 - o * 0.5:.1f}", stroke=YELLOW, sw=7))
    out.append(poly([(102, 432), (112, 428), (124, 470), (102, 470)], ROBE_RED))
    out.append(poly([(102, 458), (118, 458), (118, 500), (102, 500)], PAPER))
    out.append(vzigzag(460, 500, 110, 5, 3, LINE, 1.6))
    out.append(poly([(150, 500), (172, 462), (236, 456), (262, 500)], ROBE_RED))
    out.append(f'<circle cx="190" cy="488" r="3.2" fill="{PAPER}"/>')
    out.append(path("M128,500 C150,470 176,456 210,448", stroke=YELLOW, sw=6))
    out.append(path("M214,500 C208,482 210,466 222,452", stroke=YELLOW, sw=5))
    # --- centre: red shield with a white chevron, wide yellow band, red under the arm, belt
    out.append(poly([(238, 322), (270, 300), (302, 312), (296, 392), (244, 392)], ROBE_RED))
    out.append(path("M244,346 L274,330 L302,342", stroke=PAPER, sw=5))
    band = "M298,316 C330,300 352,300 368,300 L368,500 L282,500 C272,460 270,420 276,390 C282,360 290,334 298,316Z"
    out.append(path(band, fill=YELLOW, stroke=None))
    for y in range(318, 470, 22):
        out.append(poly([(296, y), (330, y + 11), (294, y + 22)], BLACK))
    out.append(poly([(332, 396), (368, 396), (368, 462), (332, 462)], ROBE_RED))
    out.append(path("M336,458 L364,402", stroke=PAPER, sw=4))
    out.append(poly([(300, 466), (370, 466), (370, 474), (300, 474)], YELLOW))
    out.append(poly([(300, 477), (370, 477), (370, 495), (300, 495)], ROBE_RED))
    for x in (310, 327, 344, 361):
        out.append(f'<circle cx="{x}" cy="486" r="3" fill="{PAPER}"/>')
    # --- right side
    out.append(poly([(458, 300), (555, 300), (555, 313), (458, 313)], ROBE_RED))
    out.append(poly([(456, 313), (555, 313), (555, 390)], BLUE))
    out.append(path("M440,302 L555,393", stroke=YELLOW, sw=6))
    out.append(path("M430,316 L540,404", stroke=YELLOW, sw=4))
    out.append(path("M424,312 C410,360 408,430 428,500", stroke=ROBE_RED, sw=11))
    out.append(path("M436,306 C420,360 420,440 442,500", stroke=YELLOW, sw=5))
    out.append(path("M450,330 C436,380 436,450 458,500", stroke=YELLOW, sw=5))
    for k, y in enumerate((340, 392, 444)):
        out.append(poly([(452, y), (476, y + 24), (452, y + 48)], ROBE_RED))
    for x, y in [(451, 345), (472, 395), (476, 452)]:
        out.append(f'<circle cx="{x}" cy="{y}" r="3.4" fill="{PAPER}"/>')
    out.append(path("M488,362 L526,388 L526,500 L478,500 C468,450 472,400 488,362Z", fill=ROBE_RED, stroke=None))
    out.append(path("M527,380 L527,500", stroke=YELLOW, sw=5))
    out.append(poly([(530, 366), (555, 366), (555, 382), (530, 382)], YELLOW))
    out.append(poly([(530, 371), (555, 371), (555, 376), (530, 376)], PAPER))
    out.append(poly([(531, 384), (553, 384), (553, 500), (531, 500)], PAPER))
    out.append(vzigzag(388, 500, 542, 7, 8, LINE, 1.8))
    out.append(path("M552,384 L552,500", stroke=YELLOW, sw=3))
    return out


def ermine():
    out = []
    # right arm (from the shoulder at the hair down past the frame centre)
    arm = [(368, 298), (432, 298), (418, 360), (408, 430), (405, 500), (373, 500), (370, 400)]
    out.append(poly(arm, PAPER, LINE, 2.0))
    for x, y in [(400, 317), (377, 342), (410, 343), (388, 373), (375, 405), (397, 410), (388, 448), (382, 485), (397, 480)]:
        out.append(drop(x, y))
    # left shoulder band, running down to the hand
    band = [(138, 323), (208, 292), (256, 394), (205, 406)]
    out.append(poly(band, PAPER, LINE, 2.0))
    for x, y in [(198, 304), (172, 322), (204, 336), (226, 342), (210, 362), (236, 366)]:
        out.append(drop(x, y, feature="ermine_drop_shoulder"))
    # arm of the lower figure, below the hand
    low = [(232, 448), (290, 448), (288, 500), (246, 500)]
    out.append(poly(low, PAPER, LINE, 2.0))
    for x, y in [(256, 462), (274, 472), (262, 486)]:
        out.append(drop(x, y, feature="ermine_drop_shoulder"))
    # hand holding the band, fingers to the right
    hand = [(198, 398), (232, 392), (268, 394), (288, 398), (298, 406), (298, 420), (292, 444), (276, 452), (226, 454), (200, 444), (194, 420)]
    out.append(f'<g data-feature="hand">{poly(hand, PAPER, LINE, 2.0)}'
               + path("M252,410 L296,410", sw=1.5) + path("M252,423 L298,423", sw=1.5)
               + path("M252,436 L294,436", sw=1.5) + path("M232,396 C244,404 262,404 280,400", sw=1.5)
               + "</g>")
    return out


# ---------------------------------------------------------------- assembly
def half(seed=False):
    """Everything on the top half of the card, in card coordinates."""
    fx0, fy0, fx1, _ = FRAME
    figure = []
    if not seed:
        figure += robe() + ermine() + sword_arm()
    figure += head() + crown()
    clip = f'<clipPath id="CLIPID"><rect x="{fx0}" y="{fy0}" width="{fx1 - fx0}" height="{CY - fy0 + 0.6}"/></clipPath>'
    g = [clip, '<g clip-path="url(#CLIPID)">'] + figure + ["</g>"]
    return "\n".join(g)


def build(seed=False):
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
             f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="{RADIUS}" fill="{PAPER}"/>']
    top = half(seed)
    parts.append(top.replace("CLIPID", "tophalf"))
    if not seed:
        # the bottom half is the top half turned about the frame centre; ids get their own names
        bottom = top.replace("CLIPID", "bottomhalf").replace("hairclip", "hairclip2").replace("sleeveclip", "sleeveclip2")
        parts.append(f'<g transform="rotate(180 {CX} {CY})">{bottom}</g>')
        big = f'<path data-feature="big_heart" d="{heart(168, 121, 121, 137, 0.18)}" fill="{RED}"/>'
        idx = letter_k(21, 46) + f'<path data-feature="index_heart" d="{heart(52, 158, 64, 70, 0.21)}" fill="{RED}"/>'
        parts += [big, idx, f'<g transform="rotate(180 {HEART_C[0]} {HEART_C[1]})">{big}</g>',
                  f'<g transform="rotate(180 {INDEX_C[0]} {INDEX_C[1]})">{idx}</g>']
    fx0, fy0, fx1, fy1 = FRAME
    parts.append(f'<rect x="{fx0}" y="{fy0}" width="{fx1 - fx0}" height="{fy1 - fy0}" fill="none" stroke="{LINE}" stroke-width="2.2"/>')
    parts.append("</svg>")
    return "\n".join(parts)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    seed = "--seed" in sys.argv
    out.mkdir(parents=True, exist_ok=True)
    (out / "king-of-hearts.svg").write_text(build(seed))
    print(out / "king-of-hearts.svg")
