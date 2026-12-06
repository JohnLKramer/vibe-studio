import json
import subprocess
import sys

import pytest
from conftest import square
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from verify_structure import verify_structure

SCRIPT = __import__("verify_structure").__file__

CHECK_IDS = [
    "parses-fonttools",
    "parses-ots",
    "woff2-roundtrip-glyphs",
    "notdef-present",
    "no-overlapping-contours",
    "winding-consistent",
]


def clean_glyphs():
    return {
        "H": {"unicode": 0x48, "advance": 600, "contours": [square(100, 0, 500, 700)]},
        # An outer contour with a counter-clockwise hole: a ring, not an overlap.
        "o": {
            "unicode": 0x6F,
            "advance": 600,
            "contours": [square(100, 0, 500, 500), square(200, 100, 400, 400, clockwise=False)],
        },
        "space": {"unicode": 0x20, "advance": 250, "contours": []},
    }


def by_id(checks):
    return {check["id"]: check for check in checks}


def test_clean_font_passes_every_check(make_font):
    font = make_font(clean_glyphs())

    checks = verify_structure(font["ttf"], font["woff2"])

    assert [c["id"] for c in checks] == CHECK_IDS
    for check in checks:
        assert set(check) == {"id", "category", "tier", "expected", "actual", "status"}
        assert check["category"] == "structure"
        assert check["tier"] == 5
        assert check["status"] == "PASS", check


def test_two_overlapping_squares_fail_overlap_check(make_font):
    glyphs = clean_glyphs()
    glyphs["X"] = {"unicode": 0x58, "advance": 700, "contours": [square(100, 0, 400, 400), square(300, 300, 600, 700)]}
    font = make_font(glyphs)

    checks = by_id(verify_structure(font["ttf"], font["woff2"]))

    assert checks["no-overlapping-contours"]["status"] == "FAIL"
    assert "X" in checks["no-overlapping-contours"]["actual"]
    assert checks["winding-consistent"]["status"] == "PASS"


def test_mixed_winding_fails_winding_check(make_font):
    glyphs = clean_glyphs()
    glyphs["W"] = {
        "unicode": 0x57,
        "advance": 900,
        "contours": [square(100, 0, 300, 700), square(500, 0, 700, 700, clockwise=False)],
    }
    font = make_font(glyphs)

    checks = by_id(verify_structure(font["ttf"], font["woff2"]))

    assert checks["winding-consistent"]["status"] == "FAIL"
    assert "W" in checks["winding-consistent"]["actual"]
    assert checks["no-overlapping-contours"]["status"] == "PASS"


def with_a_line_contour(font, name):
    """Rewrite both files of a compiled font so glyph `name` gets a second contour of only 2 points.

    compile_font refuses such a contour, so the font is edited after compiling,
    as a font from another tool could arrive.
    """
    for path in (font["ttf"], font["woff2"]):
        ttfont = TTFont(str(path))
        glyph = ttfont["glyf"][name]
        coordinates = list(glyph.coordinates) + [(550, 0), (550, 700)]
        glyph.coordinates = GlyphCoordinates(coordinates)
        glyph.flags = bytearray(glyph.flags) + bytearray([1, 1])
        glyph.endPtsOfContours = list(glyph.endPtsOfContours) + [len(coordinates) - 1]
        glyph.numberOfContours += 1
        ttfont.save(str(path))
    return font


def test_contour_with_fewer_than_three_points_fails_winding_naming_the_glyph(make_font):
    font = with_a_line_contour(make_font(clean_glyphs()), "H")

    checks = by_id(verify_structure(font["ttf"], font["woff2"]))

    assert checks["winding-consistent"]["status"] == "FAIL"
    assert "H" in checks["winding-consistent"]["actual"]
    assert "fewer than 3 points" in checks["winding-consistent"]["actual"]


def test_woff2_of_another_font_fails_roundtrip(make_font):
    font = make_font(clean_glyphs())
    glyphs = clean_glyphs()
    glyphs["A"] = {"unicode": 0x41, "advance": 600, "contours": [square(100, 0, 500, 700)]}
    other = make_font(glyphs, family="Other Fixture")

    checks = by_id(verify_structure(font["ttf"], other["woff2"]))

    assert checks["woff2-roundtrip-glyphs"]["status"] == "FAIL"
    assert "A" in checks["woff2-roundtrip-glyphs"]["actual"]


def test_garbage_ttf_fails_both_parsers(tmp_path, make_font):
    font = make_font(clean_glyphs())
    bad = tmp_path / "bad.ttf"
    bad.write_bytes(b"\x00\x01\x00\x00not really a font")

    checks = by_id(verify_structure(bad, font["woff2"]))

    assert checks["parses-fonttools"]["status"] == "FAIL"
    assert checks["parses-ots"]["status"] == "FAIL"
    assert checks["notdef-present"]["status"] == "FAIL"


def test_missing_file_raises(tmp_path, make_font):
    font = make_font(clean_glyphs())

    with pytest.raises(FileNotFoundError, match="nope.ttf"):
        verify_structure(tmp_path / "nope.ttf", font["woff2"])


def run_cli(*args):
    return subprocess.run([sys.executable, "-I", SCRIPT, *map(str, args)], check=False, capture_output=True, text=True)


def test_cli_prints_json_and_exits_zero_when_clean(make_font):
    font = make_font(clean_glyphs())

    result = run_cli(font["ttf"], font["woff2"])

    assert result.returncode == 0, result.stderr
    assert [c["id"] for c in json.loads(result.stdout)] == CHECK_IDS


def test_cli_exits_one_on_failure(make_font):
    glyphs = clean_glyphs()
    glyphs["X"] = {"unicode": 0x58, "advance": 700, "contours": [square(100, 0, 400, 400), square(300, 300, 600, 700)]}
    font = make_font(glyphs)

    result = run_cli(font["ttf"], font["woff2"])

    assert result.returncode == 1
    assert by_id(json.loads(result.stdout))["no-overlapping-contours"]["status"] == "FAIL"


def test_cli_missing_file_exits_nonzero_naming_it(tmp_path, make_font):
    font = make_font(clean_glyphs())

    result = run_cli(tmp_path / "nope.ttf", font["woff2"])

    assert result.returncode not in (0, 1)
    assert "nope.ttf" in result.stderr
