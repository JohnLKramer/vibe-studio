"""Craps table layout, drawn from parameters.

Run (from the delivery folder):
    uv run --no-project --isolated python -I source/make_graphic.py [out_dir]
Writes <out_dir>/craps-table.svg and <out_dir>/features.json (default out_dir: build/).

All lettering is stroked outlines from the small stroke font below (no <text>, no font).
Counts in features.json come from SPEC.md (read from the reference), not from the loops here.
"""
import json
import math
import sys
from pathlib import Path

W, H = 2000, 1275
GOLD = "#ecbb28"
GOLD_LT = "#f6d24a"
RED = "#e11d2d"
DICE_RED = "#d82a30"
DICE_YEL = "#f8d21c"
CREAM = "#f2e38d"
INK = "#120a02"

# ---------------------------------------------------------------- stroke font
def arc(cx, cy, rx, ry, a0, a1, n=18):
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    return pts


def _s_shape(x0, y0, w, h):
    """An S inside the box x0,y0,w,h."""
    rx, ry = w * 0.46, h * 0.25
    up = arc(x0 + w * 0.5, y0 + ry, rx, ry, -25, -270)
    lo = arc(x0 + w * 0.5, y0 + h - ry, rx, ry, -90, 155)
    return up + lo


def _build_font():
    f = {}
    f["A"] = (0.72, [[(0, 1), (0.36, 0), (0.72, 1)], [(0.12, 0.68), (0.6, 0.68)]])
    f["B"] = (0.62, [[(0, 0), (0, 1)], [(0, 0), (0.34, 0)] + arc(0.34, 0.25, 0.22, 0.25, -90, 90) + [(0, 0.5)],
                     [(0, 0.5), (0.38, 0.5)] + arc(0.38, 0.75, 0.24, 0.25, -90, 90) + [(0, 1)]])
    f["C"] = (0.74, [arc(0.4, 0.5, 0.38, 0.5, -42, -318, 24)])
    f["D"] = (0.74, [[(0, 0), (0, 1)], [(0, 0), (0.3, 0)] + arc(0.3, 0.5, 0.42, 0.5, -90, 90, 20) + [(0, 1)]])
    f["E"] = (0.56, [[(0.52, 0), (0, 0), (0, 1), (0.52, 1)], [(0, 0.5), (0.42, 0.5)]])
    f["F"] = (0.52, [[(0.5, 0), (0, 0), (0, 1)], [(0, 0.5), (0.4, 0.5)]])
    f["H"] = (0.7, [[(0, 0), (0, 1)], [(0.7, 0), (0.7, 1)], [(0, 0.5), (0.7, 0.5)]])
    f["I"] = (0.1, [[(0.05, 0), (0.05, 1)]])
    f["L"] = (0.52, [[(0, 0), (0, 1), (0.5, 1)]])
    f["M"] = (0.92, [[(0, 1), (0, 0), (0.46, 0.72), (0.92, 0), (0.92, 1)]])
    f["N"] = (0.72, [[(0, 1), (0, 0), (0.72, 1), (0.72, 0)]])
    f["O"] = (0.8, [arc(0.4, 0.5, 0.4, 0.5, 0, 360, 28)])
    f["P"] = (0.58, [[(0, 1), (0, 0), (0.3, 0)] + arc(0.3, 0.27, 0.26, 0.27, -90, 90) + [(0, 0.54)]])
    f["R"] = (0.62, [[(0, 1), (0, 0), (0.3, 0)] + arc(0.3, 0.27, 0.27, 0.27, -90, 90) + [(0, 0.54)],
                     [(0.28, 0.54), (0.62, 1)]])
    f["S"] = (0.58, [_s_shape(0.02, 0, 0.54, 1)])
    f["T"] = (0.66, [[(0, 0), (0.66, 0)], [(0.33, 0), (0.33, 1)]])
    f["V"] = (0.7, [[(0, 0), (0.35, 1), (0.7, 0)]])
    f["Y"] = (0.7, [[(0, 0), (0.35, 0.5), (0.7, 0)], [(0.35, 0.5), (0.35, 1)]])
    f["0"] = (0.56, [arc(0.28, 0.5, 0.27, 0.5, 0, 360, 24)])
    f["1"] = (0.4, [[(0.04, 0.2), (0.3, 0), (0.3, 1)]])
    f["2"] = (0.56, [arc(0.27, 0.27, 0.25, 0.27, -180, 35, 16) + [(0, 1), (0.55, 1)]])
    f["3"] = (0.56, [arc(0.26, 0.25, 0.24, 0.25, -150, 90, 14) + arc(0.26, 0.75, 0.28, 0.25, -90, 150, 14)])
    f["4"] = (0.58, [[(0.42, 1), (0.42, 0), (0, 0.68), (0.57, 0.68)]])
    f["5"] = (0.56, [[(0.5, 0), (0.08, 0), (0.04, 0.46)] + arc(0.26, 0.7, 0.28, 0.3, -125, 150, 16)])
    f["6"] = (0.56, [arc(0.28, 0.7, 0.27, 0.3, 0, 360, 22), [(0.01, 0.7), (0.04, 0.3), (0.22, 0.02), (0.46, 0)]])
    f["7"] = (0.56, [[(0, 0), (0.55, 0), (0.18, 1)]])
    f["8"] = (0.56, [arc(0.28, 0.25, 0.23, 0.25, 0, 360, 20), arc(0.28, 0.75, 0.27, 0.26, 0, 360, 20)])
    f["9"] = (0.56, [arc(0.28, 0.3, 0.27, 0.3, 0, 360, 22), [(0.55, 0.3), (0.52, 0.7), (0.33, 0.98), (0.1, 1)]])
    f["'"] = (0.1, [[(0.05, 0), (0.05, 0.3)]])
    f["a"] = (0.5, [arc(0.23, 0.73, 0.22, 0.27, 0, 360, 18), [(0.45, 0.47), (0.45, 1)]])
    f["b"] = (0.5, [[(0, 0), (0, 1)], arc(0.25, 0.73, 0.24, 0.27, 0, 360, 18)])
    f["e"] = (0.5, [[(0, 0.73), (0.49, 0.73)] + arc(0.245, 0.73, 0.245, 0.27, 0, -318, 20)])
    f["i"] = (0.1, [[(0.05, 0.45), (0.05, 1)], [(0.05, 0.14), (0.05, 0.16)]])
    f["l"] = (0.1, [[(0.05, 0), (0.05, 1)]])
    f["m"] = (0.86, [[(0, 0.45), (0, 1)], arc(0.2, 0.67, 0.2, 0.2, 180, 360, 12) + [(0.4, 1)],
                     arc(0.62, 0.67, 0.2, 0.2, 180, 360, 12) + [(0.82, 1)], [(0.4, 0.67), (0.4, 1)]][:3])
    f["n"] = (0.5, [[(0, 0.45), (0, 1)], arc(0.22, 0.67, 0.22, 0.2, 180, 360, 12) + [(0.44, 1)]])
    f["o"] = (0.5, [arc(0.25, 0.73, 0.25, 0.27, 0, 360, 18)])
    f["r"] = (0.34, [[(0, 0.45), (0, 1)], arc(0.2, 0.68, 0.2, 0.2, 180, 300, 8)])
    f["s"] = (0.4, [_s_shape(0.02, 0.45, 0.36, 0.55)])
    f["t"] = (0.36, [[(0.14, 0.1), (0.14, 0.86), (0.22, 1), (0.34, 1)], [(0, 0.45), (0.32, 0.45)]])
    f["u"] = (0.5, [[(0, 0.45), (0, 0.78)] + arc(0.22, 0.78, 0.22, 0.22, 180, 0, 12) + [(0.44, 0.45)], [(0.44, 0.45), (0.44, 1)]])
    f["x"] = (0.5, [[(0, 0.45), (0.5, 1)], [(0.5, 0.45), (0, 1)]])
    f["y"] = (0.5, [[(0, 0.45), (0.25, 0.86)], [(0.5, 0.45), (0.14, 1.28)]])
    return f


FONT = _build_font()
SPACE = 0.34


def layout(segs, track):
    """segs: list of (string, scale). Returns glyph placements and total unit width."""
    cur, items = 0.0, []
    for s, sc in segs:
        for ch in s:
            if ch == " ":
                cur += SPACE * sc
                continue
            w, strokes = FONT[ch]
            items.append((cur, sc, strokes))
            cur += (w + track) * sc
    return items, cur - track


def text(segs, x, y, h, color, anchor="middle", weight=0.08, fit=None, wscale=1.0, shear=0.0, rot=0.0,
         track=0.12, shadow=None, feature=None, opacity=None):
    """Stroked lettering. x,y is the centre of the cap height line (anchor sets the x meaning)."""
    if isinstance(segs, str):
        segs = [(segs, 1.0)]
    items, total = layout(segs, track)
    xs = h * wscale if fit is None else fit / total
    off = {"middle": -total * xs / 2, "start": 0.0, "end": -total * xs}[anchor]
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    parts = []
    for cur, sc, strokes in items:
        for st in strokes:
            pts = []
            for ux, uy in st:
                lx = (cur + ux * sc) * xs + off
                ly = (uy - 1) * sc * h + h / 2
                lx += shear * (-ly + h / 2)
                pts.append((x + lx * cr - ly * sr, y + lx * sr + ly * cr))
            parts.append("M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts))
    d = " ".join(parts)
    sw = max(weight * h, 0.9)
    attrs = f'fill="none" stroke-width="{sw:.2f}" stroke-linecap="round" stroke-linejoin="round"'
    if opacity is not None:
        attrs += f' opacity="{opacity}"'
    out = ""
    if shadow:
        col, dx, dy = shadow
        out += f'<path d="{d}" transform="translate({dx},{dy})" stroke="{col}" {attrs}/>'
    feat = f' data-feature="{feature}"' if feature else ""
    out += f'<path d="{d}" stroke="{color}" {attrs}{feat}/>'
    return out


def arc_text(s, cx, cy, r, mid_deg, h, color, weight=0.1):
    """Letters set along a circle, upright toward the outside."""
    items, total = layout([(s, 1.0)], 0.1)
    span = total * h * 0.9 / r  # radians
    out = []
    a = math.radians(mid_deg) - span / 2
    for ch in s:
        if ch == " ":
            a += SPACE * h * 0.9 / r
            continue
        w = FONT[ch][0]
        am = a + w * h * 0.9 / r / 2
        px, py = cx + r * math.cos(am), cy + r * math.sin(am)
        out.append(text(ch, px, py, h, color, weight=weight, rot=math.degrees(am) + 90))
        a += (w + 0.1) * h * 0.9 / r
    return "".join(out)


# ---------------------------------------------------------------- shapes
PIPS = {
    1: [(1, 1)], 2: [(0, 0), (2, 2)], 3: [(0, 0), (1, 1), (2, 2)], 4: [(0, 0), (2, 0), (0, 2), (2, 2)],
    5: [(0, 0), (2, 0), (1, 1), (0, 2), (2, 2)],
    "6v": [(0, 0), (2, 0), (0, 1), (2, 1), (0, 2), (2, 2)],
    "6h": [(0, 0), (1, 0), (2, 0), (0, 2), (1, 2), (2, 2)],
}
FR = [0.25, 0.5, 0.75]


def die(x, y, s, body, pipcol, pips, kind, pr=0.09):
    """One die (top-left x,y, size s). kind is 'center' or 'bar' for the feature tags."""
    o = f'<rect x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s}" rx="{s * 0.15:.1f}" fill="{body}" data-feature="{kind}-die"/>'
    o += f'<rect x="{x + 1:.1f}" y="{y + 1:.1f}" width="{s - 2}" height="{s - 2}" rx="{s * 0.14:.1f}" fill="none" stroke="#000" stroke-opacity=".18" stroke-width="1.4"/>'
    for c, r in PIPS[pips]:
        o += f'<circle cx="{x + FR[c] * s:.1f}" cy="{y + FR[r] * s:.1f}" r="{s * pr:.1f}" fill="{pipcol}" data-feature="{kind}-pip"/>'
    return o


def oval_bowl(cx, cy, rx, ry):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"/>'


def line(x1, y1, x2, y2, extra=""):
    return f'<path d="M{x1},{y1} L{x2},{y2}" {extra}/>'


# ---------------------------------------------------------------- damask
def leaf(cx, cy, ln, wd, ang):
    """A pointed leaf of length ln along angle ang, base at cx,cy."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    vx, vy = -uy, ux
    tip = (cx + ux * ln, cy + uy * ln)
    c1 = (cx + ux * ln * 0.3 + vx * wd, cy + uy * ln * 0.3 + vy * wd)
    c2 = (cx + ux * ln * 0.75 + vx * wd * 0.6, cy + uy * ln * 0.75 + vy * wd * 0.6)
    c3 = (cx + ux * ln * 0.75 - vx * wd * 0.6, cy + uy * ln * 0.75 - vy * wd * 0.6)
    c4 = (cx + ux * ln * 0.3 - vx * wd, cy + uy * ln * 0.3 - vy * wd)
    return (f"M{cx:.0f},{cy:.0f} C{c1[0]:.0f},{c1[1]:.0f} {c2[0]:.0f},{c2[1]:.0f} {tip[0]:.0f},{tip[1]:.0f} "
            f"C{c3[0]:.0f},{c3[1]:.0f} {c4[0]:.0f},{c4[1]:.0f} {cx:.0f},{cy:.0f}Z")


TILE_W, TILE_H = 500, 585
# (x, y, length, width, angle) for the left half of one tile motif, mirrored about x=255 and x=505.
LEAVES = [
    (255, 45, 50, 14, 90), (255, 45, 50, 14, 270), (255, 45, 50, 14, 0), (255, 45, 50, 14, 180),
    (255, 45, 44, 13, 45), (255, 45, 44, 13, 135), (255, 45, 44, 13, 225), (255, 45, 44, 13, 315),
    (225, 70, 90, 22, 150), (200, 60, 110, 20, 200), (170, 100, 90, 20, 170), (215, 130, 75, 18, 120),
    (225, 150, 70, 20, 100), (230, 200, 90, 22, 90), (205, 215, 85, 20, 130), (190, 330, 120, 26, 200),
    (240, 300, 120, 24, 110), (215, 380, 110, 24, 160), (250, 430, 100, 22, 90), (150, 190, 70, 18, 200),
    (110, 150, 60, 16, 215), (120, 215, 60, 16, 160),
    (500, 150, 70, 16, 270), (500, 200, 60, 20, 250), (460, 240, 90, 22, 160), (440, 330, 120, 26, 150),
    (500, 300, 120, 20, 90), (470, 400, 100, 24, 120), (500, 440, 80, 20, 90),
]


def damask():
    dark, light = "#019957", "#2bb870"
    g = []
    for dx in (-TILE_W, 0, TILE_W):
        for dy in (-TILE_H, 0, TILE_H):
            for (x, y, ln, wd, ang) in LEAVES:
                for mx in (1, -1):
                    for cx0 in (255, 505):
                        px = cx0 + mx * (x - cx0) if cx0 == 255 else cx0 + mx * (x - cx0)
                        a2 = ang if mx == 1 else 180 - ang
                        if cx0 == 505 and x < 400:
                            continue
                        if cx0 == 255 and x > 400:
                            continue
                        d = leaf(px + dx, y + dy, ln, wd * 1.1, a2)
                        g.append(f'<path d="{d}" fill="{dark}" stroke="{light}" stroke-opacity=".55" stroke-width="2"/>')
            g.append(f'<circle cx="{255 + dx}" cy="{45 + dy}" r="16" fill="#0d9754" stroke="{light}" stroke-opacity=".6" stroke-width="2"/>')
            g.append(f'<circle cx="{255 + dx}" cy="{45 + dy}" r="6" fill="{dark}"/>')
            for bx in (0, 500):
                g.append(f'<ellipse cx="{bx + dx}" cy="{200 + dy}" rx="26" ry="38" fill="{dark}" stroke="{light}" stroke-opacity=".55" stroke-width="2"/>')
    return "\n".join(g)


# ---------------------------------------------------------------- scene
def build():
    o = []
    A = o.append
    A(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
    A('<title>Craps table layout on green damask cloth</title>')
    A("<defs>")
    A(f'<pattern id="damask" patternUnits="userSpaceOnUse" x="0" y="0" width="{TILE_W}" height="{TILE_H}">'
      f'<rect width="{TILE_W}" height="{TILE_H}" fill="#007a41"/>{damask()}</pattern>')
    A('<linearGradient id="rail" gradientUnits="userSpaceOnUse" x1="0" y1="340" x2="0" y2="1027">'
      '<stop offset="0" stop-color="#015a2e"/><stop offset=".3" stop-color="#007540"/><stop offset=".62" stop-color="#00824b"/>'
      '<stop offset=".9" stop-color="#01723f"/><stop offset="1" stop-color="#067a45"/></linearGradient>')
    A('<linearGradient id="place" gradientUnits="userSpaceOnUse" x1="0" y1="340" x2="0" y2="554">'
      '<stop offset="0" stop-color="#005a2e"/><stop offset="1" stop-color="#007641"/></linearGradient>')
    A('<linearGradient id="come" gradientUnits="userSpaceOnUse" x1="0" y1="554" x2="0" y2="726">'
      '<stop offset="0" stop-color="#008a4f"/><stop offset=".5" stop-color="#009856"/><stop offset="1" stop-color="#009353"/></linearGradient>')
    A('<linearGradient id="field" gradientUnits="userSpaceOnUse" x1="0" y1="726" x2="0" y2="900">'
      '<stop offset="0" stop-color="#00884e"/><stop offset=".55" stop-color="#00824b"/><stop offset="1" stop-color="#01723e"/></linearGradient>')
    A('<linearGradient id="barstrip" gradientUnits="userSpaceOnUse" x1="0" y1="900" x2="0" y2="962">'
      '<stop offset="0" stop-color="#00703c"/><stop offset="1" stop-color="#005f34"/></linearGradient>')
    A('<linearGradient id="passbot" gradientUnits="userSpaceOnUse" x1="0" y1="962" x2="0" y2="1027">'
      '<stop offset="0" stop-color="#00703c"/><stop offset="1" stop-color="#05864d"/></linearGradient>')
    A('<linearGradient id="center" gradientUnits="userSpaceOnUse" x1="0" y1="562" x2="0" y2="1027">'
      '<stop offset="0" stop-color="#005a2e"/><stop offset=".14" stop-color="#006e3d"/><stop offset=".3" stop-color="#007a45"/>'
      '<stop offset=".43" stop-color="#009152"/><stop offset=".68" stop-color="#009050"/><stop offset=".75" stop-color="#008a4d"/>'
      '<stop offset=".84" stop-color="#016d3d"/><stop offset="1" stop-color="#01623a"/></linearGradient>')
    A("</defs>")
    A(f'<rect width="{W}" height="{H}" fill="url(#damask)"/>')

    # dark halo behind the table (no blur: stacked outlines)
    lobe_fill = ("M312,340 L248,402 L248,860 C248,960 320,1027 430,1027 L782,1027 Q808,1027 808,1000 "
                 "L808,340 Z")
    for i, op in ((14, .06), (9, .08), (5, .1)):
        A(f'<g fill="none" stroke="#02351c" stroke-opacity="{op}" stroke-width="{2 * i}" stroke-linejoin="round">'
          f'<path d="{lobe_fill}"/><path d="{mirror_path(lobe_fill)}"/></g>')

    # left lobe geometry drawn once, then mirrored
    def half(side):
        g = []
        G = g.append
        G(f'<path d="{lobe_fill}" fill="url(#rail)"/>')
        G('<path d="M375,340 L808,340 L808,900 L490,900 C430,900 375,860 375,790 Z" fill="url(#field)"/>')
        G('<rect x="375" y="554" width="433" height="172" fill="url(#come)"/>')
        G('<path d="M312,962 L808,962 L808,900 L490,900 C430,900 375,860 375,790 L312,790 Z" fill="url(#barstrip)" opacity=".0"/>')
        G('<path d="M375,900 L808,900 L808,962 L440,962 C400,962 375,935 375,900Z" fill="url(#barstrip)" opacity=".0"/>')
        G('<path d="M312,962 L808,962 L808,1000 Q808,1027 782,1027 L430,1027 C380,1027 330,1008 290,975 Z" fill="url(#passbot)" opacity=".85"/>')
        gold = f'fill="none" stroke="{GOLD}" stroke-width="3.6" stroke-linejoin="round" stroke-linecap="round"'
        G(f'<g {gold}>')
        G("<path d='M312,340 L248,402 L248,860 C248,960 320,1027 430,1027 L782,1027 Q808,1027 808,1000 L808,562'/>")
        G("<path d='M312,340 L312,845 C312,925 375,962 445,962 L808,962'/>")
        G("<path d='M375,340 L375,790 C375,860 430,900 490,900 L808,900'/>")
        G("<path d='M375,726 L808,726'/>")
        G("<path d='M500,554 L500,726'/>")
        G("</g>")
        return "".join(g)

    A(half(1))
    A(f'<g transform="translate({W},0) scale(-1,1)">{half(-1)}</g>')
    A('<rect x="375" y="340" width="1250" height="214" fill="url(#place)"/>')

    gold = f'fill="none" stroke="{GOLD}" stroke-width="3.6" stroke-linecap="round"'
    # place row
    A(f'<g {gold}>')
    A('<path d="M312,340 L1688,340"/>')
    for y in (392, 409, 537, 554):
        A(f'<path d="M375,{y} L1625,{y}"/>')
    for x in (375, 583, 791, 1000, 1209, 1417, 1625):
        A(f'<path d="M{x},340 L{x},554" data-feature="place-divider"/>')
    A("</g>")
    for x in (583, 791, 1000, 1209, 1417):
        for y in (417, 470, 529):
            A(f'<path d="M{x - 5},{y} L{x},{y - 5} L{x + 5},{y} L{x},{y + 5}Z" fill="{GOLD}"/>')
    # cut the top line's right side over rail: right rail lines handled by mirror

    # center panel
    A(f'<rect x="818" y="562" width="364" height="465" rx="2" fill="none"/>')
    cp = ("M818,1000 L818,622 Q818,562 878,562 L1122,562 Q1182,562 1182,622 L1182,1000 Q1182,1027 1155,1027 "
          "L845,1027 Q818,1027 818,1000 Z")
    A(f'<path d="{cp}" fill="url(#center)" stroke="{GOLD}" stroke-width="5" stroke-linejoin="round"/>')
    ci = ("M828,1000 L828,626 Q828,572 882,572 L1118,572 Q1172,572 1172,626 L1172,1000 Q1172,1017 1155,1017 "
          "L845,1017 Q828,1017 828,1000 Z")
    A(f'<path d="{ci}" fill="none" stroke="{GOLD}" stroke-width="2.4" stroke-linejoin="round"/>')
    A(f'<g {gold.replace(chr(34)+"3.6"+chr(34), chr(34)+"3.2"+chr(34))}>')
    for y in (627, 711, 796, 882, 967):
        A(f'<path d="M828,{y} L1172,{y}"/>')
    A('<path d="M1000,627 L1000,967"/>')
    A("</g>")
    A(f'<rect x="953" y="838" width="94" height="84" rx="9" fill="#005d33" stroke="{GOLD}" stroke-width="4"/>')
    A(f'<rect x="959" y="844" width="82" height="72" rx="5" fill="none" stroke="{GOLD}" stroke-width="1.8"/>')

    # ------------------------------------------------------------ dice (center)
    yel = [  # row y, left pips, right pips
        (637, 3, 5), (721, 4, 2)]
    for ry, lp, rp in yel:
        for dx, p in ((862, lp), (912, lp), (1051, rp), (1101, rp)):
            A(die(dx, ry, 39, DICE_YEL, INK, p, "center", 0.085))
    A(die(839, 807, 46, DICE_RED, "#fff", 1, "center"))
    A(die(895, 807, 46, DICE_RED, "#fff", 1, "center"))
    A(die(839, 891, 46, DICE_RED, "#fff", 1, "center"))
    A(die(895, 891, 46, DICE_RED, "#fff", 2, "center"))
    A(die(1055, 807, 46, DICE_RED, "#fff", "6v", "center"))
    A(die(1114, 807, 46, DICE_RED, "#fff", "6v", "center"))
    A(die(1058, 891, 46, DICE_RED, "#fff", "6v", "center"))
    A(die(1112, 891, 46, DICE_RED, "#fff", 5, "center"))

    # ------------------------------------------------------------ bar dice
    def bar(x, y, kind):
        return die(x, y, 34, DICE_RED, "#fff", kind, "bar", 0.1)
    for cx, cy in ((417, 681), (460, 681), (1540, 681), (1583, 681)):
        A(bar(cx - 17, cy - 17, "6v"))
    for cx, cy in ((631, 930), (669, 930), (1503, 930), (1541, 930)):
        A(bar(cx - 17, cy - 17, "6v"))
    for cx, cy in ((345, 713), (345, 752), (1657, 535), (1657, 571)):
        A(bar(cx - 17, cy - 17, "6h"))

    # ------------------------------------------------------------ field rings and bullets
    def field(dx):
        r = []
        for cx, label, ang in ((432, "2", -105), (759, "12", -78)):
            r.append(f'<circle cx="{cx + dx}" cy="824" r="27" fill="none" stroke="{GOLD}" stroke-width="3.2" data-feature="field-ring"/>')
            r.append(text(label, cx + dx, 824, 26, GOLD_LT, weight=0.09, wscale=0.9, shear=0.14))
            r.append(arc_text("Pays Double", cx + dx, 824, 40, ang, 9, GOLD, 0.11))
        for x, s in ((475, "3"), (528, "4"), (580, "9"), (641, "10"), (708, "11")):
            r.append(text(s, x + dx, 802, 30, GOLD_LT, weight=0.09, wscale=0.95, shear=0.12))
        for x in (502, 553, 606, 675):
            r.append(f'<circle cx="{x + dx}" cy="804" r="4.6" fill="{GOLD}" data-feature="field-bullet"/>')
        r.append(text("FIELD", 601 + dx, 837, 18, GOLD, fit=80, weight=0.14))
        return "".join(r)
    A(field(0))
    A(field(815))

    # ------------------------------------------------------------ place row
    boxes = [("4", 482, 62, 85, 0), ("5", 680, 56, 85, 0), ("Six", 893, 66, 36, .3), ("8", 1102, 60, 85, 0),
             ("Nine", 1310, 108, 40, .3), ("10", 1520, 106, 85, 0)]
    for s, cx, fw, h, sh in boxes:
        cy = 470 if h > 50 else (469 if s == "Six" else 467)
        wgt = 0.1 if h > 50 else 0.1
        A(text(s, cx, cy, h, GOLD_LT, fit=fw, weight=wgt, shear=sh, shadow=("#10300f", 3, 3), feature="place-box"))
    caps = ["9 TO 5", "7 TO 5", "7 TO 6", "7 TO 6", "7 TO 5", "9 TO 5"]
    for (s, cx, fw, h, sh), c in zip(boxes, caps):
        A(text("PLACE BET PAYS " + c, cx, 547, 7, "#0c1a0a", fit=104, weight=0.2))

    # ------------------------------------------------------------ words
    for x0, bx in ((0, 438), (1125, 1563)):
        A(text("Don't", bx, 598, 19, INK, fit=70, weight=0.11))
        A(text("Come", bx, 622, 19, INK, fit=78, weight=0.11))
        A(text("Bar", bx, 646, 19, INK, fit=46, weight=0.11))
    A(text("COME", 656, 648, 72, RED, fit=278, weight=0.105))
    A(text("COME", 1344, 648, 72, RED, fit=278, weight=0.105))
    A(text("PASS LINE", 560, 993, 34, "#fff", fit=254, weight=0.12, shadow=("#04210f", 2, 2)))
    A(text("PASS LINE", 1440, 993, 34, "#fff", fit=254, weight=0.12, shadow=("#04210f", 2, 2)))
    A(text("PASS LINE", 282, 637, 36, "#fff", fit=255, weight=0.1, rot=90, shadow=("#04210f", 2, 2)))
    A(text("PASS LINE", 1718, 637, 36, "#fff", fit=255, weight=0.1, rot=90, shadow=("#04210f", 2, 2)))
    A(text("Don't Pass Bar", 345, 597, 24, INK, fit=168, weight=0.11, rot=90))
    A(text("Don't Pass Bar", 1657, 690, 24, INK, fit=162, weight=0.11, rot=-90))
    A(text("Don't Pass Bar", 512, 930, 25, INK, fit=163, weight=0.11))
    A(text("Don't Pass Bar", 1384, 930, 25, INK, fit=163, weight=0.11))

    # center text
    def odds(cx, cy, a, b, c="1", h=20, col=CREAM):
        fit = 92 if len(a) == 2 else 70
        return text([(a, 1.0), (" ", 1.0), ("TO", 0.78), (" ", 1.0), (c, 1.0)], cx, cy, h, col, weight=0.14, fit=fit)
    A(odds(882, 594, "4", "", "1", 20))
    A(odds(1119, 594, "4", "", "1", 20))
    A(text("ANY SEVEN", 1000, 594, 25, RED, fit=142, weight=0.13))
    for (cx, cy, n) in ((905, 692, "9"), (1100, 692, "7"), (905, 777, "9"), (1100, 777, "7")):
        A(odds(cx, cy, n, "", "1", 20))
    for (cx, cy, n) in ((888, 863, "30"), (1105, 863, "30"), (890, 946, "15"), (1107, 944, "15")):
        A(odds(cx, cy, n, "", "1", 20))
    A(odds(886, 999, "7", "", "1"))
    A(odds(1110, 999, "7", "", "1"))
    A(text("HORN", 1000, 865, 25, RED, fit=76, weight=0.12))
    A(text("BET", 1000, 896, 25, RED, fit=44, weight=0.12))
    A(text("ANY", 1000, 981, 15, RED, fit=44, weight=0.13))
    A(text("CRAPS", 1000, 1008, 26, RED, fit=104, weight=0.13))

    A("</svg>")
    return "\n".join(o)


def mirror_path(d):
    """Mirror a path made of absolute M/L/C/Q commands about x=1000."""
    import re
    out = []
    for tok in re.findall(r"[MLCQZ]|-?\d+\.?\d*,-?\d+\.?\d*", d):
        if tok in "MLCQZ":
            out.append(tok)
        else:
            x, y = tok.split(",")
            out.append(f"{W - float(x):g},{y}")
    return " ".join(out)


FEATURES = {
    "center-die": 16, "center-pip": 56, "bar-die": 12, "bar-pip": 72, "place-box": 6,
    "field-ring": 4, "field-bullet": 8, "place-divider": 7,
}

if __name__ == "__main__":
    out_dir = Path(sys.argv[1] if len(sys.argv) > 1 else "build")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "craps-table.svg").write_text(build())
    (out_dir / "features.json").write_text(json.dumps(FEATURES))
    print(out_dir / "craps-table.svg")
