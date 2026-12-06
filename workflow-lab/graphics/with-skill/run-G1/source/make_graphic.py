"""Generator for the company globe logo. Standard library only.

Run (from the delivery folder):
  uv run --no-project --isolated python -I source/make_graphic.py <out_dir>
Writes <out_dir>/company-globe.svg and <out_dir>/features.json.

All coordinates are reference pixels (the 360x360 reference); the viewBox is the
crop 60,35,240,270. Land outlines are written in a 4x crop of the globe and mapped
back by land(). No text elements: the letters are stroked paths.
"""
import json
import math
import sys
from pathlib import Path

VIEWBOX = (60, 35, 240, 270)
DISC = (172.0, 142.9, 67.2)
C_DISC, C_ARC1, C_ARC2, C_ARC3, C_TEXT = "#60AEFF", "#5CCDE6", "#3ECDEE", "#2A94BD", "#2B64C4"
LETTER_STROKE = 2.6


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def spline(points, closed=False, n=14):
    """Catmull-Rom through points, sampled; returns a list of (x, y)."""
    pts = list(points)
    out = []
    count = len(pts) if closed else len(pts) - 1
    for i in range(count):
        if closed:
            p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % len(pts)], pts[(i + 2) % len(pts)]
        else:
            p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed:
        out.append(pts[-1])
    return out


def poly(pts):
    return "M" + " L".join(f"{f(x)},{f(y)}" for x, y in pts) + "Z"


def land(points_4x):
    """A smooth closed land outline from points written in the 4x globe crop."""
    pts = [(90 + x / 4, 30 + y / 4) for x, y in points_4x]
    return poly(spline(pts, closed=True))


ARC_CENTER = (171.8, 144.0)


def arc(table):
    """A tapered crescent from (angle in degrees, mid radius, width) rows measured on the reference."""
    outer, inner = [], []
    for ang, rad, w in table:
        t = math.radians(ang)
        ux, uy = math.cos(t), math.sin(t)
        outer.append((ARC_CENTER[0] + (rad + w / 2) * ux, ARC_CENTER[1] + (rad + w / 2) * uy))
        inner.append((ARC_CENTER[0] + (rad - w / 2) * ux, ARC_CENTER[1] + (rad - w / 2) * uy))
    return poly(spline(outer, n=6) + spline(inner, n=6)[::-1])


def letters():
    """COMPANY as stroked centrelines. X extents come from column runs measured on the reference (ink 79..284, rows 260..295)."""
    top, bot, mid = 261.1, 293.9, 277.5
    ry = 16.4
    out = []
    # C: open on the right
    cx, rx = 93.5, 13.4
    a0, a1 = math.radians(42), math.radians(318)
    c_pts = [(cx + rx * math.cos(a0 + (a1 - a0) * k / 24), mid - ry * math.sin(a0 + (a1 - a0) * k / 24)) for k in range(25)]
    out.append("M" + " L".join(f"{f(x)},{f(y)}" for x, y in c_pts))
    # O
    ox, orx = 121.5, 13.4
    out.append(f"M{f(ox - orx)},{f(mid)} A{f(orx)},{f(ry)} 0 1 0 {f(ox + orx)},{f(mid)} A{f(orx)},{f(ry)} 0 1 0 {f(ox - orx)},{f(mid)}Z")
    out.append(f"M143.1,{f(bot)} L143.1,{f(top)} L157.5,{f(bot - 3)} L171.9,{f(top)} L171.9,{f(bot)}")          # M
    out.append(f"M181.1,{f(bot)} L181.1,{f(top)} L190,{f(top)} C195,{f(top)} 196.9,265 196.9,270.2 C196.9,275.5 195,279.2 190,279.2 L181.1,279.2")  # P
    out.append(f"M203.1,{f(bot)} L214.5,{f(top)} L225.9,{f(bot)} M207,283.2 L222,283.2")                           # A
    out.append(f"M233.1,{f(bot)} L233.1,{f(top)} L254.9,{f(bot)} L254.9,{f(top)}")                             # N
    out.append(f"M265.1,{f(top)} L272.5,278 L282.9,{f(top)} M272.5,278 L272.5,{f(bot)}")                             # Y
    return out


NORTH_AMERICA = [(30, 330), (118, 304), (150, 318), (168, 300), (185, 284), (198, 306), (212, 326), (226, 344), (206, 360),
                 (205, 378), (187, 392), (178, 415), (160, 430), (142, 436), (134, 449), (148, 458), (158, 474), (168, 492),
                 (150, 486), (130, 468), (112, 450), (90, 440), (40, 430), (10, 400)]
SOUTH_AMERICA = [(166, 507), (192, 486), (225, 488), (248, 503), (282, 524), (278, 556), (252, 588), (226, 612), (208, 650),
                 (192, 672), (184, 650), (198, 610), (184, 568), (168, 530)]
AFRICA = [(344, 445), (365, 428), (395, 420), (428, 424), (470, 430), (500, 428), (520, 452), (532, 478), (548, 466), (515, 500),
          (496, 522), (482, 556), (464, 600), (445, 612), (428, 562), (410, 527), (390, 505), (358, 478)]
EURASIA_MAIN = [(455, 330), (485, 290), (505, 258), (545, 236), (720, 200), (720, 475), (592, 458), (560, 452), (535, 436), (505, 428),
                (470, 424), (440, 424), (420, 420), (395, 412), (375, 408), (356, 404), (358, 390), (375, 378), (392, 372),
                (400, 352), (420, 350), (432, 336)]
SCANDINAVIA = [(408, 308), (414, 268), (436, 250), (466, 232), (486, 245), (478, 262), (470, 274), (462, 300), (444, 316), (424, 322)]
UK = [(358, 376), (372, 368), (382, 380), (372, 396), (360, 392)]
MEDITERRANEAN = [(380, 392), (402, 384), (430, 387), (455, 383), (480, 376), (502, 377), (506, 386), (490, 396), (466, 398),
                 (446, 403), (420, 400), (398, 399)]

ARC1 = [(-122, 94, 0.8), (-115, 92, 3), (-105, 90.4, 4), (-95, 88.7, 6), (-85, 86, 6.5), (-75, 83.9, 7), (-65, 81.6, 7.4),
        (-55, 79.5, 7.2), (-45, 77.3, 6.5), (-35, 75.6, 6.5), (-25, 74.1, 5.5), (-15, 72.8, 4.5), (-5, 72, 3.5), (5, 71.2, 2.5),
        (15, 71, 0.8)]
ARC2 = [(-74, 99.5, 0.8), (-65, 98.9, 3), (-55, 98, 4.2), (-45, 97, 5.6), (-35, 95.1, 6.5), (-25, 93.3, 7), (-15, 91.4, 7.2),
        (-5, 89.3, 6.8), (5, 87.3, 6.8), (15, 85.3, 6.3), (25, 83.8, 5.5), (35, 82, 5), (45, 80.8, 4), (55, 79.6, 2.8),
        (61, 78.8, 0.8)]
ARC3 = [(-31, 111, 0.8), (-15, 108.8, 4), (-5, 107.2, 5.5), (5, 105.3, 6.5), (15, 103.1, 7.3), (25, 101.3, 7.8), (35, 99.1, 8),
        (45, 97.1, 8), (55, 94.9, 7.2), (65, 93.5, 6.5), (75, 92, 5.5), (85, 91.6, 4.5), (95, 91, 3.2), (105, 90, 1.8),
        (112, 89.5, 0.8)]


def build():
    cx, cy, r = DISC
    v = " ".join(str(x) for x in VIEWBOX)
    land_paths = [("north-america", land(NORTH_AMERICA)), ("south-america", land(SOUTH_AMERICA)), ("africa", land(AFRICA)),
                  ("eurasia", land(EURASIA_MAIN) + land(SCANDINAVIA)), ("uk", land(UK))]
    holes = "".join(f'<path data-feature="continent" data-name="{n}" d="{d}" fill="#000"/>' for n, d in land_paths)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{v}" width="{VIEWBOX[2]}" height="{VIEWBOX[3]}" role="img" aria-label="Company logo">',
         f'<defs><mask id="oceanMask" maskUnits="userSpaceOnUse" x="{VIEWBOX[0]}" y="{VIEWBOX[1]}" width="{VIEWBOX[2]}" height="{VIEWBOX[3]}">'
         f'<rect x="{VIEWBOX[0]}" y="{VIEWBOX[1]}" width="{VIEWBOX[2]}" height="{VIEWBOX[3]}" fill="#fff"/>{holes}</mask></defs>',
         f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{C_DISC}" mask="url(#oceanMask)"/>',
         f'<path d="{land(MEDITERRANEAN)}" fill="{C_DISC}"/>',
         f'<path data-feature="arc" d="{arc(ARC1)}" fill="{C_ARC1}"/>',
         f'<path data-feature="arc" d="{arc(ARC2)}" fill="{C_ARC2}"/>',
         f'<path data-feature="arc" d="{arc(ARC3)}" fill="{C_ARC3}"/>',
         f'<g fill="none" stroke="{C_TEXT}" stroke-width="{LETTER_STROKE}" stroke-linejoin="miter" stroke-linecap="butt">']
    s += [f'<path data-feature="letter" d="{d}"/>' for d in letters()]
    s += ["</g>", "</svg>"]
    return "\n".join(s) + "\n"


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("build")
    out.mkdir(parents=True, exist_ok=True)
    (out / "company-globe.svg").write_text(build())
    (out / "features.json").write_text((Path(__file__).parent / "features.json").read_text())
    print("wrote", out / "company-globe.svg")
