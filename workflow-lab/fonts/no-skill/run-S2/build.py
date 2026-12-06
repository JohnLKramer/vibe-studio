"""Build "Penline Symbols": arrows and bullets drawn with one pen.

Every glyph is made from centerlines stroked by the same round pen
(width STROKE, round caps, round joins). Solid shapes are their own
outline filled and then stroked by that pen, so their corners carry the
same 40-unit radius as every stroke end. The script writes OTF (CFF,
for desktop and print apps), TTF (TrueType, for apps and PDF engines
that prefer it) and WOFF2/WOFF made from the TTF (for the web) into fonts/.
"""

import math
from pathlib import Path

import pathops
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

UPM = 1000
STROKE = 80  # the one pen width; every glyph uses it
AXIS = 280  # vertical centre of all symbols (near the middle of a lowercase x)
ASC, DESC = 800, -200
FAMILY = "Penline Symbols"
VERSION = "1.000"
OUT = Path(__file__).parent / "fonts"

# Arrow geometry, shared by every arrow so heads and shafts match.
SHAFT = 600  # tip-to-tail centreline length of a normal arrow
LONG_SHAFT = 900  # long arrows U+27F5..U+27FA
HEAD = 150  # arrowhead arm, measured along each axis (arm length 212 at 45 degrees)
DOUBLE_GAP = 95  # half the centre-to-centre distance of double-arrow shafts
DOUBLE_HEAD_MARGIN = 115  # how far a double head reaches past the outer shafts
CIRCLE_HEAD = 110  # arrowhead of the circle arrows U+21BA/21BB
ARROW_ADVANCE = 800
LONG_ARROW_ADVANCE = 1100
BULLET_SIDEBEARING = 110


# ---------------------------------------------------------------- geometry


def rot(pt, deg):
    a = math.radians(deg)
    x, y = pt
    return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))


class Shape:
    """Centrelines (stroked) and closed outlines (filled + stroked)."""

    def __init__(self):
        self.lines = []  # list of (points, closed)
        self.fills = []  # list of closed point lists
        self.arcs = []  # list of (cx, cy, r, a0, a1) in degrees, a1 may be < a0
        self.dots = []  # single pen touches

    def line(self, *pts, closed=False):
        self.lines.append((list(pts), closed))
        return self

    def fill(self, *pts):
        self.fills.append(list(pts))
        return self

    def arc(self, cx, cy, r, a0, a1):
        self.arcs.append((cx, cy, r, a0, a1))
        return self

    def dot(self, x, y, r=0):
        # A pen touch at (x, y); r > 0 is a centreline circle filled in,
        # so its ink radius is r + STROKE / 2.
        self.dots.append((x, y, r))
        return self

    def transformed(self, fn):
        s = Shape()
        s.lines = [([fn(p) for p in pts], c) for pts, c in self.lines]
        s.fills = [[fn(p) for p in pts] for pts in self.fills]
        s.dots = [(*fn((x, y)), r) for x, y, r in self.dots]
        s.arcs = list(self.arcs)  # arcs are only used in unrotated glyphs
        return s

    def rotated(self, deg):
        assert not self.arcs, "rotate arcs by angle instead"
        return self.transformed(lambda p: rot(p, deg))

    def mirrored_x(self):
        assert not self.arcs
        return self.transformed(lambda p: (-p[0], p[1]))

    def __add__(self, other):
        s = Shape()
        s.lines = self.lines + other.lines
        s.fills = self.fills + other.fills
        s.arcs = self.arcs + other.arcs
        s.dots = self.dots + other.dots
        return s


def arc_into(path, cx, cy, r, a0, a1, move=True):
    """Append a circular arc as cubic Beziers (at most 90 degrees each)."""
    n = max(1, math.ceil(abs(a1 - a0) / 90))
    step = math.radians((a1 - a0) / n)
    k = 4 / 3 * math.tan(step / 4)
    a = math.radians(a0)
    p = (cx + r * math.cos(a), cy + r * math.sin(a))
    if move:
        path.moveTo(*p)
    for _ in range(n):
        b = a + step
        c1 = (p[0] - k * r * math.sin(a), p[1] + k * r * math.cos(a))
        q = (cx + r * math.cos(b), cy + r * math.sin(b))
        c2 = (q[0] + k * r * math.sin(b), q[1] - k * r * math.cos(b))
        path.cubicTo(*c1, *c2, *q)
        a, p = b, q


def to_outline(shape, dx, dy):
    """Stroke and fill a Shape into one overlap-free pathops.Path."""
    parts = []

    def stroked(src):
        out = pathops.Path()
        src.stroke(STROKE, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
        # Skia strokes round ends as conics; fonts need quadratics or cubics.
        src.convertConicsToQuads(tolerance=0.25)
        out.addPath(src)
        return out

    def segments(pts, closed):
        # Each segment is stroked on its own with round caps. The union of
        # round-capped segments is exactly a round-joined polyline, and it
        # avoids Skia's closed-contour stroker, which can lose the inner hole.
        ring = pts + [pts[0]] if closed else pts
        for (x0, y0), (x1, y1) in zip(ring, ring[1:]):
            p = pathops.Path()
            p.moveTo(x0 + dx, y0 + dy)
            p.lineTo(x1 + dx, y1 + dy)
            parts.append(stroked(p))

    for pts, closed in shape.lines:
        segments(pts, closed)
    for pts in shape.fills:
        p = pathops.Path()
        p.moveTo(pts[0][0] + dx, pts[0][1] + dy)
        for x, y in pts[1:]:
            p.lineTo(x + dx, y + dy)
        p.close()
        parts.append(pathops.simplify(p))
        segments(pts, True)
    for cx, cy, r, a0, a1 in shape.arcs:
        p = pathops.Path()
        arc_into(p, cx + dx, cy + dy, r, a0, a1)
        if abs(abs(a1 - a0) - 360) < 1e-6:
            p.close()
        parts.append(stroked(p))
    for x, y, r in shape.dots:
        p = pathops.Path()
        arc_into(p, x + dx, y + dy, r + STROKE / 2, 0, 360)
        p.close()
        parts.append(p)

    builder = pathops.OpBuilder(fix_winding=True, keep_starting_points=False)
    for part in parts:
        builder.add(part, pathops.PathOp.UNION)
    # clockwise=False gives counter-clockwise outer contours, the CFF convention.
    return builder.resolve()


def bounds(shape):
    """Ink bounds of a Shape (centrelines grown by half the pen)."""
    p = to_outline(shape, 0, 0)
    return p.bounds


# ---------------------------------------------------------------- arrows


def arrow_right(length=SHAFT, head=HEAD):
    t = length / 2
    return Shape().line((-t, 0), (t, 0)).line((t - head, head), (t, 0), (t - head, -head))


def arrow_both(length=SHAFT, head=HEAD):
    t = length / 2
    return (
        Shape()
        .line((-t, 0), (t, 0))
        .line((t - head, head), (t, 0), (t - head, -head))
        .line((-t + head, head), (-t, 0), (-t + head, -head))
    )


def chevron_for_double(tip_x, sign=1):
    h = DOUBLE_GAP + DOUBLE_HEAD_MARGIN
    return Shape().line((tip_x - sign * h, h), (tip_x, 0), (tip_x - sign * h, -h))


def double_right(length=SHAFT):
    t = length / 2
    meet = t - DOUBLE_GAP  # where each shaft meets the head's centreline
    return (
        Shape()
        .line((-t, DOUBLE_GAP), (meet, DOUBLE_GAP))
        .line((-t, -DOUBLE_GAP), (meet, -DOUBLE_GAP))
        + chevron_for_double(t)
    )


def double_both(length=SHAFT):
    t = length / 2
    meet = t - DOUBLE_GAP
    return (
        Shape()
        .line((-meet, DOUBLE_GAP), (meet, DOUBLE_GAP))
        .line((-meet, -DOUBLE_GAP), (meet, -DOUBLE_GAP))
        + chevron_for_double(t)
        + chevron_for_double(-t, -1)
    )


def dashed_right(length=SHAFT, head=HEAD):
    t = length / 2
    # Two short dashes and a final run into the tip. Dash ends are round, so a
    # 50-unit centreline dash shows as 130 units of ink and gaps show as 70.
    s = Shape()
    s.line((-t, 0), (-t + 50, 0))
    s.line((-t + 200, 0), (-t + 250, 0))
    s.line((-t + 400, 0), (t, 0))
    s.line((t - head, head), (t, 0), (t - head, -head))
    return s


def corner_arrow(down, tip_left):
    """U+21B0..21B3: vertical stem that turns into a horizontal arrow."""
    v = 1 if down else -1  # stem starts at the top for down arrows
    sx = 1 if tip_left else -1
    stem_x, turn_y, start_y, tip_x = 170 * sx, -110 * v, 300 * v, -260 * sx
    s = Shape().line((stem_x, start_y), (stem_x, turn_y), (tip_x, turn_y))
    s.line((tip_x + sx * HEAD, turn_y + HEAD), (tip_x, turn_y), (tip_x + sx * HEAD, turn_y - HEAD))
    return s


def hook_arrow(left):
    """U+21A9 / U+21AA: arrow with a hook curling back over the shaft."""
    y0, r = -100, 140
    hx = 140  # where the straight shaft meets the hook
    s = Shape()
    s.line((-300, y0), (hx, y0))
    s.arc(hx, y0 + r, r, -90, 90)
    s.line((hx, y0 + 2 * r), (hx - 60, y0 + 2 * r))
    s.line((-300 + HEAD, y0 + HEAD), (-300, y0), (-300 + HEAD, y0 - HEAD))
    if not left:
        # Mirror by rebuilding: arcs cannot be mirrored with transformed().
        m = Shape()
        m.lines = [([(-x, y) for x, y in pts], c) for pts, c in s.lines]
        m.arc(-hx, y0 + r, r, 90, 270)
        return m
    return s


def circle_arrow(clockwise):
    """U+21BA / U+21BB: open circle whose arrowhead sits at the top.

    The arc ends at 12 o'clock travelling right (clockwise) or left
    (anticlockwise), leaving a 60-degree gap beside the head.
    """
    r = 250
    # A full-size head (arm 212) is nearly as long as the radius, so the inner
    # arm would run into the curve. Circle arrows use a three-quarter head
    # with the same 90-degree opening, pen and caps as every other arrow.
    arm = CIRCLE_HEAD * math.sqrt(2)
    sign = -1 if clockwise else 1  # direction of travel in angle terms
    a_end = 90
    a_start = a_end - sign * 300
    s = Shape().arc(0, 0, r, a_start, a_end)
    tip = (0, r)
    # Bisect between the tangent and the chord back along the arc, so the
    # inner arm clears the curve without pointing at the centre.
    chord_dev = math.degrees(arm / r) / 2
    back = rot((sign * 1.0, 0.0), -sign * chord_dev / 2)
    p1, p2 = rot(back, 45), rot(back, -45)
    s.line(
        (tip[0] + p1[0] * arm, tip[1] + p1[1] * arm),
        tip,
        (tip[0] + p2[0] * arm, tip[1] + p2[1] * arm),
    )
    return s


# ---------------------------------------------------------------- bullets


def filled_circle(r):
    # The same circle a ring of radius r would stroke, with the hole filled.
    return Shape().dot(0, 0, r)


def ring(r):
    return Shape().arc(0, 0, r, 0, 360)


def square(half, filled):
    pts = [(-half, -half), (half, -half), (half, half), (-half, half)]
    return Shape().fill(*pts) if filled else Shape().line(*pts, closed=True)


def diamond(half, filled):
    pts = [(0, -half), (half, 0), (0, half), (-half, 0)]
    return Shape().fill(*pts) if filled else Shape().line(*pts, closed=True)


def triangle_right(h, filled):
    # Equilateral-ish triangle, centred on its bounding box.
    w = h * math.sqrt(3) / 2
    pts = [(-w / 2, -h / 2), (w / 2, 0), (-w / 2, h / 2)]
    return Shape().fill(*pts) if filled else Shape().line(*pts, closed=True)


def check():
    return Shape().line((-190, 10), (-60, -140), (200, 190))


def cross(half=150):
    return Shape().line((-half, -half), (half, half)).line((-half, half), (half, -half))


def chevron(right=True):
    s = 1 if right else -1
    return Shape().line((-s * 90, 180), (s * 90, 0), (-s * 90, -180))


# ---------------------------------------------------------------- glyph table

ARROW = "arrow"
LONG = "long"
BULLET = "bullet"

R = arrow_right()
B = arrow_both()
D = double_right()
DB = double_both()
DS = dashed_right()

GLYPHS = {
    # Arrows U+2190..2199
    0x2190: (R.rotated(180), ARROW),
    0x2191: (R.rotated(90), ARROW),
    0x2192: (R, ARROW),
    0x2193: (R.rotated(-90), ARROW),
    0x2194: (B, ARROW),
    0x2195: (B.rotated(90), ARROW),
    0x2196: (R.rotated(135), ARROW),
    0x2197: (R.rotated(45), ARROW),
    0x2198: (R.rotated(-45), ARROW),
    0x2199: (R.rotated(-135), ARROW),
    # Hook, corner and circle arrows
    0x21A9: (hook_arrow(left=True), ARROW),
    0x21AA: (hook_arrow(left=False), ARROW),
    0x21B0: (corner_arrow(down=False, tip_left=True), ARROW),
    0x21B1: (corner_arrow(down=False, tip_left=False), ARROW),
    0x21B2: (corner_arrow(down=True, tip_left=True), ARROW),
    0x21B3: (corner_arrow(down=True, tip_left=False), ARROW),
    0x21BA: (circle_arrow(clockwise=False), ARROW),
    0x21BB: (circle_arrow(clockwise=True), ARROW),
    # Double arrows U+21D0..21D5
    0x21D0: (D.rotated(180), ARROW),
    0x21D1: (D.rotated(90), ARROW),
    0x21D2: (D, ARROW),
    0x21D3: (D.rotated(-90), ARROW),
    0x21D4: (DB, ARROW),
    0x21D5: (DB.rotated(90), ARROW),
    # Dashed arrows U+21E0..21E3
    0x21E0: (DS.rotated(180), ARROW),
    0x21E1: (DS.rotated(90), ARROW),
    0x21E2: (DS, ARROW),
    0x21E3: (DS.rotated(-90), ARROW),
    # Long arrows U+27F5..27FA
    0x27F5: (arrow_right(LONG_SHAFT).rotated(180), LONG),
    0x27F6: (arrow_right(LONG_SHAFT), LONG),
    0x27F7: (arrow_both(LONG_SHAFT), LONG),
    0x27F8: (double_right(LONG_SHAFT).rotated(180), LONG),
    0x27F9: (double_right(LONG_SHAFT), LONG),
    0x27FA: (double_both(LONG_SHAFT), LONG),
    # Bullets: dots are single pen touches, discs and rings share radii.
    0x00B7: (Shape().dot(0, 0), BULLET),  # middle dot: one touch of the pen
    0x22C5: (Shape().dot(0, 0), BULLET),  # dot operator
    0x2219: (filled_circle(40), BULLET),  # bullet operator
    0x2022: (filled_circle(100), BULLET),  # bullet
    0x25E6: (ring(100), BULLET),  # white bullet
    0x2023: (triangle_right(230, True), BULLET),  # triangular bullet
    0x2043: (Shape().line((-90, 0), (90, 0)), BULLET),  # hyphen bullet
    0x25AA: (square(90, True), BULLET),  # small black square
    0x25AB: (square(90, False), BULLET),  # small white square
    0x25B8: (triangle_right(230, True), BULLET),  # small black right triangle
    0x25B9: (triangle_right(230, False), BULLET),
    0x25C2: (triangle_right(230, True).mirrored_x(), BULLET),
    0x25C3: (triangle_right(230, False).mirrored_x(), BULLET),
    0x25CF: (filled_circle(260), BULLET),  # black circle
    0x25CB: (ring(260), BULLET),  # white circle
    0x25C9: (ring(260) + filled_circle(100), BULLET),  # fisheye
    0x29BF: (ring(260) + filled_circle(60), BULLET),  # circled bullet
    0x25CE: (ring(260) + ring(110), BULLET),  # bullseye
    0x25A0: (square(240, True), BULLET),
    0x25A1: (square(240, False), BULLET),
    0x25C6: (diamond(290, True), BULLET),
    0x25C7: (diamond(290, False), BULLET),
    0x25B6: (triangle_right(520, True), BULLET),
    0x25B7: (triangle_right(520, False), BULLET),
    0x25C0: (triangle_right(520, True).mirrored_x(), BULLET),
    0x25C1: (triangle_right(520, False).mirrored_x(), BULLET),
    0x25B2: (triangle_right(520, True).rotated(90), BULLET),
    0x25B3: (triangle_right(520, False).rotated(90), BULLET),
    0x25BC: (triangle_right(520, True).rotated(-90), BULLET),
    0x25BD: (triangle_right(520, False).rotated(-90), BULLET),
    0x276F: (chevron(True), BULLET),  # heavy right-pointing angle ornament
    0x276E: (chevron(False), BULLET),
    0x2713: (check(), BULLET),
    0x2717: (cross(), BULLET),
    0x2610: (square(240, False), BULLET),  # ballot box
    0x2611: (square(240, False) + Shape().line((-130, 0), (-40, -100), (130, 110)), BULLET),
    0x2612: (square(240, False) + cross(110), BULLET),
}


# ---------------------------------------------------------------- build


def draw_glyph(shape, kind):
    xmin, ymin, xmax, ymax = bounds(shape)
    if kind == ARROW:
        adv = ARROW_ADVANCE
    elif kind == LONG:
        adv = LONG_ARROW_ADVANCE
    else:
        adv = round(xmax - xmin) + 2 * BULLET_SIDEBEARING
    dx = adv / 2 - (xmin + xmax) / 2
    # Bullets and horizontal arrows centre on the axis. Centre everything on
    # its ink box so rotated arrows stay on the same axis as their siblings.
    dy = AXIS - (ymin + ymax) / 2
    return to_outline(shape, dx, dy), adv


def notdef():
    s = Shape().line((-170, -300), (170, -300), (170, 300), (-170, 300), closed=True)
    return to_outline(s, 300, AXIS), 600


def charstring(path, adv):
    pen = T2CharStringPen(adv, None)
    path.draw(pen)
    return pen.getCharString()


def tt_glyph(path):
    # TrueType wants quadratics and clockwise outer contours.
    pen = TTGlyphPen(None)
    path.draw(Cu2QuPen(pen, max_err=0.5, reverse_direction=True))
    return pen.glyph()


def build():
    OUT.mkdir(exist_ok=True)
    order = [".notdef", "space", "uni00A0"]
    cmap = {0x20: "space", 0xA0: "uni00A0"}
    paths = {}
    metrics = {}

    p, adv = notdef()
    paths[".notdef"] = (p, adv)
    for name in ("space", "uni00A0"):
        paths[name] = (pathops.Path(), 300)

    for cp, (shape, kind) in sorted(GLYPHS.items()):
        name = f"uni{cp:04X}"
        order.append(name)
        cmap[cp] = name
        paths[name] = draw_glyph(shape, kind)

    ymin = min(p.bounds[1] for p, _ in paths.values() if p)
    ymax = max(p.bounds[3] for p, _ in paths.values() if p)
    win_asc, win_desc = max(ASC, math.ceil(ymax)), max(-DESC, math.ceil(-ymin))
    for name, (p, adv) in paths.items():
        metrics[name] = (adv, round(p.bounds[0]) if p else 0)

    ps_name = FAMILY.replace(" ", "") + "-Regular"
    otf = OUT / "PenlineSymbols-Regular.otf"
    ttf = OUT / "PenlineSymbols-Regular.ttf"
    for is_ttf, target in ((False, otf), (True, ttf)):
        fb = FontBuilder(UPM, isTTF=is_ttf)
        fb.setupGlyphOrder(order)
        fb.setupCharacterMap(cmap)
        if is_ttf:
            fb.setupGlyf({n: tt_glyph(p) for n, (p, _) in paths.items()})
            # TrueType rasterisers place a glyph by its left side bearing, so
            # it must equal the glyph's own xMin (which counts off-curve points)
            # or the shape shifts sideways.
            glyf = fb.font["glyf"]
            tt_metrics = {}
            for n, (adv, _) in metrics.items():
                g = glyf[n]
                g.recalcBounds(glyf)
                tt_metrics[n] = (adv, g.xMin if g.numberOfContours else 0)
            fb.setupHorizontalMetrics(tt_metrics)
        else:
            charstrings = {n: charstring(p, adv) for n, (p, adv) in paths.items()}
            fb.setupCFF(ps_name, {"FullName": f"{FAMILY} Regular"}, charstrings, {})
            fb.setupHorizontalMetrics(metrics)
        fb.setupHorizontalHeader(ascent=ASC, descent=DESC, lineGap=0)
        fb.setupNameTable(
            {
                "familyName": FAMILY,
                "styleName": "Regular",
                "uniqueFontIdentifier": f"{VERSION};{ps_name}",
                "fullName": f"{FAMILY} Regular",
                "psName": ps_name,
                "version": f"Version {VERSION}",
                "licenseDescription": "Licensed under the SIL Open Font License, Version 1.1",
                "licenseInfoURL": "https://openfontlicense.org",
            }
        )
        fb.setupOS2(
            version=4,
            sTypoAscender=ASC,
            sTypoDescender=DESC,
            sTypoLineGap=0,
            usWinAscent=win_asc,
            usWinDescent=win_desc,
            sxHeight=500,
            sCapHeight=700,
            fsType=0,  # installable embedding: allowed in PDFs and on the web
            fsSelection=0x40 | 0x80,  # REGULAR + USE_TYPO_METRICS
            achVendID="NONE",
            usWeightClass=400,
        )
        fb.setupPost(isFixedPitch=0, underlinePosition=-100, underlineThickness=STROKE)
        fb.font["head"].fontRevision = float(VERSION)
        fb.font["OS/2"].recalcUnicodeRanges(fb.font)
        fb.save(target)

    # Web files come from the TrueType build: Chrome embeds TrueType web fonts
    # in printed PDFs as real fonts, but turns CFF ones into Type 3 glyphs.
    for flavor in ("woff2", "woff"):
        f = TTFont(ttf)
        f.flavor = flavor
        f.save(OUT / f"PenlineSymbols-Regular.{flavor}")
    write_css(sorted(GLYPHS))
    print(f"built {len(order)} glyphs -> {OUT}")


def write_css(cps):
    """penline.css: @font-face limited to this font's characters.

    The unicode-range means the face can sit first in any font stack: the
    browser downloads it only when a page uses one of these characters, and
    uses the text font for everything else.
    """
    ranges, start = [], cps[0]
    for a, b in zip(cps, cps[1:] + [None]):
        if b != a + 1:
            ranges.append(f"U+{start:04X}" if start == a else f"U+{start:04X}-{a:04X}")
            start = b
    css = f"""/* Penline Symbols: arrows and bullets drawn with one round pen. */
@font-face {{
  font-family: "{FAMILY}";
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url("fonts/PenlineSymbols-Regular.woff2") format("woff2"),
       url("fonts/PenlineSymbols-Regular.woff") format("woff"),
       url("fonts/PenlineSymbols-Regular.ttf") format("truetype");
  unicode-range: {", ".join(ranges)};
}}
"""
    (OUT.parent / "penline.css").write_text(css)


if __name__ == "__main__":
    build()
