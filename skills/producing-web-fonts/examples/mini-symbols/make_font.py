"""Generator for Mini Symbols, the worked example of a symbols-only family.

It draws five symbols that differ in kind: a filled square, an outlined circle,
a stroke cross, a diagonal arrow, and a crosshair made of several separate parts. A
symbols-only family has no x-height or cap height, so its parameters are the
symbol box, the stroke weight and the margin instead.

The symbols have no Unicode characters, so they sit in the Private Use Area,
U+E000 to U+E004. Every symbol has the same advance. Kerning is not applicable:
no pairs are specified, so the source has an empty kerning list.

It needs only the Python standard library. From the skill's root folder, write the
source, then compile it:

    bash scripts/run.sh ../examples/mini-symbols/make_font.py    # prints the path of examples/mini-symbols/build/MiniSymbols-Regular.json
    bash scripts/run.sh compile_font.py examples/mini-symbols/build/MiniSymbols-Regular.json examples/mini-symbols/build/

Never edit the JSON by hand; change a parameter here and run this again.
"""

import json
import math
import sys
from pathlib import Path

FAMILY = "Mini Symbols"
STYLE = "Regular"
# Licence, copyright, embedding permission and version are the user's decisions,
# not the generator's. This is a worked example with no user, so the values are
# labelled placeholders that say no decision was made. A real family copies the
# user's answers from SPEC.md and PROVENANCE.md here.
COPYRIGHT = "No copyright holder named by the user; see PROVENANCE.md"
LICENSE = "No licence chosen by the user; see PROVENANCE.md"
# 2 is restricted licence embedding, the default when no user has chosen.
# Only the user ever chooses 0 (installable embedding).
FS_TYPE = 2
VERSION = "1.000"
UNITS_PER_EM = 1000
ASCENDER = 800
DESCENDER = -200

# Every symbol has this advance width.
ADVANCE = 1000
# Empty space kept between the symbol box and each side of the advance.
MARGIN = 100
# Symbols are centred on this height, the math axis, so they line up with each other in text.
AXIS = 300
# Half the box height, so the box is square.
HALF = (ADVANCE - 2 * MARGIN) // 2
# The declared box, [xMin, yMin, xMax, yMax]. Every symbol's outline stays inside it.
SYMBOL_BOX = (MARGIN, AXIS - HALF, ADVANCE - MARGIN, AXIS + HALF)
# The weight of every stroke.
STROKE = 80
# Shapes with corners are pulled in from the box edge, so they look the same size as round ones.
INSET = 40

CX, CY = ADVANCE / 2, AXIS

CODEPOINTS = {
    "sym_square": 0xE000,
    "sym_circle": 0xE001,
    "sym_cross": 0xE002,
    "sym_arrow": 0xE003,
    "sym_crosshair": 0xE004,
}

BUILD = Path(__file__).resolve().parent / "build"

# A quarter ellipse is drawn as two quadratic curves. Their control points sit at
# 22.5 and 67.5 degrees, pushed out by 1/cos(22.5 degrees), so the on-curve point
# implied halfway between them lies exactly on the ellipse at 45 degrees.
PUSH = 1 / math.cos(math.radians(22.5))


def on(x, y):
    return [round(x), round(y), True]


def off(x, y):
    return [round(x), round(y), False]


def circle(cx, cy, r, clockwise=True):
    """A closed circle starting at its left point. Clockwise for an outer contour, counter-clockwise for a hole."""
    points = []
    for angle in (180, 90, 0, -90):
        points.append(on(cx + r * cos(angle), cy + r * sin(angle)))
        for a in (angle - 22.5, angle - 67.5):
            points.append(off(cx + r * PUSH * cos(a), cy + r * PUSH * sin(a)))
    return points if clockwise else points[::-1]


def rect(x0, y0, x1, y1):
    """A clockwise rectangle."""
    return [on(x0, y0), on(x0, y1), on(x1, y1), on(x1, y0)]


def cos(degrees):
    return math.cos(math.radians(degrees))


def sin(degrees):
    return math.sin(math.radians(degrees))


# Each symbol below is drawn around the centre (CX, CY) as overlap-free outlines:
# strokes that meet are one contour, a hole is drawn the other way round, and
# separate parts leave a gap between them.


def draw_square():
    h = HALF - INSET
    return [rect(CX - h, CY - h, CX + h, CY + h)]


def draw_circle():
    return [circle(CX, CY, HALF), circle(CX, CY, HALF - STROKE, clockwise=False)]


def draw_cross():
    h, t = HALF - INSET, STROKE / 2
    # One contour round both bars, clockwise from the bottom of the left arm.
    # Each arm has the same three corners, a quarter turn on from the last.
    arm = [(-h, -t), (-h, t), (-t, t)]
    corners = []
    for _ in range(4):
        corners += arm
        arm = [(y, -x) for x, y in arm]  # a quarter turn clockwise
    return [[on(CX + x, CY + y) for x, y in corners]]


def draw_arrow():
    # Drawn pointing right along the x axis, then turned 45 degrees to point up and right.
    tip = (HALF - INSET) * math.sqrt(2)  # before centring, the tip lands on the inset corner of the box
    head, wing, t = 3 * STROKE, 2.5 * STROKE, STROKE / 2
    flat = [(-tip, -t), (-tip, t), (tip - head, t), (tip - head, wing), (tip, 0), (tip - head, -wing), (tip - head, -t)]
    c, s = cos(45), sin(45)
    turned = [(x * c - y * s, x * s + y * c) for x, y in flat]
    # The head is wider than the tail, so the turned shape's box is not centred on
    # (0, 0). Move it so the box centre lands on (CX, CY), like every other symbol.
    # The flat arrow is mirror-symmetric about its shaft, so dx equals dy and the
    # arrow moves along its own diagonal.
    xs, ys = [x for x, _ in turned], [y for _, y in turned]
    dx, dy = -(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2
    return [[on(CX + x + dx, CY + y + dy) for x, y in turned]]


def draw_crosshair():
    # Five separate parts: a centre dot and four ticks, with a stroke's width of
    # space between the dot and each tick so no two parts touch.
    dot = 120
    near, far, t = dot + STROKE, HALF - INSET, STROKE / 2
    ticks = [
        rect(CX - t, CY + near, CX + t, CY + far),
        rect(CX + near, CY - t, CX + far, CY + t),
        rect(CX - t, CY - far, CX + t, CY - near),
        rect(CX - far, CY - t, CX - near, CY + t),
    ]
    return [circle(CX, CY, dot), *ticks]


DRAW = {
    "sym_square": draw_square,
    "sym_circle": draw_circle,
    "sym_cross": draw_cross,
    "sym_arrow": draw_arrow,
    "sym_crosshair": draw_crosshair,
}


def draw_notdef():
    # The fallback box is drawn as the outline of the symbol box itself, with a
    # stroke-wide wall, so it fills exactly the area every symbol must stay inside.
    x0, y0, x1, y1 = SYMBOL_BOX
    hole = rect(x0 + STROKE, y0 + STROKE, x1 - STROKE, y1 - STROKE)[::-1]
    return [rect(x0, y0, x1, y1), hole]


def make_font(style: str = STYLE, out: Path = BUILD) -> Path:
    """Write the JSON source into the folder out and return its path."""
    if style != STYLE:
        raise ValueError(f"unknown style {style!r}; {FAMILY} has only {STYLE!r}")
    glyphs = {".notdef": {"unicode": None, "advance": ADVANCE, "contours": draw_notdef()}}
    for name, draw in DRAW.items():
        glyphs[name] = {"unicode": CODEPOINTS[name], "advance": ADVANCE, "contours": draw()}
    source = {
        "family": FAMILY,
        "style": STYLE,
        "unitsPerEm": UNITS_PER_EM,
        "ascender": ASCENDER,
        "descender": DESCENDER,
        "weight": 400,
        "italicAngle": 0,
        "fsType": FS_TYPE,
        "copyright": COPYRIGHT,
        "license": LICENSE,
        "version": VERSION,
        "glyphs": glyphs,
        # Not applicable: the family specifies no kerning pairs.
        "kerning": [],
    }
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{FAMILY.replace(' ', '')}-{STYLE}.json"
    path.write_text(json.dumps(source, indent=1))
    return path


if __name__ == "__main__":
    print(make_font(*sys.argv[1:2]))
