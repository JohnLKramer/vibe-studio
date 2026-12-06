"""Compile a JSON font source into a TTF and a WOFF2.

Usage: bash scripts/run.sh compile_font.py <source.json> <out_dir>

The source format is documented in reference/glyph-model.md. The script
validates the source before building and raises ValueError naming the bad
key. It never guesses a missing value.
"""

import json
import re
import sys
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates

REQUIRED_KEYS = {
    "family": str,
    "style": str,
    "unitsPerEm": int,
    "ascender": int,
    "descender": int,
    "weight": int,
    "italicAngle": (int, float),
    "fsType": int,
    "copyright": str,
    "license": str,
    "version": str,
    "glyphs": dict,
    "kerning": list,
}

GLYPH_KEYS = {"unicode", "advance", "contours"}

# The licence, copyright, embedding permission and version are decisions the
# user makes. They have no default here, so a source that leaves one out fails.
TEXT_KEYS = ("copyright", "license")

# A version is a major number, a dot and exactly three digits, such as "1.000".
# The head table stores it as a fixed-point number, which keeps three decimals.
VERSION_PATTERN = re.compile(r"^[0-9]+\.[0-9]{3}$")

# The OS/2 fsType embedding permission. The low four bits hold one usage value:
# 0 installable, 2 restricted, 4 preview and print, 8 editable. Bit 8 (0x100)
# forbids subsetting and bit 9 (0x200) allows bitmap embedding only. Every other
# bit is reserved and must be 0.
FS_TYPE_USAGE_VALUES = (0, 2, 4, 8)
FS_TYPE_ALLOWED_BITS = 0x000F | 0x0100 | 0x0200

# The OS/2 x-height and cap height are the tops of these letters, as the OpenType spec defines them.
X_HEIGHT_CHAR = 0x78  # x
CAP_HEIGHT_CHAR = 0x48  # H


def _is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _check_type(key: str, value, expected) -> None:
    types = expected if isinstance(expected, tuple) else (expected,)
    if isinstance(value, bool) or not isinstance(value, types):
        names = " or ".join(t.__name__ for t in types)
        raise ValueError(f"source key '{key}' must be {names}, got {value!r}")


def _validate_contours(name: str, contours) -> None:
    where = f"glyphs['{name}'].contours"
    if not isinstance(contours, list):
        raise ValueError(f"{where} must be a list of contours")
    for c_index, contour in enumerate(contours):
        # Fewer than 3 points is a dot or a line: it has no area, so it draws
        # nothing, yet later checks would count the glyph as having an outline.
        if not isinstance(contour, list) or len(contour) < 3:
            raise ValueError(f"{where}[{c_index}] must be a list of at least 3 points, got {contour!r}")
        if not any(isinstance(p, list) and len(p) == 3 and p[2] is True for p in contour):
            # TrueType allows all-off-curve contours, but they are almost always a
            # drawing mistake in a generated glyph. Refuse them.
            raise ValueError(f"{where}[{c_index}] has no on-curve point")
        for p_index, point in enumerate(contour):
            if (
                not isinstance(point, list)
                or len(point) != 3
                or not _is_int(point[0])
                or not _is_int(point[1])
                or not isinstance(point[2], bool)
            ):
                raise ValueError(f"{where}[{c_index}][{p_index}] must be [int x, int y, bool onCurve], got {point!r}")


def validate_source(source) -> None:
    if not isinstance(source, dict):
        raise ValueError("source must be a JSON object")
    for key, expected in REQUIRED_KEYS.items():
        if key not in source:
            raise ValueError(f"source is missing required key '{key}'")
        _check_type(key, source[key], expected)
    unknown = sorted(set(source) - set(REQUIRED_KEYS))
    if unknown:
        raise ValueError(f"source has unknown keys {unknown}")
    if source["unitsPerEm"] < 16 or source["unitsPerEm"] > 16384:
        raise ValueError(f"source key 'unitsPerEm' must be 16..16384, got {source['unitsPerEm']}")
    if source["descender"] > 0:
        raise ValueError(f"source key 'descender' must be zero or negative, got {source['descender']}")
    if not 1 <= source["weight"] <= 1000:
        raise ValueError(f"source key 'weight' must be 1..1000, got {source['weight']}")
    for key in TEXT_KEYS:
        if not source[key].strip():
            raise ValueError(f"source key '{key}' must not be empty; ask the user for it")
    if not VERSION_PATTERN.match(source["version"]):
        raise ValueError(f"source key 'version' must look like \"1.000\", got {source['version']!r}")
    fs_type = source["fsType"]
    if fs_type < 0 or fs_type & ~FS_TYPE_ALLOWED_BITS or fs_type & 0x000F not in FS_TYPE_USAGE_VALUES:
        raise ValueError(f"source key 'fsType' must be 0, 2, 4 or 8, optionally plus 0x100 and 0x200, got {fs_type!r}")

    glyphs = source["glyphs"]
    if ".notdef" not in glyphs:
        raise ValueError(f"source key 'glyphs' has no '.notdef' glyph; glyphs are {sorted(glyphs)}")
    seen_unicodes = {}
    for name, glyph in glyphs.items():
        if not isinstance(glyph, dict):
            raise ValueError(f"glyphs['{name}'] must be an object")
        missing = sorted(GLYPH_KEYS - set(glyph))
        if missing:
            raise ValueError(f"glyphs['{name}'] is missing keys {missing}")
        extra = sorted(set(glyph) - GLYPH_KEYS)
        if extra:
            raise ValueError(f"glyphs['{name}'] has unknown keys {extra}")
        code = glyph["unicode"]
        if code is not None:
            if not _is_int(code) or not 0 <= code <= 0x10FFFF:
                raise ValueError(f"glyphs['{name}'].unicode must be null or a codepoint, got {code!r}")
            if code in seen_unicodes:
                raise ValueError(f"glyphs['{name}'].unicode U+{code:04X} is already used by '{seen_unicodes[code]}'")
            seen_unicodes[code] = name
        if not _is_int(glyph["advance"]) or glyph["advance"] < 0:
            raise ValueError(f"glyphs['{name}'].advance must be a non-negative int, got {glyph['advance']!r}")
        _validate_contours(name, glyph["contours"])

    for index, pair in enumerate(source["kerning"]):
        if not isinstance(pair, list) or len(pair) != 3:
            raise ValueError(f"kerning[{index}] must be [leftName, rightName, value], got {pair!r}")
        left, right, value = pair
        for side in (left, right):
            if side not in glyphs:
                raise ValueError(f"kerning[{index}] names unknown glyph {side!r}")
        if not _is_int(value):
            raise ValueError(f"kerning[{index}] value must be an int, got {value!r}")


def _build_glyph(contours) -> Glyph:
    if not contours:
        return TTGlyphPen(None).glyph()
    coords, flags, end_points = [], [], []
    for contour in contours:
        for x, y, on_curve in contour:
            coords.append((x, y))
            flags.append(1 if on_curve else 0)
        end_points.append(len(coords) - 1)
    glyph = Glyph()
    glyph.numberOfContours = len(contours)
    glyph.coordinates = GlyphCoordinates(coords)
    glyph.flags = bytearray(flags)
    glyph.endPtsOfContours = end_points
    glyph.program = ttProgram.Program()
    glyph.program.fromBytecode(b"")
    return glyph


def _kern_feature(kerning) -> str:
    # A leading backslash makes feaLib read the name as a glyph name even when it
    # matches a feature-file keyword.
    lines = [f"    pos \\{left} \\{right} {value};" for left, right, value in kerning]
    return "feature kern {\n" + "\n".join(lines) + "\n} kern;\n"


def compile_font(src_path: Path, out_dir: Path) -> dict[str, Path]:
    src_path = Path(src_path)
    out_dir = Path(out_dir)
    source = json.loads(src_path.read_text())
    validate_source(source)

    glyphs = source["glyphs"]
    glyph_order = [".notdef"] + [name for name in glyphs if name != ".notdef"]
    family = source["family"]
    style = source["style"]
    ps_name = f"{family.replace(' ', '')}-{style.replace(' ', '')}"
    italic = "italic" in style.lower()
    bold = source["weight"] >= 700

    fb = FontBuilder(source["unitsPerEm"], isTTF=True)
    fb.setupGlyphOrder(glyph_order)
    cmap = {g["unicode"]: name for name, g in glyphs.items() if g["unicode"] is not None}
    fb.setupCharacterMap(cmap)
    fb.setupGlyf({name: _build_glyph(glyphs[name]["contours"]) for name in glyph_order})
    glyf = fb.font["glyf"]
    metrics = {}
    for name in glyph_order:
        glyph = glyf[name]
        lsb = glyph.xMin if glyph.numberOfContours else 0
        metrics[name] = (glyphs[name]["advance"], lsb)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=source["ascender"], descent=source["descender"])
    fb.setupNameTable(
        {
            "familyName": family,
            "styleName": style,
            "uniqueFontIdentifier": ps_name,
            "fullName": f"{family} {style}",
            "psName": ps_name,
            "copyright": source["copyright"],
            # The OpenType spec says name ID 5 starts with "Version <number>".
            "version": f"Version {source['version']}",
            "licenseDescription": source["license"],
        }
    )
    # Some renderers size fallback text and underlines from the OS/2 heights, so
    # they are set from the outlines a reader sees rather than left at 0. The
    # source has no key for them: a second copy of the value could disagree with
    # the drawing. A family without an x or H (symbols only) keeps 0.
    glyph_set = fb.font.getGlyphSet()

    def top_of(char: int) -> int:
        if char not in cmap:
            return 0
        pen = BoundsPen(glyph_set)
        glyph_set[cmap[char]].draw(pen)
        return round(pen.bounds[3]) if pen.bounds else 0

    fs_selection = (0x01 if italic else 0) | (0x20 if bold else 0)
    if not fs_selection:
        fs_selection = 0x40  # REGULAR
    fb.setupOS2(
        version=4,
        usWeightClass=source["weight"],
        fsType=source["fsType"],
        fsSelection=fs_selection | 0x80,  # USE_TYPO_METRICS
        sTypoAscender=source["ascender"],
        sTypoDescender=source["descender"],
        sTypoLineGap=0,
        usWinAscent=source["ascender"],
        usWinDescent=-source["descender"],
        sxHeight=top_of(X_HEIGHT_CHAR),
        sCapHeight=top_of(CAP_HEIGHT_CHAR),
    )
    fb.setupPost(italicAngle=source["italicAngle"])
    fb.font["head"].macStyle = (0x01 if bold else 0) | (0x02 if italic else 0)
    fb.font["head"].fontRevision = float(source["version"])
    if source["kerning"]:
        fb.addOpenTypeFeatures(_kern_feature(source["kerning"]))

    out_dir.mkdir(parents=True, exist_ok=True)
    ttf_path = out_dir / f"{ps_name}.ttf"
    woff2_path = out_dir / f"{ps_name}.woff2"
    fb.save(str(ttf_path))

    woff2 = TTFont(str(ttf_path))
    woff2.flavor = "woff2"
    woff2.save(str(woff2_path))
    return {"ttf": ttf_path, "woff2": woff2_path}


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: compile_font.py <source.json> <out_dir>", file=sys.stderr)
        return 2
    outputs = compile_font(Path(argv[0]), Path(argv[1]))
    for kind, path in outputs.items():
        print(f"{kind}: {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
