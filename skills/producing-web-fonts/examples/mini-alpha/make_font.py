"""Generator for Mini Alpha, the worked example of an alphabetic family.

It draws the seed set n o H 0 7, plus x so the x-height is declared, in Regular
and Bold. Every glyph is a small function of the parameters below, so changing
one (say STEM) redraws every glyph that uses it. Bold differs from Regular only
through STYLES.

It needs only the Python standard library. From the skill's root folder, write a
source, then compile it:

    bash scripts/run.sh ../examples/mini-alpha/make_font.py Bold    # prints the path of examples/mini-alpha/build/MiniAlpha-Bold.json
    bash scripts/run.sh compile_font.py examples/mini-alpha/build/MiniAlpha-Bold.json examples/mini-alpha/build/

With no style argument it writes every style. Never edit the JSON by hand; change
a parameter here and run this again.
"""

import json
import math
import sys
from pathlib import Path

FAMILY = "Mini Alpha"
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

# Vertical proportions, the same in every style.
X_HEIGHT = 500
CAP_HEIGHT = 700
# Round shapes pass the flat lines a little, or they look smaller than flat ones.
OVERSHOOT = 10
# How far down from the x-height the n's arch meets its right stem.
SHOULDER = 300

# Horizontal proportions, the same in every style. Counters stay fixed, so a
# heavier stem makes a glyph wider rather than filling its inside.
COUNTER = 260  # inside width of n, o and x
CAP_COUNTER = 340  # inside width of H
FIGURE_COUNTER = 240  # inside width of 0 and 7
SIDEBEARING = 60  # space beside a straight side
ROUND_SIDEBEARING = 45  # a round side looks further away, so it gets less
SPACE = 250

# Horizontal strokes are this fraction of the stem: a little thinner looks even.
CONTRAST = 0.8
# A diagonal stroke's horizontal width, in stems, so it looks as heavy as a vertical one.
DIAGONAL = 1.2

# Everything a style changes. Bold differs from Regular only here.
STYLES = {
    "Regular": {"STEM": 80, "WEIGHT": 400},
    "Bold": {"STEM": 140, "WEIGHT": 700},
}

# Every character the family maps.
CHARACTERS = "noHx07 "

BUILD = Path(__file__).resolve().parent / "build"

# A quarter ellipse is drawn as two quadratic curves. Their control points sit at
# 22.5 and 67.5 degrees, pushed out by 1/cos(22.5 degrees), so the on-curve point
# implied halfway between them lies exactly on the ellipse at 45 degrees.
PUSH = 1 / math.cos(math.radians(22.5))


def on(x, y):
    return [round(x), round(y), True]


def off(x, y):
    return [round(x), round(y), False]


def arc(cx, cy, rx, ry, start, end):
    """Points of an elliptical arc from angle start to end, in whole quarter turns.

    Angles are in degrees, counter-clockwise from the right, so a falling angle
    draws clockwise. Both end points are included.
    """
    step = 90 if end > start else -90
    points = []
    for angle in range(start, end, step):
        points.append(on(cx + rx * cos(angle), cy + ry * sin(angle)))
        for fraction in (0.25, 0.75):
            a = angle + step * fraction
            points.append(off(cx + rx * PUSH * cos(a), cy + ry * PUSH * sin(a)))
    points.append(on(cx + rx * cos(end), cy + ry * sin(end)))
    return points


def ellipse(cx, cy, rx, ry, clockwise=True):
    """A closed ellipse. Clockwise for an outer contour, counter-clockwise for a hole."""
    points = arc(cx, cy, rx, ry, 180, -180)[:-1]  # the last point repeats the first
    return points if clockwise else points[::-1]


def rect(x0, y0, x1, y1, clockwise=True):
    points = [on(x0, y0), on(x0, y1), on(x1, y1), on(x1, y0)]
    return points if clockwise else points[::-1]


def cos(degrees):
    return math.cos(math.radians(degrees))


def sin(degrees):
    return math.sin(math.radians(degrees))


def x_at(line, y):
    """Where a straight edge, given as two (x, y) ends, crosses height y."""
    (x0, y0), (x1, y1) = line
    return x0 + (y - y0) * (x1 - x0) / (y1 - y0)


def meet(a, b):
    """Where two straight edges, each given as two (x, y) ends, cross."""
    (x1, y1), (x2, y2) = a
    (x3, y3), (x4, y4) = b
    d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / d
    return on(x1 + t * (x2 - x1), y1 + t * (y2 - y1))


def glyph(char, width, contours, left=SIDEBEARING, right=SIDEBEARING):
    """A source glyph drawn from x = 0, moved right by its left sidebearing."""
    moved = [[[x + left, y, is_on] for x, y, is_on in contour] for contour in contours]
    return {"unicode": ord(char) if char else None, "advance": left + width + right, "contours": moved}


# Each glyph below is drawn as overlap-free outlines: strokes that meet are one
# contour, and a counter is a hole drawn the other way round.


def draw_notdef(stem):
    width = 2 * stem + COUNTER
    return glyph(None, width, [rect(0, 0, width, CAP_HEIGHT), rect(stem, stem, width - stem, CAP_HEIGHT - stem, False)])


def draw_n(stem):
    bar = round(stem * CONTRAST)
    width = 2 * stem + COUNTER
    joint = X_HEIGHT - SHOULDER
    # The left stem, then the arch: outside and inside share a centre, so the
    # stroke is a full stem on the right and a bar's thickness at the top.
    outline = [
        on(0, 0),
        on(0, X_HEIGHT),
        *arc(stem, joint, width - stem, SHOULDER, 90, 0),
        on(width, 0),
        on(width - stem, 0),
        *arc(stem, joint, COUNTER, SHOULDER - bar, 0, 90),
        on(stem, 0),
    ]
    return glyph("n", width, [outline])


def draw_o(stem):
    bar = round(stem * CONTRAST)
    rx, ry = stem + COUNTER // 2, X_HEIGHT // 2 + OVERSHOOT
    cx, cy = rx, X_HEIGHT // 2
    contours = [ellipse(cx, cy, rx, ry), ellipse(cx, cy, rx - stem, ry - bar, clockwise=False)]
    return glyph("o", 2 * rx, contours, ROUND_SIDEBEARING, ROUND_SIDEBEARING)


def draw_H(stem):
    bar = round(stem * CONTRAST)
    width = 2 * stem + CAP_COUNTER
    low = round((CAP_HEIGHT - bar) / 2)
    high = low + bar
    outline = [
        on(0, 0),
        on(0, CAP_HEIGHT),
        on(stem, CAP_HEIGHT),
        on(stem, high),
        on(width - stem, high),
        on(width - stem, CAP_HEIGHT),
        on(width, CAP_HEIGHT),
        on(width, 0),
        on(width - stem, 0),
        on(width - stem, low),
        on(stem, low),
        on(stem, 0),
    ]
    return glyph("H", width, [outline])


def draw_x(stem):
    width = 2 * stem + COUNTER
    w = round(stem * DIAGONAL)
    # Two strokes: one rising to the right, one falling. Their union is one contour
    # whose four inner corners are where the strokes' edges cross.
    rise_left, rise_right = ((0, 0), (width - w, X_HEIGHT)), ((w, 0), (width, X_HEIGHT))
    fall_left, fall_right = ((0, X_HEIGHT), (width - w, 0)), ((w, X_HEIGHT), (width, 0))
    outline = [
        on(0, 0),
        meet(rise_left, fall_left),
        on(0, X_HEIGHT),
        on(w, X_HEIGHT),
        meet(fall_right, rise_left),
        on(width - w, X_HEIGHT),
        on(width, X_HEIGHT),
        meet(rise_right, fall_right),
        on(width, 0),
        on(width - w, 0),
        meet(fall_left, rise_right),
        on(w, 0),
    ]
    return glyph("x", width, [outline])


def draw_zero(stem):
    bar = round(stem * CONTRAST)
    rx, ry = stem + FIGURE_COUNTER // 2, CAP_HEIGHT // 2 + OVERSHOOT
    cx, cy = rx, CAP_HEIGHT // 2
    contours = [ellipse(cx, cy, rx, ry), ellipse(cx, cy, rx - stem, ry - bar, clockwise=False)]
    return glyph("0", 2 * rx, contours, ROUND_SIDEBEARING, ROUND_SIDEBEARING)


def draw_seven(stem):
    bar = round(stem * CONTRAST)
    width = 2 * stem + FIGURE_COUNTER
    w = round(stem * DIAGONAL)
    foot = round(width * 0.2)
    # The diagonal runs from the top right corner down to a foot left of centre.
    right = ((width, CAP_HEIGHT), (foot + w, 0))
    left = ((width - w, CAP_HEIGHT), (foot, 0))
    # The crossbar sits a little below the middle and reaches past the diagonal on both sides.
    low = round(CAP_HEIGHT * 0.42 - bar / 2)
    high = low + bar
    reach = round(FIGURE_COUNTER * 0.25)
    bar_left = x_at(left, low) - reach
    bar_right = x_at(right, high) + reach
    outline = [
        on(0, CAP_HEIGHT - bar),
        on(0, CAP_HEIGHT),
        on(width, CAP_HEIGHT),
        on(x_at(right, high), high),
        on(bar_right, high),
        on(bar_right, low),
        on(x_at(right, low), low),
        on(foot + w, 0),
        on(foot, 0),
        on(x_at(left, low), low),
        on(bar_left, low),
        on(bar_left, high),
        on(x_at(left, high), high),
        on(x_at(left, CAP_HEIGHT - bar), CAP_HEIGHT - bar),
    ]
    return glyph("7", width, [outline], SIDEBEARING, ROUND_SIDEBEARING)


DRAW = {"n": draw_n, "o": draw_o, "H": draw_H, "x": draw_x, "zero": draw_zero, "seven": draw_seven}


def make_font(style: str = "Regular", out: Path = BUILD) -> Path:
    """Write the JSON source for one style into the folder out and return its path."""
    if style not in STYLES:
        raise ValueError(f"unknown style {style!r}; {FAMILY} has {sorted(STYLES)}")
    stem = STYLES[style]["STEM"]
    glyphs = {".notdef": draw_notdef(stem), "space": {"unicode": ord(" "), "advance": SPACE, "contours": []}}
    glyphs.update({name: draw(stem) for name, draw in DRAW.items()})
    source = {
        "family": FAMILY,
        "style": style,
        "unitsPerEm": UNITS_PER_EM,
        "ascender": ASCENDER,
        "descender": DESCENDER,
        "weight": STYLES[style]["WEIGHT"],
        "italicAngle": 0,
        "fsType": FS_TYPE,
        "copyright": COPYRIGHT,
        "license": LICENSE,
        "version": VERSION,
        "glyphs": glyphs,
        "kerning": [],
    }
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{FAMILY.replace(' ', '')}-{style}.json"
    path.write_text(json.dumps(source, indent=1))
    return path


if __name__ == "__main__":
    for name in sys.argv[1:] or STYLES:
        print(make_font(name))
