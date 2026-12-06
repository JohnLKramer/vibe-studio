"""Write an HTML specimen page for Chrome to render, one section per font style.

Usage: bash scripts/run.sh make_specimen.py <kind> <family> <out.html> <items.json> <font.woff2> [more.woff2 ...]

<kind> is one of:
  text          each item at 12, 16 and 48 px
  pairs         a kerning-pair sheet: each item (such as "AV") shown large,
                with the font's kerning on, and again with kerning off for comparison
  symbols-grid  each character of the items in its own cell, labelled with its codepoint
<items.json> is a JSON list of strings, so Private Use Area characters can be passed.

The page loads each font through @font-face by a path relative to out.html, so it
works when opened from where it was written. Render it with shoot.sh. Kerning and
shaping depend on the renderer, so specimens are always rendered in Chrome.

Prints the path of the page it wrote. Exits 2 when it cannot run.
"""

import html
import json
import os
import sys
import traceback
import urllib.parse
from pathlib import Path
from typing import Literal

from fontTools.ttLib import TTFont

KINDS = ("text", "pairs", "symbols-grid")
TEXT_SIZES_PX = (12, 16, 48)
PAIR_SIZE_PX = 96
SYMBOL_SIZE_PX = 64

# fsSelection bit 0 marks an italic face.
FS_SELECTION_ITALIC = 1


def _style_of(woff2: Path) -> tuple[int, str]:
    """The CSS font-weight and font-style a face should be declared with, read from the font.

    The style is italic when the OS/2 fsSelection italic bit is set or the post
    table's italicAngle is not zero. verify_browser.py uses the same rule; change
    both together. (The scripts run with python -I, which leaves this folder off
    the import path, so they cannot share one module.)
    """
    font = TTFont(str(woff2))
    os2 = font["OS/2"]
    italic = bool(os2.fsSelection & FS_SELECTION_ITALIC) or font["post"].italicAngle != 0
    return os2.usWeightClass, "italic" if italic else "normal"


def _css_family(family: str) -> str:
    if '"' in family or "\\" in family or "\n" in family:
        raise ValueError(f"family name must not contain quotes, backslashes or newlines: {family!r}")
    return f'"{family}"'


def _text_section(items: list[str]) -> str:
    rows = []
    for item in items:
        for size in TEXT_SIZES_PX:
            rows.append(
                f'<p class="label">{size}px</p><p class="sample" style="font-size: {size}px">{html.escape(item)}</p>'
            )
    return "\n".join(rows)


def _pairs_section(items: list[str]) -> str:
    cells = []
    for item in items:
        text = html.escape(item)
        cells.append(
            f'<div class="pair"><span class="kern-on">{text}</span><span class="kern-off">{text}</span>'
            f'<span class="label">{text}: kerning on, then off</span></div>'
        )
    return '<div class="pairs">' + "\n".join(cells) + "</div>"


def _grid_section(items: list[str]) -> str:
    cells = []
    for char in "".join(items):
        cells.append(
            f'<div class="cell"><span class="glyph">{html.escape(char)}</span>'
            f'<span class="label">U+{ord(char):04X}</span></div>'
        )
    return '<div class="grid">' + "\n".join(cells) + "</div>"


SECTIONS = {"text": _text_section, "pairs": _pairs_section, "symbols-grid": _grid_section}


def make_specimen(
    woff2s: list[Path],
    family: str,
    kind: Literal["text", "pairs", "symbols-grid"],
    out_html: Path,
    items: list[str],
) -> Path:
    if kind not in KINDS:
        raise ValueError(f"unknown specimen kind {kind!r}; use one of {', '.join(KINDS)}")
    if not woff2s:
        raise ValueError("at least one WOFF2 file is needed")
    if not items or not all(isinstance(item, str) and item for item in items):
        raise ValueError(f"items must be a non-empty list of non-empty strings, got {items!r}")
    out_html = Path(out_html).resolve()
    out_html.parent.mkdir(parents=True, exist_ok=True)

    faces, sections = [], []
    for woff2 in map(Path, woff2s):
        if not woff2.is_file():
            raise FileNotFoundError(f"font file not found: {woff2}")
        weight, style = _style_of(woff2)
        # A relative URL keeps the page working wherever the folder pair is opened from.
        url = urllib.parse.quote(Path(os.path.relpath(woff2.resolve(), out_html.parent)).as_posix())
        faces.append(
            f'@font-face {{ font-family: {_css_family(family)}; src: url("{url}") format("woff2"); '
            f"font-weight: {weight}; font-style: {style}; font-display: block; }}"
        )
        sections.append(
            f'<section style="font-weight: {weight}; font-style: {style}">'
            f"<h2>{html.escape(family)} {weight} {style} ({html.escape(woff2.name)})</h2>"
            f"{SECTIONS[kind](items)}</section>"
        )

    page = f"""<!doctype html>
<html><head><meta charset="utf-8"><title>{html.escape(family)} {kind} specimen</title>
<style>
{chr(10).join(faces)}
body {{ margin: 24px; background: #fff; color: #000; }}
h2, .label {{ font-family: sans-serif; font-weight: normal; font-style: normal; font-size: 12px; color: #666; }}
section {{ font-family: {_css_family(family)}; margin-bottom: 32px; }}
.sample {{ margin: 0 0 12px; white-space: pre-wrap; }}
.label {{ margin: 0; }}
.pairs {{ display: flex; flex-wrap: wrap; gap: 24px; }}
.pair {{ display: flex; flex-direction: column; align-items: flex-start; }}
.kern-on, .kern-off {{ font-size: {PAIR_SIZE_PX}px; line-height: 1.1; white-space: pre; }}
.kern-on {{ font-kerning: normal; font-feature-settings: "kern" 1; }}
.kern-off {{ font-kerning: none; font-feature-settings: "kern" 0; color: #999; }}
.grid {{ display: flex; flex-wrap: wrap; gap: 8px; }}
.cell {{ display: flex; flex-direction: column; align-items: center; width: 96px; padding: 8px; border: 1px solid #ccc; }}
.glyph {{ font-size: {SYMBOL_SIZE_PX}px; line-height: 1.2; }}
</style></head>
<body>
{chr(10).join(sections)}
</body></html>
"""
    out_html.write_text(page, encoding="utf-8")
    return out_html


def main(argv: list[str]) -> int:
    if len(argv) < 5:
        print(
            "usage: make_specimen.py <kind> <family> <out.html> <items.json> <font.woff2> [more.woff2 ...]",
            file=sys.stderr,
        )
        return 2
    kind, family, out_html, items_path, *woff2s = argv
    try:
        items = json.loads(Path(items_path).read_text(encoding="utf-8"))
        page = make_specimen([Path(p) for p in woff2s], family, kind, Path(out_html), items)
    except Exception:  # noqa: BLE001
        traceback.print_exc()
        print(f"ERROR: make_specimen.py could not write {out_html}", file=sys.stderr)
        return 2
    print(page)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
