"""Build the font family: OTF (CFF) + TTF + WOFF2 for Regular and Italic."""
import math
import os
import sys

from fontTools.fontBuilder import FontBuilder
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
import pathops

import parts
from engine import union

FAMILY = "Halden Text"
PS_FAMILY = "HaldenText"
VERSION = "1.000"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "fonts")
ITALIC_ANGLE = 9.0


def collect(style):
    import roman_lc
    import italic_lc
    import caps
    import figures
    import punct
    glyphs = {}
    lc = roman_lc.G if style == "Regular" else italic_lc.G
    for src in (lc, caps.G, figures.G, punct.G):
        glyphs.update(src)
    return glyphs


ITALIC_CAP_SCALE = 0.93   # italic capitals are slightly condensed to sit with the narrower lowercase


def outline(fn, slant, sx=1.0):
    shapes = fn()
    path = union(shapes)
    if slant:
        t = math.tan(math.radians(ITALIC_ANGLE))
        sk = pathops.Path()
        path.draw(TransformPen(sk.getPen(), (sx, 0, t, 1, -t * parts.XH / 2, 0)))
        sk.simplify(fix_winding=True)
        path = sk
    return path


def build(style):
    slant = style == "Italic"
    glyphs = collect(style)
    import composites
    order = [".notdef", "space", "nbspace"] + [n for n in glyphs]
    comp = composites.make()

    paths, metrics, cmap = {}, {}, {}
    for name, (code, fn, lsb, rsb) in glyphs.items():
        if fn is None:
            continue
        import caps
        p = outline(fn, slant, ITALIC_CAP_SCALE if name in caps.G else 1.0)
        x0, y0, x1, y1 = p.bounds
        if lsb is None:   # tabular figure: centre on a fixed advance
            lsb = (520 - (x1 - x0)) / 2
            rsb = 520 - (x1 - x0) - lsb
        shifted = pathops.Path()
        p.draw(TransformPen(shifted.getPen(), (1, 0, 0, 1, lsb - x0, 0)))
        paths[name] = shifted
        metrics[name] = (round(lsb + (x1 - x0) + rsb), round(lsb))
        if code is not None:
            cmap[ord(code) if isinstance(code, str) else code] = name

    # composites (accented letters) are flattened into outlines
    tan = math.tan(math.radians(ITALIC_ANGLE)) if slant else 0.0
    for name, (code, base, accent) in comp.items():
        adv = metrics[base][0]
        bx0, by0, bx1, by1 = paths[base].bounds
        ax0, ay0, ax1, ay1 = paths[accent].bounds
        dy = 0 if accent == "cedilla" or base.islower() or base == "dotlessi" else parts.CAP - parts.XH + 20
        # horizontal centre of the base letter measured at half x-height
        c_mid = (bx0 + bx1) / 2 - tan * ((by0 + by1) / 2 - parts.XH / 2)
        if base in ("a", "u", "d", "q", "y", "r"):
            c_mid -= 10   # these have their weight/spur on the right
        a_y = (ay0 + ay1) / 2 + dy
        dx = c_mid + tan * (a_y - parts.XH / 2) - (ax0 + ax1) / 2
        p = pathops.Path()
        pen = p.getPen()
        paths[base].draw(pen)
        paths[accent].draw(TransformPen(pen, (1, 0, 0, 1, dx, dy)))
        p.simplify(fix_winding=True)
        paths[name] = p
        metrics[name] = (adv, round(p.bounds[0]))
        cmap[code] = name
        order.append(name)

    # .notdef: an empty rectangle
    nd = pathops.Path()
    pen = nd.getPen()
    pen.moveTo((50, 0)); pen.lineTo((450, 0)); pen.lineTo((450, 650)); pen.lineTo((50, 650)); pen.closePath()
    pen.moveTo((100, 50)); pen.lineTo((100, 600)); pen.lineTo((400, 600)); pen.lineTo((400, 50)); pen.closePath()
    nd.simplify(fix_winding=True)
    paths[".notdef"] = nd
    metrics[".notdef"] = (500, 50)
    sp = 236
    for nm in ("space", "nbspace"):
        paths[nm] = pathops.Path()
        metrics[nm] = (sp, 0)
    cmap[0x20] = "space"
    cmap[0xA0] = "nbspace"

    kern_fea = __import__("kerning").fea(set(order), style)
    os.makedirs(OUT, exist_ok=True)
    stem = f"{PS_FAMILY}-{style}"
    for flavor in ("otf", "ttf"):
        fb = FontBuilder(parts.UPM, isTTF=(flavor == "ttf"))
        fb.setupGlyphOrder(order)
        fb.setupCharacterMap(cmap)
        hm = {}
        if flavor == "otf":
            cs = {}
            for n in order:
                pen = T2CharStringPen(metrics[n][0], None)
                paths[n].draw(pen)
                cs[n] = pen.getCharString()
            fb.setupCFF(f"{PS_FAMILY}-{style}", {"FullName": f"{FAMILY} {style}"}, cs, {})
            for n in order:
                b = paths[n].bounds if paths[n].points else (0, 0, 0, 0)
                hm[n] = (metrics[n][0], round(b[0]))
        else:
            gl = {}
            for n in order:
                pen = TTGlyphPen(None)
                paths[n].draw(ReverseContourPen(Cu2QuPen(pen, 0.8, reverse_direction=False)))
                gl[n] = pen.glyph()
            fb.setupGlyf(gl)
            glyf = fb.font["glyf"]
            for n in order:
                gg = glyf[n]
                gg.recalcBounds(glyf)
                hm[n] = (metrics[n][0], gg.xMin if gg.numberOfContours else 0)
        fb.setupHorizontalMetrics(hm)
        asc, desc = 900, -260
        fb.setupHorizontalHeader(ascent=asc, descent=desc, lineGap=0)
        sub = style
        fb.setupNameTable({
            "familyName": FAMILY,
            "styleName": sub,
            "uniqueFontIdentifier": f"{VERSION};{PS_FAMILY}-{style}",
            "fullName": f"{FAMILY} {style}",
            "psName": f"{PS_FAMILY}-{style}",
            "version": f"Version {VERSION}",
            "copyright": "Copyright 2026 the Halden Text project authors",
            "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
            "licenseInfoURL": "https://openfontlicense.org",
            "typographicFamily": FAMILY,
            "typographicSubfamily": sub,
        })
        fs = (0x01 if slant else 0x40) | 0x80   # ITALIC or REGULAR, USE_TYPO_METRICS
        fb.setupOS2(
            version=4, usWeightClass=400, usWidthClass=5, fsType=0,
            sTypoAscender=760, sTypoDescender=-240, sTypoLineGap=200,
            usWinAscent=asc, usWinDescent=-desc,
            sxHeight=parts.XH, sCapHeight=parts.CAP, fsSelection=fs,
            achVendID="NONE", ulUnicodeRange1=0b11,  # Basic Latin + Latin-1
            ulCodePageRange1=1, usDefaultChar=0, usBreakChar=32,
        )
        fb.setupPost(italicAngle=-ITALIC_ANGLE if slant else 0,
                     underlinePosition=-120, underlineThickness=40)
        if flavor == "ttf":
            fb.setupDummyDSIG() if False else None
        fb.font["head"].macStyle = 0x02 if slant else 0
        if slant:
            fb.font["hhea"].caretSlopeRise = 1000
            fb.font["hhea"].caretSlopeRun = round(1000 * math.tan(math.radians(ITALIC_ANGLE)))
        addOpenTypeFeaturesFromString(fb.font, kern_fea)
        path = os.path.join(OUT, f"{stem}.{flavor}")
        fb.save(path)
        if flavor == "ttf":
            f = TTFont(path)
            f.flavor = "woff2"
            f.save(os.path.join(OUT, f"{stem}.woff2"))
    print("built", stem, len(order), "glyphs")


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    for st in (sys.argv[1:] or ["Regular", "Italic"]):
        build(st)
