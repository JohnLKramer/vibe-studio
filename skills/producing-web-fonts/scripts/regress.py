"""Regression check: compare a new font revision with the last known-good one.

Usage: bash scripts/run.sh regress.py <old.ttf> <new.ttf> <change_set.json>

The change set declares what the revision is meant to change. It is one JSON
object with exactly these keys:
  glyphs           list of glyph names whose outline or advance width may change,
                   or that may be added or removed
  codepointsAdded  list of int     codepoints new in this revision
  metrics          list of str     global metric keys that may change: unitsPerEm,
                                   ascender, descender, xHeight, capHeight
  kerning          list of [left, right]   kerning pairs that may change, appear or go

Any difference outside the change set is a regression. Glyphs are matched by
name and by codepoint, never by glyph index, so a changed glyph order is not a
difference. The primary check is exact outline equality. The pixel check renders
every glyph alone with Pillow (FreeType) at 256 pixels per em; before it runs,
the old font is rendered twice and must match itself exactly, or the script stops.

Prints the check list as JSON. Exits 0 when no check fails, 1 when any check
fails, and 2 when it cannot run (missing file, bad change set, failed self-test).
"""

import io
import json
import math
import sys
import traceback
from pathlib import Path

import numpy as np
from fontTools.pens.boundsPen import ControlBoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
from PIL import Image, ImageDraw, ImageFont

CHANGE_SET_KEYS = ["glyphs", "codepointsAdded", "metrics", "kerning"]

# Each global metric key and the table fields that carry it.
GLOBAL_METRICS = {
    "unitsPerEm": [("head", "unitsPerEm")],
    "ascender": [("hhea", "ascent"), ("OS/2", "sTypoAscender"), ("OS/2", "usWinAscent")],
    "descender": [("hhea", "descent"), ("OS/2", "sTypoDescender"), ("OS/2", "usWinDescent")],
    "xHeight": [("OS/2", "sxHeight")],
    "capHeight": [("OS/2", "sCapHeight")],
}

PIXELS_PER_EM = 256
# A glyph counts as changed when any pixel differs by more than this, out of 255.
PIXEL_THRESHOLD = 16
# Blank pixels around the largest glyph, so hinting cannot push ink off the canvas.
CANVAS_MARGIN = 8
# Rendering maps every glyph to its own codepoint from here up (Plane 15 private use).
RENDER_CODEPOINT_BASE = 0xF0000

VALUE_FIELDS = ("XPlacement", "YPlacement", "XAdvance", "YAdvance")
DEVICE_FIELDS = ("XPlaDevice", "YPlaDevice", "XAdvDevice", "YAdvDevice")


def _is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _check(check_id: str, category: str, expected: str, offenders: list[str], clean: str) -> dict:
    return {
        "id": check_id,
        "category": category,
        "tier": 5,
        "expected": expected,
        "actual": "; ".join(offenders) if offenders else clean,
        "status": "FAIL" if offenders else "PASS",
    }


class _FontData:
    """Everything the checks compare, read once from one font file."""

    def __init__(self, path: Path):
        self.path = path
        font = TTFont(str(path))
        self.font = font
        self.names = list(font.getGlyphOrder())
        self.cmap = dict(font.getBestCmap() or {})
        self.upem = font["head"].unitsPerEm
        glyph_set = font.getGlyphSet()
        self.outlines = {}
        self.bounds = {}
        for name in self.names:
            # The decomposing pen follows composite glyphs into their components, so a
            # changed component shows up in every glyph that uses it.
            pen = DecomposingRecordingPen(glyph_set)
            glyph_set[name].draw(pen)
            self.outlines[name] = pen.value
            box = ControlBoundsPen(glyph_set)
            glyph_set[name].draw(box)
            self.bounds[name] = box.bounds
        self.advances = {name: font["hmtx"][name][0] for name in self.names}
        self.globals = {key: _read_global(font, fields) for key, fields in GLOBAL_METRICS.items()}
        self.kerning = _read_kerning(font)

    def codepoints_of(self, name: str) -> list[int]:
        return sorted(cp for cp, mapped in self.cmap.items() if mapped == name)


def _read_global(font: TTFont, fields) -> dict:
    values = {}
    for table, attr in fields:
        label = f"{table}.{attr}"
        if table not in font:
            values[label] = f"no {table} table"
        elif not hasattr(font[table], attr):
            values[label] = "absent"
        else:
            values[label] = getattr(font[table], attr)
    return values


def _add_value(total: dict, record, prefix: str) -> None:
    if record is None:
        return
    for attr in DEVICE_FIELDS:
        if getattr(record, attr, None) is not None:
            raise NotImplementedError(f"kerning value uses a device table ({attr}); this checker does not read them")
    for attr in VALUE_FIELDS:
        value = getattr(record, attr, 0) or 0
        if value:
            total[prefix + attr] = total.get(prefix + attr, 0) + value


def _read_kerning(font: TTFont) -> dict:
    """Return {(left, right): {field: value}} for every pair with a non-zero kerning value."""
    pairs: dict = {}

    def add(key, record1, record2):
        total = pairs.setdefault(key, {})
        _add_value(total, record1, "")
        _add_value(total, record2, "second.")

    if "kern" in font:
        for subtable in font["kern"].kernTables:
            if subtable.format != 0:
                raise NotImplementedError(f"legacy kern subtable format {subtable.format} is not supported")
            for key, value in subtable.kernTable.items():
                total = pairs.setdefault(tuple(key), {})
                total["kern"] = total.get("kern", 0) + value

    if "GPOS" in font and font["GPOS"].table.FeatureList is not None:
        gpos = font["GPOS"].table
        lookup_indices = sorted(
            {
                index
                for record in gpos.FeatureList.FeatureRecord
                if record.FeatureTag == "kern"
                for index in record.Feature.LookupListIndex
            }
        )
        glyph_order = font.getGlyphOrder()
        for index in lookup_indices:
            lookup = gpos.LookupList.Lookup[index]
            # Within one lookup only the first subtable that covers a pair applies.
            # Separate lookups add up.
            seen = set()
            for subtable in lookup.SubTable:
                real = subtable.ExtSubTable if lookup.LookupType == 9 else subtable
                if not isinstance(real, otTables.PairPos):
                    raise NotImplementedError(
                        f"kern feature lookup {index} holds {type(real).__name__}; only pair positioning is supported"
                    )
                if real.Format == 1:
                    for left, pair_set in zip(real.Coverage.glyphs, real.PairSet):
                        for record in pair_set.PairValueRecord:
                            key = (left, record.SecondGlyph)
                            if key not in seen:
                                seen.add(key)
                                add(key, getattr(record, "Value1", None), getattr(record, "Value2", None))
                elif real.Format == 2:
                    classes1 = real.ClassDef1.classDefs if real.ClassDef1 else {}
                    classes2 = real.ClassDef2.classDefs if real.ClassDef2 else {}
                    for left in real.Coverage.glyphs:
                        class1 = real.Class1Record[classes1.get(left, 0)]
                        for right in glyph_order:
                            record = class1.Class2Record[classes2.get(right, 0)]
                            key = (left, right)
                            if key not in seen:
                                seen.add(key)
                                add(key, getattr(record, "Value1", None), getattr(record, "Value2", None))
                else:
                    raise NotImplementedError(f"kern feature lookup {index} uses PairPos format {real.Format}")

    return {key: value for key, value in pairs.items() if any(value.values())}


def validate_change_set(change_set, old: _FontData, new: _FontData) -> None:
    if not isinstance(change_set, dict):
        raise ValueError("change set must be a JSON object")
    missing = [key for key in CHANGE_SET_KEYS if key not in change_set]
    if missing:
        raise ValueError(f"change set is missing keys {missing}")
    unknown = sorted(set(change_set) - set(CHANGE_SET_KEYS))
    if unknown:
        raise ValueError(f"change set has unknown keys {unknown}")

    glyphs = change_set["glyphs"]
    if not isinstance(glyphs, list) or not all(isinstance(n, str) for n in glyphs):
        raise ValueError(f"change set 'glyphs' must be a list of glyph names, got {glyphs!r}")
    known = set(old.names) | set(new.names)
    for name in glyphs:
        if name not in known:
            raise ValueError(f"change set glyph {name!r} is not in either font")

    added = change_set["codepointsAdded"]
    if not isinstance(added, list) or not all(_is_int(c) for c in added):
        raise ValueError(f"change set 'codepointsAdded' must be a list of int codepoints, got {added!r}")
    for code in added:
        if code not in new.cmap:
            raise ValueError(f"change set codepointsAdded U+{code:04X} is not mapped in the new font")
        if code in old.cmap:
            raise ValueError(
                f"change set codepointsAdded U+{code:04X} is already mapped in the old font, so it is not new"
            )

    metrics = change_set["metrics"]
    if not isinstance(metrics, list) or not all(isinstance(k, str) for k in metrics):
        raise ValueError(f"change set 'metrics' must be a list of metric keys, got {metrics!r}")
    for key in metrics:
        if key not in GLOBAL_METRICS:
            raise ValueError(f"change set metric {key!r} is not a global metric key; use one of {list(GLOBAL_METRICS)}")

    kerning = change_set["kerning"]
    if not isinstance(kerning, list):
        raise ValueError(f"change set 'kerning' must be a list of [left, right] pairs, got {kerning!r}")
    for pair in kerning:
        if not isinstance(pair, list) or len(pair) != 2 or not all(isinstance(n, str) for n in pair):
            raise ValueError(f"change set kerning entry must be [left, right] glyph names, got {pair!r}")
        if tuple(pair) not in old.kerning and tuple(pair) not in new.kerning:
            raise ValueError(f"change set kerning pair {pair!r} is not a kerning pair in either font")


def _matched_glyphs(old: _FontData, new: _FontData, declared: set):
    """Yield (label, old_name, new_name) for every glyph present in both fonts and outside the change set.

    A glyph is matched by name, and also by codepoint when one codepoint maps to
    differently named glyphs in the two fonts.
    """
    for name in sorted(set(old.names) & set(new.names)):
        if name not in declared:
            yield repr(name), name, name
    for code in sorted(old.cmap.keys() & new.cmap.keys()):
        old_name, new_name = old.cmap[code], new.cmap[code]
        if old_name != new_name and old_name not in declared and new_name not in declared:
            yield f"U+{code:04X} ({old_name!r} -> {new_name!r})", old_name, new_name


def _describe_outline(data: _FontData, name: str) -> str:
    recording = data.outlines[name]
    if not recording:
        return "no outline"
    contours = sum(1 for op, _ in recording if op in ("closePath", "endPath"))
    points = sum(len(args) for op, args in recording if op not in ("closePath", "endPath"))
    box = [round(v) for v in data.bounds[name]]
    return f"{contours} contours, {points} points, control box {box}"


def _outlines_check(old: _FontData, new: _FontData, change_set: dict) -> dict:
    declared = set(change_set["glyphs"])
    added_codes = set(change_set["codepointsAdded"])
    offenders = []
    for name in sorted(set(old.names) - set(new.names)):
        if name not in declared:
            offenders.append(f"{name!r}: old {_describe_outline(old, name)}, new absent (glyph removed)")
    for name in sorted(set(new.names) - set(old.names)):
        if name not in declared and not added_codes & set(new.codepoints_of(name)):
            offenders.append(f"{name!r}: old absent, new {_describe_outline(new, name)} (glyph added)")
    for label, old_name, new_name in _matched_glyphs(old, new, declared):
        if old.outlines[old_name] != new.outlines[new_name]:
            offenders.append(f"{label}: old {_describe_outline(old, old_name)}, new {_describe_outline(new, new_name)}")
    return _check(
        "outlines-unchanged-outside-change-set",
        "structure",
        "every glyph outside the change set has the exact same outline (fontTools RecordingPen), "
        "matched by name and codepoint; no glyph added or removed outside the change set",
        offenders,
        f"{len(set(old.names) & set(new.names))} shared glyphs compared; no outline differences outside the change set",
    )


def _canvas(fonts: list[_FontData]) -> tuple[int, int, int, int]:
    """One canvas (width, height, origin x, baseline y) big enough for every glyph of every font given."""
    x_min = y_min = 0.0
    x_max = y_max = float(PIXELS_PER_EM)
    for data in fonts:
        scale = PIXELS_PER_EM / data.upem
        for bounds in data.bounds.values():
            if bounds is None:
                continue
            x_min = min(x_min, bounds[0] * scale)
            y_min = min(y_min, bounds[1] * scale)
            x_max = max(x_max, bounds[2] * scale)
            y_max = max(y_max, bounds[3] * scale)
    origin_x = CANVAS_MARGIN - math.floor(x_min)
    baseline_y = CANVAS_MARGIN + math.ceil(y_max)
    width = origin_x + math.ceil(x_max) + CANVAS_MARGIN
    height = baseline_y - math.floor(y_min) + CANVAS_MARGIN
    return width, height, origin_x, baseline_y


def _render_glyphs(path: Path, names: list[str], canvas: tuple[int, int, int, int]) -> dict:
    """Render each named glyph alone with Pillow (FreeType) and return {name: 8-bit array}.

    Pillow draws text, not glyph ids, and some glyphs (.notdef, alternates) have
    no codepoint. So the font is copied in memory with a cmap that gives every
    glyph its own private-use codepoint. Only the cmap changes; outlines and
    metrics are the file's own. Basic layout is used so no shaping or kerning applies.
    """
    font = TTFont(str(path))
    order = font.getGlyphOrder()
    code_of = {name: RENDER_CODEPOINT_BASE + index for index, name in enumerate(order)}
    subtable = CmapSubtable.newSubtable(12)
    subtable.platformID, subtable.platEncID, subtable.language = 3, 10, 0
    subtable.cmap = {code: name for name, code in code_of.items()}
    font["cmap"].tables = [subtable]
    buffer = io.BytesIO()
    font.save(buffer)
    buffer.seek(0)
    face = ImageFont.truetype(buffer, size=PIXELS_PER_EM, layout_engine=ImageFont.Layout.BASIC)

    width, height, origin_x, baseline_y = canvas
    images = {}
    for name in names:
        image = Image.new("L", (width, height), 0)
        ImageDraw.Draw(image).text((origin_x, baseline_y), chr(code_of[name]), font=face, fill=255, anchor="ls")
        images[name] = np.asarray(image)
    return images


def _pixel_change(old_image, new_image):
    """Return None when the images match within the threshold, or a description of the change."""
    diff = np.abs(old_image.astype(np.int16) - new_image.astype(np.int16))
    over = int((diff > PIXEL_THRESHOLD).sum())
    if not over:
        return None
    old_ink = int((old_image > 127).sum())
    new_ink = int((new_image > 127).sum())
    return f"{over} pixels differ by more than {PIXEL_THRESHOLD} (max {int(diff.max())}); ink old {old_ink} px, new {new_ink} px"


def _self_test(old: _FontData, canvas) -> dict:
    first = _render_glyphs(old.path, old.names, canvas)
    second = _render_glyphs(old.path, old.names, canvas)
    changed = [name for name in old.names if _pixel_change(first[name], second[name]) is not None]
    if changed:
        details = "; ".join(f"{name!r}: {_pixel_change(first[name], second[name])}" for name in changed)
        raise RuntimeError(
            f"self-test-zero-diff failed: rendering {old.path} twice gave {len(changed)} changed glyphs, "
            f"so the pixel check cannot be trusted. {details}"
        )
    return _check(
        "self-test-zero-diff",
        "structure",
        f"old font rendered twice at {PIXELS_PER_EM} px per em shows 0 changed glyphs "
        f"(changed means a pixel differs by more than {PIXEL_THRESHOLD}/255)",
        [],
        f"0 of {len(old.names)} glyphs changed",
    )


def _pixels_check(old: _FontData, new: _FontData, change_set: dict, canvas) -> dict:
    declared = set(change_set["glyphs"])
    matches = list(_matched_glyphs(old, new, declared))
    old_images = _render_glyphs(old.path, sorted({m[1] for m in matches}), canvas)
    new_images = _render_glyphs(new.path, sorted({m[2] for m in matches}), canvas)
    offenders = []
    for label, old_name, new_name in matches:
        change = _pixel_change(old_images[old_name], new_images[new_name])
        if change is not None:
            offenders.append(f"{label}: {change}")
    return _check(
        "pixels-unchanged-outside-change-set",
        "presentation",
        f"every glyph outside the change set renders the same alone at {PIXELS_PER_EM} px per em "
        f"(Pillow/FreeType, both fonts on one canvas); no pixel differs by more than {PIXEL_THRESHOLD}/255",
        offenders,
        f"{len(matches)} glyph renders compared; none changed",
    )


def _metrics_check(old: _FontData, new: _FontData, change_set: dict) -> dict:
    declared_keys = set(change_set["metrics"])
    declared = set(change_set["glyphs"])
    offenders = []
    for key in GLOBAL_METRICS:
        if key in declared_keys:
            continue
        for field, old_value in old.globals[key].items():
            new_value = new.globals[key][field]
            if old_value != new_value:
                offenders.append(f"{key} ({field}): old {old_value}, new {new_value}")
    for label, old_name, new_name in _matched_glyphs(old, new, declared):
        if old.advances[old_name] != new.advances[new_name]:
            offenders.append(f"{label} advance: old {old.advances[old_name]}, new {new.advances[new_name]}")
    return _check(
        "metrics-unchanged-outside-change-set",
        "contents",
        f"global metrics other than {sorted(declared_keys)} unchanged; "
        "advance width unchanged for every glyph outside the change set",
        offenders,
        "no metric or advance differences outside the change set",
    )


def _cmap_check(old: _FontData, new: _FontData, change_set: dict) -> dict:
    declared = set(change_set["glyphs"])
    added_codes = set(change_set["codepointsAdded"])
    offenders = []
    for code in sorted(old.cmap.keys() | new.cmap.keys()):
        old_name, new_name = old.cmap.get(code), new.cmap.get(code)
        if old_name == new_name:
            continue
        if old_name is None:
            allowed = code in added_codes or new_name in declared
        elif new_name is None:
            allowed = old_name in declared
        else:
            allowed = old_name in declared or new_name in declared
        if not allowed:
            old_text = repr(old_name) if old_name else "unmapped"
            new_text = repr(new_name) if new_name else "unmapped"
            offenders.append(f"U+{code:04X}: old {old_text}, new {new_text}")
    return _check(
        "cmap-unchanged-outside-change-set",
        "structure",
        "every codepoint maps to the same glyph name, except codepoints added or glyphs in the change set",
        offenders,
        f"{len(old.cmap.keys() | new.cmap.keys())} codepoints compared; no cmap differences outside the change set",
    )


def _describe_kern(value) -> str:
    if value is None:
        return "none"
    if set(value) == {"XAdvance"}:
        return str(value["XAdvance"])
    return json.dumps(value, sort_keys=True)


def _kerning_check(old: _FontData, new: _FontData, change_set: dict) -> dict:
    declared = {tuple(pair) for pair in change_set["kerning"]}
    offenders = []
    for key in sorted(old.kerning.keys() | new.kerning.keys()):
        old_value, new_value = old.kerning.get(key), new.kerning.get(key)
        if old_value != new_value and key not in declared:
            offenders.append(f"{list(key)}: old {_describe_kern(old_value)}, new {_describe_kern(new_value)}")
    return _check(
        "kerning-unchanged-outside-change-set",
        "structure",
        "every kerning pair outside the change set has the same value, and no pair appears or disappears",
        offenders,
        f"{len(old.kerning.keys() | new.kerning.keys())} kerning pairs compared; no differences outside the change set",
    )


def regress(old_ttf: Path, new_ttf: Path, change_set: dict) -> list[dict]:
    old_ttf, new_ttf = Path(old_ttf), Path(new_ttf)
    for path in (old_ttf, new_ttf):
        if not path.is_file():
            raise FileNotFoundError(f"font file not found: {path}")
    old = _FontData(old_ttf)
    new = _FontData(new_ttf)
    validate_change_set(change_set, old, new)

    canvas = _canvas([old, new])
    # The self-test raises if the renderer does not repeat itself, before any comparison runs.
    self_test = _self_test(old, canvas)
    return [
        self_test,
        _outlines_check(old, new, change_set),
        _pixels_check(old, new, change_set, canvas),
        _metrics_check(old, new, change_set),
        _cmap_check(old, new, change_set),
        _kerning_check(old, new, change_set),
    ]


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("usage: regress.py <old.ttf> <new.ttf> <change_set.json>", file=sys.stderr)
        return 2
    change_set_path = Path(argv[2])
    try:
        change_set = json.loads(change_set_path.read_text())
        checks = regress(Path(argv[0]), Path(argv[1]), change_set)
    except Exception:  # noqa: BLE001
        # Exit 1 means "a check failed", so a crash must not exit 1 too.
        traceback.print_exc()
        print(f"ERROR: regress.py could not compare {argv[0]} with {argv[1]} using {change_set_path}", file=sys.stderr)
        return 2
    print(json.dumps(checks, indent=2))
    return 1 if any(check["status"] == "FAIL" for check in checks) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
