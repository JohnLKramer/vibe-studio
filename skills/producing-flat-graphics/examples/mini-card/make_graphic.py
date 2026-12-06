"""Example generator: a six-of-hearts card, drawn from parameters.

Run:  uv run --no-project --isolated python -I make_graphic.py
Writes build/six-of-hearts.svg and build/features.json.

Every shape comes from the parameters at the top, so a revision is a parameter
change and a re-run. The "6" in the corner is drawn as a stroked path, not as <text>,
so the file needs no installed font. Each pip carries data-feature="pip" so
verify_svg.py can count them. The expected count in features.json comes from the
reference card (a six has six pips), not from this script's loop.
"""
import json
from pathlib import Path

W, H = 250, 350          # card size in SVG units
RADIUS = 14              # corner radius
INK_RED = "#c8202f"
PAPER = "#fbf6e9"
FRAME = "#1d1d1d"
PIP_SIZE = 44
# Pip centres as fractions of the card: two columns of three, the six-pip layout.
PIP_GRID = [(0.32, 0.27), (0.68, 0.27), (0.32, 0.50), (0.68, 0.50), (0.32, 0.73), (0.68, 0.73)]


def heart(cx, cy, s, flip=False):
    """One heart as a path, s wide, centred on cx, cy."""
    k = -1 if flip else 1
    x0, y0 = cx - s / 2, cy - k * s * 0.35
    return (f"M{cx:.1f},{cy + k * s * 0.5:.1f} "
            f"C{x0 - s * 0.15:.1f},{cy + k * s * 0.1:.1f} {x0:.1f},{y0 - k * s * 0.2:.1f} {cx - s * 0.25:.1f},{y0:.1f} "
            f"C{cx - s * 0.1:.1f},{y0:.1f} {cx:.1f},{y0 + k * s * 0.1:.1f} {cx:.1f},{y0 + k * s * 0.25:.1f} "
            f"C{cx:.1f},{y0 + k * s * 0.1:.1f} {cx + s * 0.1:.1f},{y0:.1f} {cx + s * 0.25:.1f},{y0:.1f} "
            f"C{x0 + s + 0:.1f},{y0 - k * s * 0.2:.1f} {x0 + s * 1.15:.1f},{cy + k * s * 0.1:.1f} {cx:.1f},{cy + k * s * 0.5:.1f}Z")


def six(x, y, h, stroke):
    """The digit 6 as a stroked path, h tall, top-left at x, y."""
    w = h * 0.6
    d = (f"M{x + w:.1f},{y + h * 0.08:.1f} C{x + w * 0.6:.1f},{y - h * 0.04:.1f} {x:.1f},{y + h * 0.2:.1f} {x:.1f},{y + h * 0.65:.1f} "
         f"C{x:.1f},{y + h * 1.05:.1f} {x + w:.1f},{y + h * 1.05:.1f} {x + w:.1f},{y + h * 0.68:.1f} "
         f"C{x + w:.1f},{y + h * 0.4:.1f} {x:.1f},{y + h * 0.4:.1f} {x:.1f},{y + h * 0.65:.1f}")
    return f'<path d="{d}" fill="none" stroke="{INK_RED}" stroke-width="{stroke}" stroke-linecap="round"/>'


def build():
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
             f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="{RADIUS}" fill="{PAPER}" stroke="{FRAME}" stroke-width="2"/>',
             six(18, 18, 30, 4), f'<path d="{heart(33, 66, 20)}" fill="{INK_RED}"/>']
    for fx, fy in PIP_GRID:
        parts.append(f'<path data-feature="pip" d="{heart(W * fx, H * fy, PIP_SIZE, flip=fy > 0.6)}" fill="{INK_RED}"/>')
    # The far corner is the near corner turned half a turn.
    parts.append(f'<g transform="rotate(180 {W / 2} {H / 2})">{six(18, 18, 30, 4)}<path d="{heart(33, 66, 20)}" fill="{INK_RED}"/></g>')
    parts.append("</svg>")
    return "\n".join(parts)


if __name__ == "__main__":
    out = Path(__file__).parent / "build"
    out.mkdir(exist_ok=True)
    (out / "six-of-hearts.svg").write_text(build())
    (out / "features.json").write_text(json.dumps({"pip": 6}))
    print(out / "six-of-hearts.svg")
