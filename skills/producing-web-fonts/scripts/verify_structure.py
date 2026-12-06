"""Structure checks for a compiled font: does the file parse, and are its outlines sound.

Usage: bash scripts/run.sh verify_structure.py <font.ttf> <font.woff2>

Prints the check list as JSON. Exits 0 when no check fails, 1 when any check
fails, and 2 when it cannot run (missing file, bad arguments).
"""

import json
import sys
import tempfile
import traceback
from pathlib import Path

import numpy as np
import ots
from fontTools.pens.basePen import BasePen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib import TTFont

# Each quadratic curve segment is cut into this many straight lines before the
# geometry checks. Eight keeps the error well under one font unit for normal glyphs.
CURVE_STEPS = 8
# Overlap sample spacing, as a fraction of the em. 1/200 is 5 units at 1000 UPM.
GRID_FRACTION = 1 / 200


def _check(check_id: str, expected: str, actual: str, passed: bool) -> dict:
    return {
        "id": check_id,
        "category": "structure",
        "tier": 5,
        "expected": expected,
        "actual": actual,
        "status": "PASS" if passed else "FAIL",
    }


def _not_run(check_id: str, expected: str, reason: str) -> dict:
    return _check(check_id, expected, f"not run: {reason}", False)


class _FlattenPen(BasePen):
    """Collects each contour as a list of (x, y) points, with curves cut into lines."""

    def __init__(self, glyph_set):
        super().__init__(glyph_set)
        self.contours = []
        self._current = []

    def _moveTo(self, pt):
        self._current = [pt]

    def _lineTo(self, pt):
        self._current.append(pt)

    def _qCurveToOne(self, pt1, pt2):
        x0, y0 = self._current[-1]
        for step in range(1, CURVE_STEPS + 1):
            t = step / CURVE_STEPS
            u = 1 - t
            self._current.append(
                (u * u * x0 + 2 * u * t * pt1[0] + t * t * pt2[0], u * u * y0 + 2 * u * t * pt1[1] + t * t * pt2[1])
            )

    def _curveToOne(self, pt1, pt2, pt3):
        x0, y0 = self._current[-1]
        for step in range(1, CURVE_STEPS + 1):
            t = step / CURVE_STEPS
            u = 1 - t
            self._current.append(
                (
                    u**3 * x0 + 3 * u * u * t * pt1[0] + 3 * u * t * t * pt2[0] + t**3 * pt3[0],
                    u**3 * y0 + 3 * u * u * t * pt1[1] + 3 * u * t * t * pt2[1] + t**3 * pt3[1],
                )
            )

    def _closePath(self):
        points = self._current
        if len(points) > 1 and points[0] == points[-1]:
            points = points[:-1]
        # Every contour is kept, even one with fewer than 3 points, so the
        # winding check can report it instead of it vanishing silently.
        if points:
            self.contours.append(np.array(points, dtype=float))
        self._current = []

    _endPath = _closePath


def _contours(glyph_set, name: str) -> list[np.ndarray]:
    pen = _FlattenPen(glyph_set)
    glyph_set[name].draw(pen)
    return pen.contours


def _signed_area(poly: np.ndarray) -> float:
    # Shoelace formula. With y pointing up, clockwise contours have negative area.
    x, y = poly[:, 0], poly[:, 1]
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


def _winding(points: np.ndarray, poly: np.ndarray) -> np.ndarray:
    """Winding number of one contour around each point (crossing rule, vectorised)."""
    ax, ay = poly[:, 0], poly[:, 1]
    bx, by = np.roll(ax, -1), np.roll(ay, -1)
    px, py = points[:, 0:1], points[:, 1:2]
    side = (bx - ax) * (py - ay) - (px - ax) * (by - ay)
    upward = (ay <= py) & (by > py) & (side > 0)
    downward = (by <= py) & (ay > py) & (side < 0)
    return upward.sum(axis=1) - downward.sum(axis=1)


def _bbox(poly: np.ndarray) -> tuple[float, float, float, float]:
    return poly[:, 0].min(), poly[:, 1].min(), poly[:, 0].max(), poly[:, 1].max()


def _overlap_regions(contours: list[np.ndarray], step: float) -> int:
    """Count sample points covered more than once by the glyph's filled area.

    Method: wherever two contour bounding boxes intersect, sample a grid of points
    and add up the winding numbers of every contour at each point. A point that is
    filled once has total winding +1 or -1; a correct hole cancels to 0. A total of
    2 or more means two contours fill the same area, which is an overlap. Overlaps
    thinner than the grid spacing, and a single contour crossing itself outside any
    shared box, can be missed. A glyph with only one contour is never sampled, so
    a single contour that crosses itself is not detected.
    """
    boxes = [_bbox(c) for c in contours]
    covered = 0
    for i in range(len(contours)):
        for j in range(i + 1, len(contours)):
            x0 = max(boxes[i][0], boxes[j][0])
            y0 = max(boxes[i][1], boxes[j][1])
            x1 = min(boxes[i][2], boxes[j][2])
            y1 = min(boxes[i][3], boxes[j][3])
            if x1 <= x0 or y1 <= y0:
                continue
            # Sample at cell centres so points do not sit exactly on straight edges.
            xs = np.arange(x0 + step / 2, x1, step)
            ys = np.arange(y0 + step / 2, y1, step)
            if not len(xs) or not len(ys):
                continue
            grid = np.array(np.meshgrid(xs, ys)).reshape(2, -1).T
            total = sum(_winding(grid, c) for c in contours)
            covered += int(np.count_nonzero(np.abs(total) >= 2))
    return covered


def _bad_windings(contours: list[np.ndarray]) -> list[str]:
    """Return a note for each contour drawn in the wrong direction.

    TrueType draws outer contours clockwise and holes counter-clockwise. A contour's
    depth is how many other contours enclose it; even depth must be clockwise.
    A contour with fewer than 3 points, or with zero area, has no direction, so
    it is reported too.
    """
    boxes = [_bbox(c) for c in contours]
    notes = []
    for i, contour in enumerate(contours):
        if len(contour) < 3:
            notes.append(f"contour {i} has fewer than 3 points ({len(contour)})")
            continue
        area = _signed_area(contour)
        if area == 0:
            notes.append(f"contour {i} has zero area")
            continue
        depth = 0
        for j, other in enumerate(contours):
            if i == j:
                continue
            bi, bj = boxes[i], boxes[j]
            if not (bj[0] <= bi[0] and bj[1] <= bi[1] and bj[2] >= bi[2] and bj[3] >= bi[3]):
                continue
            # Most of this contour's points must be inside the other one, so a
            # point that only touches the other contour's edge does not decide it.
            inside = np.count_nonzero(_winding(contour, other) != 0)
            if inside * 2 > len(contour):
                depth += 1
        clockwise = area < 0
        should_be_clockwise = depth % 2 == 0
        if clockwise != should_be_clockwise:
            role = "outer" if should_be_clockwise else "hole"
            drawn = "clockwise" if clockwise else "counter-clockwise"
            notes.append(f"contour {i} is a {role} drawn {drawn}")
    return notes


def _recorded(glyph_set, name: str):
    pen = RecordingPen()
    glyph_set[name].draw(pen)
    return pen.value


def _ots_result(path: Path) -> str | None:
    """Run the OpenType Sanitizer on one file. Return None if it passes, else its message."""
    with tempfile.TemporaryDirectory() as tmp:
        result = ots.sanitize(str(path), str(Path(tmp) / "sanitized.ttf"), capture_output=True)
    if result.returncode == 0:
        return None
    output = (result.stderr or result.stdout or b"").decode("utf-8", "replace").strip()
    return f"{path.name}: exit {result.returncode}: {output[:500]}"


def verify_structure(ttf: Path, woff2: Path) -> list[dict]:
    ttf, woff2 = Path(ttf), Path(woff2)
    for path in (ttf, woff2):
        if not path.is_file():
            raise FileNotFoundError(f"font file not found: {path}")

    checks = []

    expected = f"fontTools reads every table of {ttf.name}"
    font = None
    try:
        font = TTFont(str(ttf))
        font.ensureDecompiled()
        glyph_set = font.getGlyphSet()
        for name in font.getGlyphOrder():
            glyph_set[name].draw(RecordingPen())
        checks.append(_check("parses-fonttools", expected, f"{len(font.getGlyphOrder())} glyphs read", True))
    except Exception as error:  # noqa: BLE001
        # A broken font can raise almost any exception type inside fontTools.
        # The error is the check's result, so record it rather than crash.
        font = None
        checks.append(_check("parses-fonttools", expected, f"{type(error).__name__}: {error}", False))

    failures = [message for message in (_ots_result(ttf), _ots_result(woff2)) if message]
    checks.append(
        _check(
            "parses-ots",
            f"the OpenType Sanitizer accepts {ttf.name} and {woff2.name}",
            "; ".join(failures) if failures else "both files sanitized",
            not failures,
        )
    )

    expected = f"{woff2.name} decompresses to the same glyph names and outlines as {ttf.name}"
    if font is None:
        checks.append(_not_run("woff2-roundtrip-glyphs", expected, "the TTF did not parse in fontTools"))
    else:
        try:
            web = TTFont(str(woff2))
            web_set = web.getGlyphSet()
            web_names = set(web.getGlyphOrder())
            problems = []
            if web.flavor != "woff2":
                problems.append(f"{woff2.name} is flavor {web.flavor!r}, not woff2")
            ttf_names = set(font.getGlyphOrder())
            if ttf_names - web_names:
                problems.append(f"missing from WOFF2: {sorted(ttf_names - web_names)}")
            if web_names - ttf_names:
                problems.append(f"only in WOFF2: {sorted(web_names - ttf_names)}")
            changed = [n for n in sorted(ttf_names & web_names) if _recorded(glyph_set, n) != _recorded(web_set, n)]
            if changed:
                problems.append(f"outlines differ: {changed}")
            actual = "; ".join(problems) if problems else f"{len(ttf_names)} glyphs match"
            checks.append(_check("woff2-roundtrip-glyphs", expected, actual, not problems))
        except Exception as error:  # noqa: BLE001
            # Same reason as above: a broken WOFF2 is a failed check, not a crash.
            checks.append(_check("woff2-roundtrip-glyphs", expected, f"{type(error).__name__}: {error}", False))

    expected = "glyph ID 0 is named .notdef"
    if font is None:
        checks.append(_not_run("notdef-present", expected, "the TTF did not parse in fontTools"))
    else:
        order = font.getGlyphOrder()
        first = order[0] if order else None
        checks.append(_check("notdef-present", expected, f"glyph ID 0 is {first!r}", first == ".notdef"))

    overlap_expected = "no two contours in a glyph fill the same area"
    winding_expected = "outer contours clockwise, holes counter-clockwise, every contour at least 3 points"
    if font is None:
        checks.append(_not_run("no-overlapping-contours", overlap_expected, "the TTF did not parse in fontTools"))
        checks.append(_not_run("winding-consistent", winding_expected, "the TTF did not parse in fontTools"))
    else:
        step = font["head"].unitsPerEm * GRID_FRACTION
        overlapping, winding = [], []
        for name in font.getGlyphOrder():
            contours = _contours(glyph_set, name)
            # A glyph with one contour has no pair to compare, so it is never
            # sampled: a lone contour that crosses itself is not detected.
            if len(contours) > 1:
                hits = _overlap_regions(contours, step)
                if hits:
                    overlapping.append(f"{name} ({hits} sample points covered twice)")
            notes = _bad_windings(contours)
            if notes:
                winding.append(f"{name}: {', '.join(notes)}")
        checks.append(
            _check(
                "no-overlapping-contours",
                overlap_expected,
                "; ".join(overlapping) if overlapping else "no overlaps found",
                not overlapping,
            )
        )
        checks.append(
            _check(
                "winding-consistent",
                winding_expected,
                "; ".join(winding) if winding else "all contours follow the convention",
                not winding,
            )
        )

    return checks


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: verify_structure.py <font.ttf> <font.woff2>", file=sys.stderr)
        return 2
    try:
        checks = verify_structure(Path(argv[0]), Path(argv[1]))
    except Exception:  # noqa: BLE001
        # Exit 1 means "a check failed", so a crash must not exit 1 too.
        traceback.print_exc()
        print(f"ERROR: verify_structure.py could not check {argv[0]} and {argv[1]}", file=sys.stderr)
        return 2
    print(json.dumps(checks, indent=2))
    return 1 if any(check["status"] == "FAIL" for check in checks) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
