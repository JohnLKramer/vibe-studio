"""Generator for Isobar Symbols, a font of ten weather symbols.

Every symbol is built from a few shared parameters (the symbol box, the stroke
weight, the gap between separate parts, the cloud proportions) and its own shape
rules. Shapes are combined with boolean operations from skia-pathops, so each
glyph is written as overlap-free outlines: outer contours clockwise, holes
counter-clockwise, as TrueType expects.

Each symbol maps to its standard Unicode weather character (see CODEPOINTS).
Every symbol has the same advance. Kerning is not applicable: the spec lists no
pairs, so the source has an empty kerning list.

Run from the delivery folder:

    uv run --no-project --isolated --with skia-pathops --with fonttools python -I source/make_font.py

It prints the path of source/build/IsobarSymbols-Regular.json. Never edit that
JSON by hand; change a parameter here and run this again.
"""

import json
import math
import sys
from pathlib import Path

import pathops
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.pointPen import SegmentToPointPen
from fontTools.pens.roundingPen import RoundingPen

FAMILY = "Isobar Symbols"
STYLE = "Regular"
# Licence, copyright, embedding permission and version are the user's decisions.
# The user could not be reached in this run, so these are the skill's placeholder
# defaults, recorded as Default in SPEC.md and PROVENANCE.md.
COPYRIGHT = "No copyright holder named by the user; see PROVENANCE.md"
LICENSE = "No licence chosen by the user; see PROVENANCE.md"
FS_TYPE = 2  # restricted licence embedding; the unreachable-user default
VERSION = "1.000"

UNITS_PER_EM = 1000
ASCENDER = 800
DESCENDER = -200
WEIGHT = 400

# Every symbol has this advance width.
ADVANCE = 1100
# Empty space between the symbol box and each side of the advance.
MARGIN = 150
# Symbols are centred on this height so they line up with each other and with text.
AXIS = 300
HALF = (ADVANCE - 2 * MARGIN) // 2
# The declared box, [xMin, yMin, xMax, yMax]. Every symbol's outline stays inside it.
SYMBOL_BOX = (MARGIN, AXIS - HALF, ADVANCE - MARGIN, AXIS + HALF)
# Symbols are drawn to fill this half-size, a little inside the box, so the
# bounds check has room for rounding.
REACH = HALF - 20
# Weight of every stroke (rays, rain, fog bars, snowflake arms, umbrella shaft).
STROKE = 72
# White space kept between separate parts (sun and cloud, cloud and rain).
GAP = 52
# Vertical-alignment tolerance in font units, from rounding to whole units.
ALIGN_TOLERANCE = 1

CX, CY = ADVANCE / 2, AXIS

CODEPOINTS = {
    "sun": 0x2600,  # BLACK SUN WITH RAYS
    "cloud": 0x2601,  # CLOUD
    "umbrella": 0x2602,  # UMBRELLA
    "snowflake": 0x2744,  # SNOWFLAKE
    "sun_behind_cloud": 0x26C5,  # SUN BEHIND CLOUD
    "thunder_cloud_rain": 0x26C8,  # THUNDER CLOUD AND RAIN
    "crescent_moon": 0x1F319,  # CRESCENT MOON
    "cloud_rain": 0x1F327,  # CLOUD WITH RAIN
    "cloud_snow": 0x1F328,  # CLOUD WITH SNOW
    "fog": 0x1F32B,  # FOG
}

BUILD = Path(__file__).resolve().parent / "build"

# A quarter circle as two quadratic curves: control points at 22.5 and 67.5
# degrees pushed out by 1/cos(22.5), so the implied on-curve point between them
# lies on the circle at 45 degrees.
PUSH = 1 / math.cos(math.radians(22.5))


def cos(d):
    return math.cos(math.radians(d))


def sin(d):
    return math.sin(math.radians(d))


# ---------------------------------------------------------------- primitives


def circle(cx, cy, r):
    p = pathops.Path()
    p.moveTo(cx - r, cy)
    for start in (180, 90, 0, -90):
        a1, a2, end = start - 22.5, start - 67.5, start - 90
        c1 = (cx + r * PUSH * cos(a1), cy + r * PUSH * sin(a1))
        c2 = (cx + r * PUSH * cos(a2), cy + r * PUSH * sin(a2))
        mid = ((c1[0] + c2[0]) / 2, (c1[1] + c2[1]) / 2)
        p.quadTo(*c1, *mid)
        p.quadTo(*c2, cx + r * cos(end), cy + r * sin(end))
    p.close()
    return p


def polygon(points):
    p = pathops.Path()
    p.moveTo(*points[0])
    for pt in points[1:]:
        p.lineTo(*pt)
    p.close()
    return p


def rect(x0, y0, x1, y1):
    return polygon([(x0, y0), (x0, y1), (x1, y1), (x1, y0)])


def stroke_line(points, width=STROKE):
    """An open polyline stroked with round caps and joins."""
    p = pathops.Path()
    p.moveTo(*points[0])
    for pt in points[1:]:
        p.lineTo(*pt)
    p.stroke(width, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
    p.convertConicsToQuads()
    return p


def stroke_arc(cx, cy, r, a0, a1, width=STROKE, steps=24):
    pts = [(cx + r * cos(a0 + (a1 - a0) * i / steps), cy + r * sin(a0 + (a1 - a0) * i / steps)) for i in range(steps + 1)]
    return stroke_line(pts, width)


def union(*paths):
    out = pathops.Path()
    for p in paths:
        out = pathops.op(out, p, pathops.PathOp.UNION)
    return out


def minus(a, b):
    return pathops.op(a, b, pathops.PathOp.DIFFERENCE)


def grown(path, by):
    """The path's area dilated by `by` units on every side."""
    edge = pathops.Path()
    edge.addPath(path)
    edge.stroke(2 * by, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
    edge.convertConicsToQuads()
    return union(path, edge)


def moved(path, dx, dy):
    return path.transform(1, 0, 0, 1, dx, dy)


# ---------------------------------------------------------------- shared shapes


def cloud(cx, base, width):
    """A filled cloud: three puffs on a flat base. Its box is width wide, 0.62 * width tall."""
    w = width
    left = (cx - 0.29 * w, base + 0.21 * w, 0.21 * w)
    top = (cx - 0.03 * w, base + 0.33 * w, 0.29 * w)
    right = (cx + 0.26 * w, base + 0.24 * w, 0.24 * w)
    body = rect(left[0], base, right[0], base + 0.24 * w)
    return union(circle(*left), circle(*top), circle(*right), body)


def sun_rays_ring(cx, cy, ring_r, ray_in, ray_out, angles=tuple(range(0, 360, 45))):
    ring = minus(circle(cx, cy, ring_r), circle(cx, cy, ring_r - STROKE))
    parts = [ring]
    for a in angles:
        parts.append(stroke_line([(cx + ray_in * cos(a), cy + ray_in * sin(a)), (cx + ray_out * cos(a), cy + ray_out * sin(a))]))
    return union(*parts)


def drop(x, y_top, length, slant=20):
    """A slanted rain streak, top at (x, y_top), leaning slant degrees from vertical."""
    dx, dy = length * sin(slant), length * cos(slant)
    return stroke_line([(x, y_top), (x - dx, y_top - dy)])


# Cloud geometry shared by the three precipitation symbols: a cloud in the upper
# part of the box, precipitation below it.
PRECIP_CLOUD_W = 1.8 * REACH
PRECIP_CLOUD_BASE = CY + REACH - 0.62 * PRECIP_CLOUD_W  # cloud top touches the reach
PRECIP_TOP = PRECIP_CLOUD_BASE - GAP - STROKE / 2  # centre line of the top of rain streaks
PRECIP_BOTTOM = CY - REACH + STROKE / 2  # centre line of the bottom of rain streaks


# ---------------------------------------------------------------- the symbols


def draw_sun():
    ring_r = 0.46 * REACH
    return sun_rays_ring(CX, CY, ring_r, ring_r + GAP + STROKE / 2, REACH - STROKE / 2)


def draw_crescent_moon():
    r = REACH
    outer = circle(CX, CY, r)
    bite = circle(CX + 0.42 * r, CY + 0.22 * r, 0.80 * r)
    return minus(outer, bite)


def draw_cloud():
    w = 2 * REACH
    return cloud(CX, CY - 0.31 * w, w)


def draw_sun_behind_cloud():
    # Sun in the upper left, cloud in front of it to the lower right. The sun is cut
    # back by the cloud plus a gap, so the two parts never touch.
    # Only the rays that clear the cloud are drawn, so no ray is left as a sliver.
    sr = 0.36 * REACH
    sx, sy = CX - 0.25 * REACH, CY + 0.25 * REACH
    ray_in = sr + 0.6 * GAP + STROKE / 2
    sun = sun_rays_ring(sx, sy, sr, ray_in, ray_in + 0.14 * REACH, angles=(0, 45, 90, 135, 180, 225))
    cw = 1.50 * REACH
    front = cloud(CX + 0.20 * REACH, CY - REACH, cw)
    return union(minus(sun, grown(front, GAP)), front)


def draw_cloud_rain():
    c = cloud(CX, PRECIP_CLOUD_BASE, PRECIP_CLOUD_W)
    length = PRECIP_TOP - PRECIP_BOTTOM
    xs = (CX - 0.42 * REACH, CX, CX + 0.42 * REACH)
    streaks = [drop(x + 0.12 * REACH, PRECIP_TOP, length / cos(20)) for x in xs]
    return union(c, *streaks)


def draw_cloud_snow():
    c = cloud(CX, PRECIP_CLOUD_BASE, PRECIP_CLOUD_W)
    r = 0.55 * STROKE
    top_y = PRECIP_TOP + STROKE / 2 - r
    bottom_y = PRECIP_BOTTOM - STROKE / 2 + r
    flakes = [circle(CX + dx * REACH, top_y, r) for dx in (-0.44, 0.0, 0.44)]
    flakes += [circle(CX + dx * REACH, bottom_y, r) for dx in (-0.22, 0.22)]
    return union(c, *flakes)


def draw_thunder_cloud_rain():
    c = cloud(CX, PRECIP_CLOUD_BASE, PRECIP_CLOUD_W)
    top = PRECIP_CLOUD_BASE - GAP
    bottom = CY - REACH
    h = top - bottom
    # A lightning bolt in the middle, a rain streak each side.
    u, v = h / 10, 1.5 * h / 10  # vertical and horizontal units of the bolt
    bolt = polygon([
        (CX - 0.6 * v, top),
        (CX + 2.0 * v, top),
        (CX + 0.7 * v, bottom + 5.6 * u),
        (CX + 2.2 * v, bottom + 5.6 * u),
        (CX - 1.2 * v, bottom),
        (CX - 0.2 * v, bottom + 4.2 * u),
        (CX - 1.8 * v, bottom + 4.2 * u),
    ])
    length = (PRECIP_TOP - PRECIP_BOTTOM) / cos(20)
    streaks = [drop(CX + dx * REACH, PRECIP_TOP, 0.8 * length) for dx in (-0.42, 0.62)]
    return union(c, bolt, *streaks)


def draw_snowflake():
    arm = REACH - STROKE / 2
    branch_at, branch_len = 0.55 * arm, 0.32 * arm
    parts = []
    for i in range(6):
        a = 90 + 60 * i
        tip = (CX + arm * cos(a), CY + arm * sin(a))
        parts.append(stroke_line([(CX, CY), tip]))
        base = (CX + branch_at * cos(a), CY + branch_at * sin(a))
        for side in (-45, 45):
            b = a + side
            parts.append(stroke_line([base, (base[0] + branch_len * cos(b), base[1] + branch_len * sin(b))]))
    return union(*parts)


def draw_fog():
    # A cloud with two staggered horizontal bars below it: layers of mist.
    c = cloud(CX, PRECIP_CLOUD_BASE, PRECIP_CLOUD_W)
    span = REACH - STROKE / 2
    bars = [(PRECIP_TOP, -1.0, 0.55), (PRECIP_BOTTOM, -0.55, 1.0)]
    parts = [stroke_line([(CX + x0 * span, y), (CX + x1 * span, y)]) for y, x0, x1 in bars]
    return union(c, *parts)


def draw_umbrella():
    r = REACH
    top = CY + REACH
    cy = top - 0.66 * r  # the line the canopy is cut along
    dome = minus(circle(CX, cy - 0.34 * r, r), rect(CX - 2 * r, cy - 2 * r, CX + 2 * r, cy))
    # Scalloped lower edge: four bites along the bottom of the canopy.
    sr = r / 4
    for i in range(4):
        dome = minus(dome, circle(CX - r + sr + 2 * sr * i, cy, sr))
    # Shaft from inside the canopy down to the hook.
    hook_r = 0.20 * r
    bottom = CY - REACH + STROKE / 2
    hook_cy = bottom + hook_r
    shaft = stroke_line([(CX, cy + 0.15 * r), (CX, hook_cy)])  # starts inside the canopy
    hook = stroke_arc(CX - hook_r, hook_cy, hook_r, 0, -180)
    return union(dome, shaft, hook)


DRAW = {
    "sun": draw_sun,
    "crescent_moon": draw_crescent_moon,
    "cloud": draw_cloud,
    "sun_behind_cloud": draw_sun_behind_cloud,
    "cloud_rain": draw_cloud_rain,
    "cloud_snow": draw_cloud_snow,
    "thunder_cloud_rain": draw_thunder_cloud_rain,
    "snowflake": draw_snowflake,
    "fog": draw_fog,
    "umbrella": draw_umbrella,
}


# ---------------------------------------------------------------- output


class _Collect:
    """A point pen that records TrueType contours as [x, y, onCurve] lists."""

    def __init__(self):
        self.contours = []

    def beginPath(self, identifier=None, **kwargs):
        self._current = []

    def addPoint(self, pt, segmentType=None, smooth=False, name=None, identifier=None, **kwargs):
        if segmentType == "curve":
            raise ValueError("cubic segment reached the point pen; Cu2QuPen should have converted it")
        self._current.append([int(pt[0]), int(pt[1]), segmentType is not None])

    def endPath(self):
        pts = self._current
        # Rounding can leave two identical on-curve points next to each other.
        cleaned = []
        for p in pts:
            if cleaned and p == cleaned[-1]:
                continue
            cleaned.append(p)
        while len(cleaned) > 1 and cleaned[0] == cleaned[-1]:
            cleaned.pop()
        if cleaned and not any(p[2] for p in cleaned):
            # An all-off-curve contour (a circle from pathops) has only implied
            # on-curve points. The source format needs one explicit on-curve point,
            # so write the implied point between the first two control points.
            a, b = cleaned[0], cleaned[1]
            cleaned.insert(1, [round((a[0] + b[0]) / 2), round((a[1] + b[1]) / 2), True])
        if len(cleaned) >= 3:
            self.contours.append(cleaned)

    def addComponent(self, *args, **kwargs):
        raise ValueError("components are not used")


def to_contours(path):
    collect = _Collect()
    pen = Cu2QuPen(RoundingPen(SegmentToPointPen(collect)), max_err=1.0)
    path.draw(pen)
    return collect.contours


def tight_bounds(contours):
    """The true outline bounds, curve extremes included, merged contour by contour."""
    boxes = [_contour_bounds(c) for c in contours]
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


def _contour_bounds(c):
    pen = BoundsPen(None)
    if c:
        # Draw a TrueType contour through the segment protocol: start on an on-curve point.
        start = next(i for i, p in enumerate(c) if p[2])
        pts = c[start:] + c[:start]
        pen.moveTo(tuple(pts[0][:2]))
        offs = []
        for x, y, on_curve in pts[1:] + [pts[0]]:
            if on_curve:
                if offs:
                    pen.qCurveTo(*offs, (x, y))
                    offs = []
                else:
                    pen.lineTo((x, y))
            else:
                offs.append((x, y))
        pen.closePath()
    return pen.bounds


def finished(name, path):
    """Simplify, centre on (CX, CY), and return TrueType contours."""
    path.simplify(fix_winding=True, keep_starting_points=False, clockwise=True)
    x0, y0, x1, y1 = path.bounds
    path = moved(path, CX - (x0 + x1) / 2, CY - (y0 + y1) / 2)
    contours = to_contours(path)
    bx0, by0, bx1, by1 = tight_bounds(contours)
    if abs((by0 + by1) / 2 - CY) > ALIGN_TOLERANCE or abs((bx0 + bx1) / 2 - CX) > ALIGN_TOLERANCE:
        raise ValueError(f"{name}: symbol not centred after rounding: bounds {(bx0, by0, bx1, by1)}")
    sx0, sy0, sx1, sy1 = SYMBOL_BOX
    if bx0 < sx0 or by0 < sy0 or bx1 > sx1 or by1 > sy1:
        raise ValueError(f"{name}: symbol outside the symbol box {SYMBOL_BOX}: bounds {(bx0, by0, bx1, by1)}")
    return contours


def draw_notdef():
    x0, y0, x1, y1 = SYMBOL_BOX
    outer = [[x0, y0, True], [x0, y1, True], [x1, y1, True], [x1, y0, True]]
    s = STROKE
    hole = [[x0 + s, y0 + s, True], [x1 - s, y0 + s, True], [x1 - s, y1 - s, True], [x0 + s, y1 - s, True]]
    return [outer, hole]


def make_font(out: Path = BUILD) -> Path:
    glyphs = {".notdef": {"unicode": None, "advance": ADVANCE, "contours": draw_notdef()}}
    for name, draw in DRAW.items():
        glyphs[name] = {"unicode": CODEPOINTS[name], "advance": ADVANCE, "contours": finished(name, draw())}
    source = {
        "family": FAMILY,
        "style": STYLE,
        "unitsPerEm": UNITS_PER_EM,
        "ascender": ASCENDER,
        "descender": DESCENDER,
        "weight": WEIGHT,
        "italicAngle": 0,
        "fsType": FS_TYPE,
        "copyright": COPYRIGHT,
        "license": LICENSE,
        "version": VERSION,
        "glyphs": glyphs,
        # Not applicable: the spec lists no kerning pairs.
        "kerning": [],
    }
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{FAMILY.replace(' ', '')}-{STYLE}.json"
    path.write_text(json.dumps(source, indent=1))
    return path


if __name__ == "__main__":
    print(make_font(*sys.argv[1:2]))
