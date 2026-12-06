"""Generator for the 'angel' graffiti lettering logo, drawn from parameters.

Run:  uv run --no-project --isolated python -I source/make_graphic.py [out_dir]
Writes angel.svg and features.json. No <text>: letters are stroked centre-line paths.
Coordinates are the reference's pixel coordinates (495 x 360).
"""
import json
import math
import sys
from pathlib import Path

W, H = 495, 360
INK, PAPER = "#000000", "#ffffff"
OUT_W, IN_W = 31, 19          # black outline and white body stroke widths of the letters
EXTRUDE = (0.85, 0.95)        # extrusion direction (down-right)
EXTRUDE_LEN = 7               # extrusion depth in px
WING_STROKE = 2.6

# Centre lines of the white letter bodies.
LETTERS = {
    "a": "M150,172 C130,162 108,172 106,200 C104,226 124,240 148,232 C156,229 160,222 160,214 L160,184 C160,176 156,172 150,172",
    "n": "M178,234 L178,174 C182,160 216,158 216,182 L214,232",
    "g": "M258,171 C236,171 232,196 234,206 C236,222 252,228 268,222 C277,218 283,208 283,194 L283,236 C283,262 255,272 238,262 C232,258 230,250 232,245 M283,194 C283,180 276,171 258,171",
    "e": "M302,205 C312,207 335,207 343,198 C346,176 330,165 318,170 C300,175 296,200 300,215 C304,236 332,242 346,222",
    "l": "M358,146 L358,226 L392,226",
}
# Black counters (the holes of a, g, e) as ellipses: cx, cy, rx, ry, rotation.
COUNTERS = [(131, 183, 10, 8, 0), (134, 211, 9, 12, -28), (259, 196, 9, 18, 0), (323, 185, 10, 13, 10)]
EXTRA_BLACK = ["M316,204 C324,214 340,214 347,206 C343,222 322,222 314,212Z"]
HIGHLIGHT_ARCS = ["M255,185 C253,195 255,205 258,212", "M318,178 C316,184 316,189 318,193"]
CRACKS = [
    "M143,196 L147,203 L144,210 L150,218", "M174,200 L180,206 L178,214 L184,222",
    "M226,195 L232,202 L230,210", "M233,175 L238,184 L242,190", "M268,206 L273,201 L272,214",
    "M253,238 L250,246 L255,252", "M348,196 L353,202 L350,209", "M378,214 L384,218",
    "M330,166 L335,171", "M307,215 L312,222",
]
DRIPS = [(106, 245, 268), (126, 246, 276), (135, 246, 258), (360, 244, 264), (371, 246, 282), (386, 244, 264)]
DOTS = [(90, 144, 1.8), (204, 143, 3), (196, 150, 2.2), (214, 150, 2.2), (266, 141, 2.4), (280, 144, 2.4)]
SPARKLES = [  # (cx, cy, size, solid)
    (126, 92, 9, False), (202, 112, 9, False), (404, 136, 9, False), (313, 266, 11, False),
    (93, 193, 10, True), (222, 279, 11, True), (365, 90, 9, True),
]
# Feathers of the left wing: (tip, root, width). Primaries first, then coverts.
PRIMARIES = [((92, 70), (184, 150), 34), ((88, 107), (182, 153), 28), ((98, 138), (180, 156), 22), ((112, 152), (180, 158), 14)]
COVERTS = [((135, 98), (190, 148), 26), ((145, 113), (190, 150), 18), ((153, 126), (190, 152), 14), ((161, 136), (190, 154), 11)]
MIRROR_X = 491

# Diamonds: (cx, cy, width, height, rotation deg, hatched)
DIAMONDS = [(238, 108, 54, 52, 0, True), (280, 117, 28, 24, 0, False), (96, 162, 22, 17, -8, False),
            (172, 271, 30, 28, -18, True), (397, 161, 20, 17, 8, False)]


def fmt(v):
    return f"{v:.1f}"


def feather(tip, root, w, bend=0.0):
    (tx, ty), (rx, ry) = tip, root
    mx, my = (tx + rx) / 2, (ty + ry) / 2
    dx, dy = tx - rx, ty - ry
    n = math.hypot(dx, dy)
    px, py = -dy / n, dx / n   # perpendicular, points up-right for a wing sweeping left
    if py > 0:
        px, py = -px, -py
    c1 = (mx + px * (w * 0.55 + bend), my + py * (w * 0.55 + bend))
    c2 = (mx - px * w * 0.45, my - py * w * 0.45)
    return (f"M{fmt(rx)},{fmt(ry)} C{fmt(c1[0])},{fmt(c1[1])} {fmt(c1[0] + (tx - c1[0]) * 0.6)},{fmt(c1[1] + (ty - c1[1]) * 0.6)} {fmt(tx)},{fmt(ty)} "
            f"C{fmt(c2[0] + (tx - c2[0]) * 0.5)},{fmt(c2[1] + (ty - c2[1]) * 0.5)} {fmt(c2[0])},{fmt(c2[1])} {fmt(rx)},{fmt(ry)}Z")


def wing():
    out = []
    for tip, root, w in PRIMARIES + COVERTS:
        out.append(f'<path data-feature="feather" d="{feather(tip, root, w * 0.5, 0)}" fill="{PAPER}" stroke="{INK}" stroke-width="{WING_STROKE}" stroke-linejoin="round"/>')
        # a rib line down the middle of the feather
        mx, my = tip[0] * 0.35 + root[0] * 0.65, tip[1] * 0.35 + root[1] * 0.65
        out.append(f'<path d="M{fmt(tip[0] + (root[0] - tip[0]) * 0.18)},{fmt(tip[1] + (root[1] - tip[1]) * 0.18)} L{fmt(mx)},{fmt(my)}" stroke="{INK}" stroke-width="1" stroke-linecap="round" fill="none"/>')
    out.append(f'<path d="M135,98 C170,104 190,125 191,152" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')
    out.append(f'<path d="M184,150 L192,146 L196,162 L180,164Z" fill="{INK}"/>')
    return "".join(out)


def sparkle(cx, cy, s, solid):
    k = s * 0.22
    d = (f"M{fmt(cx)},{fmt(cy - s)} Q{fmt(cx + k)},{fmt(cy - k)} {fmt(cx + s)},{fmt(cy)} Q{fmt(cx + k)},{fmt(cy + k)} {fmt(cx)},{fmt(cy + s)} "
         f"Q{fmt(cx - k)},{fmt(cy + k)} {fmt(cx - s)},{fmt(cy)} Q{fmt(cx - k)},{fmt(cy - k)} {fmt(cx)},{fmt(cy - s)}Z")
    if solid:
        return f'<path data-feature="sparkle" d="{d}" fill="{INK}"/>'
    return f'<path data-feature="sparkle" d="{d}" fill="{PAPER}" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>'


def diamond(cx, cy, w, h, rot, hatched):
    sw = max(1.6, w / 16)
    hw = w / 2
    top, girdle, bottom = cy - h / 2, cy - h * 0.12, cy + h / 2
    tl, tr = cx - hw * 0.55, cx + hw * 0.55
    gl, gr = cx - hw, cx + hw
    g = [f'<g data-feature="diamond" transform="rotate({rot} {cx} {cy})" stroke="{INK}" stroke-width="{fmt(sw)}" stroke-linejoin="round" stroke-linecap="round" fill="none">']
    g.append(f'<path d="M{fmt(tl)},{fmt(top)} L{fmt(tr)},{fmt(top)} L{fmt(gr)},{fmt(girdle)} L{fmt(cx)},{fmt(bottom)} L{fmt(gl)},{fmt(girdle)}Z" fill="{PAPER}"/>')
    g.append(f'<path d="M{fmt(gl)},{fmt(girdle)} L{fmt(gr)},{fmt(girdle)} M{fmt(tl)},{fmt(top)} L{fmt(cx - hw * 0.28)},{fmt(girdle)} L{fmt(cx)},{fmt(bottom)} '
             f'M{fmt(tr)},{fmt(top)} L{fmt(cx + hw * 0.28)},{fmt(girdle)} L{fmt(cx)},{fmt(bottom)} M{fmt(cx - hw * 0.28)},{fmt(girdle)} L{fmt(cx)},{fmt(top)} L{fmt(cx + hw * 0.28)},{fmt(girdle)}"/>')
    if hatched:
        for i in range(6):
            t = 0.35 + i * 0.1
            x0 = cx + hw * 0.1 + i * hw * 0.1
            g.append(f'<path d="M{fmt(x0)},{fmt(girdle + (bottom - girdle) * 0.1 + i * 0.5)} L{fmt(x0 + hw * 0.22 * (1 - t))},{fmt(girdle + (bottom - girdle) * 0.05)}" stroke-width="0.9"/>')
    g.append("</g>")
    return "".join(g)


def build():
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">']
    # Wings
    p.append(f'<g id="wing-left">{wing()}</g>')
    p.append(f'<g id="wing-right" transform="translate({MIRROR_X} 0) scale(-1 1)">{wing()}</g>')
    # Letter extrusion: the outline stamped repeatedly down-right.
    ext = []
    for t in range(1, EXTRUDE_LEN + 1):
        dx, dy = EXTRUDE[0] * t, EXTRUDE[1] * t
        for d in LETTERS.values():
            ext.append(f'<path d="{d}" transform="translate({fmt(dx)} {fmt(dy)})"/>')
    p.append(f'<g id="extrusion" fill="none" stroke="{INK}" stroke-width="{OUT_W}" stroke-linecap="round" stroke-linejoin="round">{"".join(ext)}</g>')
    p.append(f'<g id="outline" fill="none" stroke="{INK}" stroke-width="{OUT_W}" stroke-linecap="round" stroke-linejoin="round">'
             + "".join(f'<path d="{d}"/>' for d in LETTERS.values()) + "</g>")
    # Drips under the letters
    for x, y0, y1 in DRIPS:
        p.append(f'<path data-feature="drip" d="M{x},{y0} L{x},{y1}" stroke="{INK}" stroke-width="4.2" stroke-linecap="round" fill="none"/>')
    # White bodies with an inner thin line
    for name, d in LETTERS.items():
        p.append(f'<g data-feature="letter" id="letter-{name}" fill="none" stroke-linecap="round" stroke-linejoin="round">'
                 f'<path d="{d}" stroke="{PAPER}" stroke-width="{IN_W}"/>'
                 f'<path d="{d}" stroke="{INK}" stroke-width="{IN_W - 5}"/>'
                 f'<path d="{d}" stroke="{PAPER}" stroke-width="{IN_W - 7.2}"/></g>')
    for cx, cy, rx, ry, rot in COUNTERS:
        p.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" transform="rotate({rot} {cx} {cy})" fill="{INK}"/>')
    for d in EXTRA_BLACK:
        p.append(f'<path d="{d}" fill="{INK}"/>')
    for d in HIGHLIGHT_ARCS:
        p.append(f'<path d="{d}" fill="none" stroke="{PAPER}" stroke-width="2" stroke-linecap="round"/>')
    for d in CRACKS:
        p.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="1.1" stroke-linecap="round" stroke-linejoin="round"/>')
    # Ornaments
    for dm in DIAMONDS:
        p.append(diamond(*dm))
    p.append(f'<path d="M248,92 L252,76 M257,90 L268,74 M264,98 L278,90" stroke="{INK}" stroke-width="3" stroke-linecap="round" fill="none"/>')
    for s in SPARKLES:
        p.append(sparkle(*s))
    for cx, cy, r in DOTS:
        p.append(f'<circle data-feature="dot" cx="{cx}" cy="{cy}" r="{r}" fill="{INK}"/>')
    # Splash drops right of the L
    p.append(f'<path d="M390,182 Q393,176 395,174 Q394,182 391,192Z M393,196 Q402,186 412,184 Q404,196 395,200Z M394,205 Q403,203 408,205 Q402,210 394,209Z" fill="{INK}"/>')
    p.append("</svg>")
    return "\n".join(p)


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent.parent / "build"
    out.mkdir(parents=True, exist_ok=True)
    (out / "angel.svg").write_text(build())
    (out / "features.json").write_text(json.dumps(
        {"letter": 5, "diamond": 5, "sparkle": 7, "dot": 6, "drip": 6, "feather": 16}))
    print("wrote", out)
