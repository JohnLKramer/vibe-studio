"""Build the "Weather Ten" icon font: ten weather symbols.

Outputs (in ./dist):
  WeatherTen.otf    CFF outlines, for print / desktop install
  WeatherTen.ttf    TrueType outlines, for desktop and as the web source
  WeatherTen.woff2  web
  WeatherTen.woff   web (older browsers)

Glyphs are drawn from geometric primitives on a 1000-unit em, merged with
skia-pathops so every glyph is a clean, overlap-free outline.
"""

import math
from pathlib import Path

import pathops
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

FAMILY = "Weather Ten"
PS_NAME = "WeatherTen-Regular"
VERSION = "1.000"
UPM = 1000
ASCENT, DESCENT = 800, -200  # icons sit in the box y -200..800, centred on y=300
ADVANCE = 1000
STROKE = 70
K = 0.5522847498  # cubic circle constant

OUT = Path(__file__).parent / "dist"


# ---------------------------------------------------------------- primitives

def circle(cx, cy, r):
    p = pathops.Path()
    k = r * K
    p.moveTo(cx + r, cy)
    p.cubicTo(cx + r, cy + k, cx + k, cy + r, cx, cy + r)
    p.cubicTo(cx - k, cy + r, cx - r, cy + k, cx - r, cy)
    p.cubicTo(cx - r, cy - k, cx - k, cy - r, cx, cy - r)
    p.cubicTo(cx + k, cy - r, cx + r, cy - k, cx + r, cy)
    p.close()
    return p


def rounded_rect(x0, y0, x1, y1, r):
    p = pathops.Path()
    k = r * K
    p.moveTo(x0 + r, y0)
    p.lineTo(x1 - r, y0)
    p.cubicTo(x1 - r + k, y0, x1, y0 + r - k, x1, y0 + r)
    p.lineTo(x1, y1 - r)
    p.cubicTo(x1, y1 - r + k, x1 - r + k, y1, x1 - r, y1)
    p.lineTo(x0 + r, y1)
    p.cubicTo(x0 + r - k, y1, x0, y1 - r + k, x0, y1 - r)
    p.lineTo(x0, y0 + r)
    p.cubicTo(x0, y0 + r - k, x0 + r - k, y0, x0 + r, y0)
    p.close()
    return p


def polygon(points):
    p = pathops.Path()
    p.moveTo(*points[0])
    for pt in points[1:]:
        p.lineTo(*pt)
    p.close()
    return p


def stroke(build, width=STROKE):
    """Stroke an open centre-line path with round caps and joins."""
    p = pathops.Path()
    build(p)
    p.stroke(width, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
    p.convertConicsToQuads()
    return p


def line(x0, y0, x1, y1, width=STROKE):
    def b(p):
        p.moveTo(x0, y0)
        p.lineTo(x1, y1)
    return stroke(b, width)


def union(*paths):
    result = pathops.Path()
    pathops.union(paths, result.getPen())
    return result


def diff(a, b):
    result = pathops.Path()
    pathops.difference([a], [b], result.getPen())
    return result


def grow(path, amount):
    """Outline dilated by `amount` units (used to cut clear gaps)."""
    s = pathops.Path()
    path.draw(s.getPen())
    s.stroke(amount * 2, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
    s.convertConicsToQuads()
    return union(path, s)


def arc_points(cx, cy, r, a0, a1, step=90):
    """Cubic segments approximating an arc from angle a0 to a1 (degrees)."""
    segs = []
    n = max(1, math.ceil(abs(a1 - a0) / step))
    da = (a1 - a0) / n
    for i in range(n):
        t0 = math.radians(a0 + i * da)
        t1 = math.radians(a0 + (i + 1) * da)
        h = 4 / 3 * math.tan((t1 - t0) / 4) * r
        p1 = (cx + r * math.cos(t0) - h * math.sin(t0), cy + r * math.sin(t0) + h * math.cos(t0))
        p2 = (cx + r * math.cos(t1) + h * math.sin(t1), cy + r * math.sin(t1) - h * math.cos(t1))
        p3 = (cx + r * math.cos(t1), cy + r * math.sin(t1))
        segs.append((p1, p2, p3))
    return segs


# ---------------------------------------------------------------- motifs

def cloud(cx, by, s=1.0):
    """Cloud silhouette; (cx, by) is its bottom centre. 700s wide, 520s tall."""
    return union(
        rounded_rect(cx - 350 * s, by, cx + 350 * s, by + 290 * s, 145 * s),
        circle(cx + 10 * s, by + 310 * s, 210 * s),
        circle(cx - 170 * s, by + 260 * s, 140 * s),
    )


def sun(cx, cy, r, ray_in, ray_out, width=STROKE, avoid=None):
    """Disc with eight rays. Rays touching `avoid` are left out whole, so a
    cloud in front never leaves clipped stubs of rays behind."""
    parts = [circle(cx, cy, r)]
    for i in range(8):
        a = math.radians(i * 45)
        c, s = math.cos(a), math.sin(a)
        ray = line(cx + ray_in * c, cy + ray_in * s, cx + ray_out * c, cy + ray_out * s, width)
        if avoid is not None:
            hit = pathops.Path()
            pathops.intersection([ray], [avoid], hit.getPen())
            if len(hit):
                continue
        parts.append(ray)
    return union(*parts)


def rain_line(x, top, bottom, slant=50):
    return line(x, top, x - slant, bottom)


# ---------------------------------------------------------------- glyphs

def g_sun():
    return sun(500, 300, 175, 265, 390)


def g_moon():
    return diff(circle(470, 300, 330), circle(640, 430, 280))


def g_partly_cloudy():
    cl = cloud(560, 0, 0.84)
    gap = grow(cl, 55)
    sn = sun(365, 460, 130, 195, 280, 60, avoid=gap)
    return union(diff(sn, gap), cl)


def g_cloudy():
    return cloud(500, 0, 1.15)


def g_rain():
    return union(
        cloud(500, 210, 0.92),
        rain_line(345, 125, -75),
        rain_line(525, 125, -75),
        rain_line(705, 125, -75),
    )


def g_thunderstorm():
    bolt = polygon([(545, 155), (400, 5), (495, 5), (445, -170),
                    (630, 60), (530, 60), (610, 155)])
    return union(
        cloud(500, 210, 0.92),
        bolt,
        rain_line(310, 125, -45),
        rain_line(765, 125, -45),
    )


def g_snow():
    cx, cy, arm = 500, 300, 400
    width = 62
    parts = []
    for i in range(6):
        a = math.radians(90 + i * 60)
        ca, sa = math.cos(a), math.sin(a)
        parts.append(line(cx, cy, cx + arm * ca, cy + arm * sa, width))
        # V-shaped branches two thirds of the way out
        bx, by = cx + 0.6 * arm * ca, cy + 0.6 * arm * sa
        for d in (-45, 45):
            b = a + math.radians(d)
            parts.append(line(bx, by, bx + 135 * math.cos(b), by + 135 * math.sin(b), width))
    return union(*parts)


def g_sleet():
    return union(
        cloud(500, 210, 0.92),
        asterisk(325, 25, 80, 48),
        rain_line(545, 125, -75),
        asterisk(735, 25, 80, 48),
    )


def asterisk(cx, cy, r, width):
    """Small six-armed snow star."""
    arms = []
    for i in range(3):
        a = math.radians(90 + i * 60)
        dx, dy = r * math.cos(a), r * math.sin(a)
        arms.append(line(cx - dx, cy - dy, cx + dx, cy + dy, width))
    return union(*arms)


def g_fog():
    return union(
        cloud(500, 305, 0.78),
        line(165, 200, 835, 200),
        line(255, 55, 905, 55),
        line(115, -90, 665, -90),
    )


def g_wind():
    def top(p):  # line curling upward at its right end
        p.moveTo(95, 390)
        p.lineTo(640, 390)
        for seg in arc_points(640, 495, 105, -90, 150):
            p.cubicTo(*seg[0], *seg[1], *seg[2])

    def mid(p):  # longer line curling downward
        p.moveTo(95, 225)
        p.lineTo(790, 225)
        for seg in arc_points(790, 120, 105, 90, -150):
            p.cubicTo(*seg[0], *seg[1], *seg[2])

    return union(stroke(top), stroke(mid), line(175, 60, 560, 60))


# name, builder, standard Unicode code point (or None), PUA code point
GLYPHS = [
    ("sun",           g_sun,           0x2600,  0xE000),  # BLACK SUN WITH RAYS
    ("moon",          g_moon,          0x1F319, 0xE001),  # CRESCENT MOON
    ("partly_cloudy", g_partly_cloudy, 0x26C5,  0xE002),  # SUN BEHIND CLOUD
    ("cloudy",        g_cloudy,        0x2601,  0xE003),  # CLOUD
    ("rain",          g_rain,          0x1F327, 0xE004),  # CLOUD WITH RAIN
    ("thunderstorm",  g_thunderstorm,  0x26C8,  0xE005),  # THUNDER CLOUD AND RAIN
    ("snow",          g_snow,          0x2744,  0xE006),  # SNOWFLAKE
    ("sleet",         g_sleet,         None,    0xE007),
    ("fog",           g_fog,           0x1F32B, 0xE008),  # FOG
    ("wind",          g_wind,          None,    0xE009),
]


def notdef():
    return diff(rounded_rect(150, -100, 850, 700, 0), rounded_rect(220, -30, 780, 630, 0))


# ---------------------------------------------------------------- build

def outlines():
    shapes = {".notdef": notdef(), "space": pathops.Path()}
    for name, fn, _, _ in GLYPHS:
        p = fn()
        p.simplify(fix_winding=True, clockwise=False)  # PostScript direction
        shapes[name] = p
    return shapes


def cmap():
    m = {0x20: "space"}
    for name, _, uni, pua in GLYPHS:
        m[pua] = name
        if uni is not None:
            m[uni] = name
    return m


def base_font(cff):
    shapes = outlines()
    order = list(shapes)
    fb = FontBuilder(UPM, isTTF=not cff)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap())

    if cff:
        charstrings = {}
        for name, p in shapes.items():
            pen = T2CharStringPen(ADVANCE, None)
            p.draw(pen)
            charstrings[name] = pen.getCharString()
        fb.setupCFF(PS_NAME, {"FullName": f"{FAMILY} Regular"}, charstrings, {})
    else:
        glyphs = {}
        for name, p in shapes.items():
            pen = TTGlyphPen(None)
            p.draw(ReverseContourPen(Cu2QuPen(pen, max_err=1.0, reverse_direction=False)))
            glyphs[name] = pen.glyph()
        fb.setupGlyf(glyphs)

    metrics = {}
    for name, p in shapes.items():
        xmin = p.bounds[0] if len(p) else 0
        metrics[name] = (ADVANCE, round(xmin))
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=ASCENT, descent=DESCENT)
    fb.setupNameTable({
        "familyName": FAMILY,
        "styleName": "Regular",
        "uniqueFontIdentifier": f"{PS_NAME};{VERSION}",
        "fullName": f"{FAMILY} Regular",
        "psName": PS_NAME,
        "version": f"Version {VERSION}",
        "description": "Ten weather symbols: sun, moon, partly cloudy, cloudy, rain, "
                       "thunderstorm, snow, sleet, fog, wind.",
    })
    fb.setupOS2(
        sTypoAscender=ASCENT, sTypoDescender=DESCENT, sTypoLineGap=0,
        usWinAscent=ASCENT, usWinDescent=-DESCENT,
        sxHeight=500, sCapHeight=700,
        version=4,
        fsType=0,  # installable embedding: allowed in PDFs and print workflows
        achVendID="NONE",
        fsSelection=0x40 | 0x80,  # REGULAR | USE_TYPO_METRICS
        ulUnicodeRange1=0, ulCodePageRange1=1,
    )
    fb.setupPost(keepGlyphNames=True)
    font = fb.font
    font["head"].fontRevision = float(VERSION)
    return font


def main():
    OUT.mkdir(exist_ok=True)
    otf = base_font(cff=True)
    otf.save(OUT / "WeatherTen.otf")
    ttf = base_font(cff=False)
    ttf.save(OUT / "WeatherTen.ttf")
    for flavor in ("woff2", "woff"):
        f = TTFont(OUT / "WeatherTen.ttf")
        f.flavor = flavor
        f.save(OUT / f"WeatherTen.{flavor}")
    for f in sorted(OUT.iterdir()):
        print(f"{f.name:20s} {f.stat().st_size:7d} bytes")


if __name__ == "__main__":
    main()
