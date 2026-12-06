"""Turn a line of text into SVG path outlines, so the graphic needs no installed font.

Usage: bash scripts/run.sh outline_text.py <font.ttf|otf> "<text>" --size PX --x X --y BASELINE_Y
           [--fill COLOR] [--letter-spacing PX]

Prints one <path> element. Paste it into the SVG, or call outline() from the generator.
Advance widths only: no kerning or shaping, so use it for labels and short words, and
look at the render.

Provenance: use this only on a font file the provenance gate allows, meaning an open
licence the user has accepted or a font the user owns. In Reference-matched mode never
open the reference's own font file; draw the letters from the generator instead.

Exit 0 and the path on stdout. Exit 2 if the font or a character is missing.
"""
import sys

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont


def outline(font_path, text, size, x, y, letter_spacing=0.0):
    font = TTFont(font_path)
    cmap = font.getBestCmap()
    glyphs = font.getGlyphSet()
    scale = size / font["head"].unitsPerEm
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    cursor = x
    for ch in text:
        if ch not in " " and ord(ch) not in cmap:
            raise KeyError(f"{font_path} has no glyph for {ch!r}")
        name = cmap.get(ord(ch))
        if name is None:
            cursor += size * 0.3 + letter_spacing
            continue
        glyphs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, cursor, y)))
        cursor += glyphs[name].width * scale + letter_spacing
    return pen.getCommands(), cursor - x


def main(argv):
    args = argv[1:]

    def take(name, default=None, cast=float):
        if name in args:
            i = args.index(name)
            v = cast(args[i + 1])
            del args[i:i + 2]
            return v
        return default

    try:
        size, x, y = take("--size"), take("--x"), take("--y")
        fill = take("--fill", "#000", str)
        spacing = take("--letter-spacing", 0.0)
    except (IndexError, ValueError):
        print(__doc__, file=sys.stderr)
        return 2
    if len(args) != 2 or None in (size, x, y):
        print(__doc__, file=sys.stderr)
        return 2
    try:
        d, _ = outline(args[0], args[1], size, x, y, spacing)
    except (OSError, KeyError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    print(f'<path fill="{fill}" d="{d}"/>')
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
