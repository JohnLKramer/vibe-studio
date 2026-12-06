"""Contents checks for a compiled font, compared against the requirements in SPEC.md.

Usage: bash scripts/run.sh verify_contents.py <font.ttf> <requirements.json>

The requirements file is one JSON object with exactly these keys:
  codepoints  list of int     every character the font must map
  unitsPerEm  int
  ascender    int
  descender   int             zero or negative
  xHeight     int or null     null for a symbols-only family
  capHeight   int or null     null for a symbols-only family
  emptyOk     list of str     glyph names allowed to have no outline, such as "space"
  symbolBox   [xMin, yMin, xMax, yMax] or null   null for an alphabetic family

It may also have these optional keys. When a key is absent, its check is not run
and not reported.
  uniformAdvance  bool    true when every glyph must have the same advance width;
                          .notdef and the names in emptyOk are not compared.
                          false (proportional widths) runs no check.
  verticalAlign   {"axis": int, "tolerance": int}
                          every glyph with an outline, except .notdef, must have
                          its bounding-box vertical centre within tolerance units
                          of the axis

Prints the check list as JSON. Exits 0 when no check fails, 1 when any check
fails, and 2 when it cannot run (missing file, malformed requirements).
"""

import json
import sys
import traceback
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

REQ_KEYS = ["codepoints", "unitsPerEm", "ascender", "descender", "xHeight", "capHeight", "emptyOk", "symbolBox"]
OPTIONAL_KEYS = ["uniformAdvance", "verticalAlign"]
VERTICAL_ALIGN_KEYS = {"axis", "tolerance"}

# x-height and cap height are measured from the flat top of these letters.
X_HEIGHT_CHAR = 0x78  # x
CAP_HEIGHT_CHAR = 0x48  # H


def _is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def validate_req(req) -> None:
    if not isinstance(req, dict):
        raise ValueError("requirements must be a JSON object")
    missing = [key for key in REQ_KEYS if key not in req]
    if missing:
        raise ValueError(f"requirements are missing keys {missing}")
    unknown = sorted(set(req) - set(REQ_KEYS) - set(OPTIONAL_KEYS))
    if unknown:
        raise ValueError(f"requirements have unknown keys {unknown}")
    codepoints = req["codepoints"]
    if not isinstance(codepoints, list) or not all(_is_int(c) and 0 <= c <= 0x10FFFF for c in codepoints):
        raise ValueError(f"requirement 'codepoints' must be a list of codepoints, got {codepoints!r}")
    for key in ("unitsPerEm", "ascender", "descender"):
        if not _is_int(req[key]):
            raise ValueError(f"requirement '{key}' must be an int, got {req[key]!r}")
    for key in ("xHeight", "capHeight"):
        if req[key] is not None and not _is_int(req[key]):
            raise ValueError(f"requirement '{key}' must be an int or null, got {req[key]!r}")
    empty_ok = req["emptyOk"]
    if not isinstance(empty_ok, list) or not all(isinstance(n, str) for n in empty_ok):
        raise ValueError(f"requirement 'emptyOk' must be a list of glyph names, got {empty_ok!r}")
    box = req["symbolBox"]
    if box is not None:
        if not isinstance(box, list) or len(box) != 4 or not all(_is_int(v) for v in box):
            raise ValueError(f"requirement 'symbolBox' must be null or [xMin, yMin, xMax, yMax] ints, got {box!r}")
        if box[0] >= box[2] or box[1] >= box[3]:
            raise ValueError(f"requirement 'symbolBox' must have xMin < xMax and yMin < yMax, got {box!r}")
    if "uniformAdvance" in req and not isinstance(req["uniformAdvance"], bool):
        raise ValueError(f"requirement 'uniformAdvance' must be true or false, got {req['uniformAdvance']!r}")
    if "verticalAlign" in req:
        align = req["verticalAlign"]
        if (
            not isinstance(align, dict)
            or set(align) != VERTICAL_ALIGN_KEYS
            or not _is_int(align["axis"])
            or not _is_int(align["tolerance"])
            or align["tolerance"] < 0
        ):
            raise ValueError(
                f'requirement \'verticalAlign\' must be {{"axis": int, "tolerance": int of 0 or more}}, got {align!r}'
            )


def _check(check_id: str, tier: int, expected: str, actual: str, status: str) -> dict:
    return {
        "id": check_id,
        "category": "contents",
        "tier": tier,
        "expected": expected,
        "actual": actual,
        "status": status,
    }


def _pass_fail(passed: bool) -> str:
    return "PASS" if passed else "FAIL"


def _bounds(glyph_set, name: str):
    # BoundsPen measures the true outline, including curve extremes, and follows
    # composite glyphs into their components. None means the glyph has no outline.
    pen = BoundsPen(glyph_set)
    glyph_set[name].draw(pen)
    return pen.bounds


def _cmap_coverage(cmap: dict, req: dict) -> dict:
    missing = sorted(set(req["codepoints"]) - set(cmap))
    expected = f"cmap maps all {len(set(req['codepoints']))} required codepoints"
    if missing:
        actual = "missing " + ", ".join(f"U+{c:04X}" for c in missing)
    else:
        actual = "all required codepoints mapped"
    return _check("cmap-coverage", 4, expected, actual, _pass_fail(not missing))


def _no_empty_glyphs(font: TTFont, glyph_set, req: dict) -> dict:
    allowed = set(req["emptyOk"])
    empty = [n for n in font.getGlyphOrder() if n not in allowed and _bounds(glyph_set, n) is None]
    expected = f"every glyph has an outline except {sorted(allowed)}"
    actual = f"empty glyphs: {empty}" if empty else "no unexpected empty glyphs"
    return _check("no-empty-glyphs", 4, expected, actual, _pass_fail(not empty))


def _measured_top(cmap: dict, glyph_set, char: int):
    name = cmap.get(char)
    if name is None:
        return f"no glyph for U+{char:04X} to measure"
    bounds = _bounds(glyph_set, name)
    if bounds is None:
        return f"glyph {name!r} for U+{char:04X} is empty"
    return bounds[3]


def _metrics_match(font: TTFont, cmap: dict, glyph_set, req: dict) -> dict:
    found = {
        "unitsPerEm": font["head"].unitsPerEm,
        "ascender (hhea)": font["hhea"].ascent,
        "descender (hhea)": font["hhea"].descent,
    }
    wanted = {
        "unitsPerEm": req["unitsPerEm"],
        "ascender (hhea)": req["ascender"],
        "descender (hhea)": req["descender"],
    }
    if "OS/2" in font:
        found["ascender (OS/2 typo)"] = font["OS/2"].sTypoAscender
        found["descender (OS/2 typo)"] = font["OS/2"].sTypoDescender
    else:
        found["ascender (OS/2 typo)"] = "no OS/2 table"
        found["descender (OS/2 typo)"] = "no OS/2 table"
    wanted["ascender (OS/2 typo)"] = req["ascender"]
    wanted["descender (OS/2 typo)"] = req["descender"]
    # The OS/2 sxHeight and sCapHeight fields are not trusted here: a font from
    # another compiler may leave them at 0. Measuring the outline checks what
    # readers actually see.
    for key, char, label in (("xHeight", X_HEIGHT_CHAR, "x"), ("capHeight", CAP_HEIGHT_CHAR, "H")):
        if req[key] is not None:
            field = f"{key} (top of {label})"
            wanted[field] = req[key]
            found[field] = _measured_top(cmap, glyph_set, char)

    mismatched = [field for field in wanted if found[field] != wanted[field]]
    expected = ", ".join(f"{field}={value}" for field, value in wanted.items())
    for key in ("xHeight", "capHeight"):
        if req[key] is None:
            expected += f", {key} not applicable"
    if mismatched:
        actual = "; ".join(f"{field}={found[field]} (expected {wanted[field]})" for field in mismatched)
    else:
        actual = ", ".join(f"{field}={found[field]}" for field in found)
    return _check("metrics-match", 4, expected, actual, _pass_fail(not mismatched))


def _advances_present(font: TTFont) -> dict:
    metrics = font["hmtx"].metrics
    missing = [n for n in font.getGlyphOrder() if n not in metrics]
    zero = [n for n in font.getGlyphOrder() if n in metrics and metrics[n][0] <= 0]
    problems = []
    if missing:
        problems.append(f"no hmtx entry: {missing}")
    if zero:
        problems.append(f"zero advance: {zero}")
    expected = "every glyph has a positive advance width in hmtx"
    actual = "; ".join(problems) if problems else f"{len(font.getGlyphOrder())} glyphs have advances"
    return _check("advances-present", 5, expected, actual, _pass_fail(not problems))


def _within_symbol_box(font: TTFont, glyph_set, req: dict) -> dict:
    box = req["symbolBox"]
    if box is None:
        return _check("within-symbol-box", 4, "no symbol box: alphabetic family", "not applicable", "N/A")
    x_min, y_min, x_max, y_max = box
    outside = []
    # .notdef is the fallback box, not one of the family's symbols, so it is not held to the box.
    for name in font.getGlyphOrder():
        if name == ".notdef":
            continue
        bounds = _bounds(glyph_set, name)
        if bounds is None:
            continue
        bx0, by0, bx1, by1 = bounds
        if bx0 < x_min or by0 < y_min or bx1 > x_max or by1 > y_max:
            outside.append(f"{name} {[round(v) for v in bounds]}")
    expected = f"every symbol's bounds inside x {x_min}..{x_max}, y {y_min}..{y_max}"
    actual = f"outside the box: {'; '.join(outside)}" if outside else "all symbols inside the box"
    return _check("within-symbol-box", 4, expected, actual, _pass_fail(not outside))


def _uniform_advance(font: TTFont, req: dict) -> dict:
    skipped = {".notdef", *req["emptyOk"]}
    metrics = font["hmtx"].metrics
    by_advance: dict[int, list[str]] = {}
    for name in font.getGlyphOrder():
        if name not in skipped:
            by_advance.setdefault(metrics[name][0], []).append(name)
    expected = f"every glyph except {sorted(skipped)} has the same advance width"
    if not by_advance:
        # Nothing was compared, so nothing shows the requirement holds.
        return _check("uniform-advance", 4, expected, "no glyphs to compare", "FAIL")
    if len(by_advance) == 1:
        ((advance, names),) = by_advance.items()
        return _check("uniform-advance", 4, expected, f"all {len(names)} glyphs have advance {advance}", "PASS")
    # The most common advance is reported as the norm, and every other glyph as an exception.
    groups = sorted(by_advance.items(), key=lambda item: -len(item[1]))
    actual = "; ".join(f"advance {advance}: {names}" for advance, names in groups)
    return _check("uniform-advance", 4, expected, f"advances differ: {actual}", "FAIL")


def _vertical_alignment(font: TTFont, glyph_set, req: dict) -> dict:
    axis, tolerance = req["verticalAlign"]["axis"], req["verticalAlign"]["tolerance"]
    off_axis, measured = [], 0
    # .notdef is the fallback box, not one of the family's glyphs, so it is not held to the axis.
    for name in font.getGlyphOrder():
        if name == ".notdef":
            continue
        bounds = _bounds(glyph_set, name)
        if bounds is None:
            continue
        measured += 1
        centre = (bounds[1] + bounds[3]) / 2
        if abs(centre - axis) > tolerance:
            off_axis.append(f"{name} centre {centre:g} ({centre - axis:+g} from the axis)")
    expected = f"every glyph's bounding-box vertical centre within {tolerance} units of y = {axis}"
    if not measured:
        return _check("vertical-alignment", 4, expected, "no glyphs with outlines to measure", "FAIL")
    if off_axis:
        return _check("vertical-alignment", 4, expected, f"off the axis: {'; '.join(off_axis)}", "FAIL")
    return _check("vertical-alignment", 4, expected, f"all {measured} glyphs within tolerance", "PASS")


def verify_contents(ttf: Path, req: dict) -> list[dict]:
    ttf = Path(ttf)
    if not ttf.is_file():
        raise FileNotFoundError(f"font file not found: {ttf}")
    validate_req(req)

    font = TTFont(str(ttf))
    cmap = font.getBestCmap() or {}
    glyph_set = font.getGlyphSet()
    checks = [
        _cmap_coverage(cmap, req),
        _no_empty_glyphs(font, glyph_set, req),
        _metrics_match(font, cmap, glyph_set, req),
        _advances_present(font),
        _within_symbol_box(font, glyph_set, req),
    ]
    if req.get("uniformAdvance") is True:
        checks.append(_uniform_advance(font, req))
    if "verticalAlign" in req:
        checks.append(_vertical_alignment(font, glyph_set, req))
    return checks


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: verify_contents.py <font.ttf> <requirements.json>", file=sys.stderr)
        return 2
    req_path = Path(argv[1])
    try:
        req = json.loads(req_path.read_text())
        checks = verify_contents(Path(argv[0]), req)
    except Exception:  # noqa: BLE001
        # Exit 1 means "a check failed", so a crash must not exit 1 too.
        traceback.print_exc()
        print(f"ERROR: verify_contents.py could not check {argv[0]} against {req_path}", file=sys.stderr)
        return 2
    print(json.dumps(checks, indent=2))
    return 1 if any(check["status"] == "FAIL" for check in checks) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
