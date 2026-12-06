import json
import subprocess
import sys

import pytest

from verify_contents import verify_contents

SCRIPT = __import__("verify_contents").__file__

CHECK_IDS = ["cmap-coverage", "no-empty-glyphs", "metrics-match", "advances-present", "within-symbol-box"]


def square(x_min, y_min, x_max, y_max):
    return [[x_min, y_min, True], [x_min, y_max, True], [x_max, y_max, True], [x_max, y_min, True]]


def alphabet_glyphs():
    return {
        "H": {"unicode": 0x48, "advance": 600, "contours": [square(100, 0, 500, 700)]},
        "x": {"unicode": 0x78, "advance": 500, "contours": [square(50, 0, 450, 500)]},
        "space": {"unicode": 0x20, "advance": 250, "contours": []},
    }


def alphabet_req(**overrides):
    req = {
        "codepoints": [0x48, 0x78, 0x20],
        "unitsPerEm": 1000,
        "ascender": 800,
        "descender": -200,
        "xHeight": 500,
        "capHeight": 700,
        "emptyOk": ["space"],
        "symbolBox": None,
    }
    req.update(overrides)
    return req


def symbol_glyphs(star_box):
    return {
        "circle": {"unicode": 0xE000, "advance": 1000, "contours": [square(100, 0, 900, 700)]},
        "star": {"unicode": 0xE001, "advance": 1000, "contours": [square(*star_box)]},
    }


def symbol_req():
    return {
        "codepoints": [0xE000, 0xE001],
        "unitsPerEm": 1000,
        "ascender": 800,
        "descender": -200,
        "xHeight": None,
        "capHeight": None,
        "emptyOk": [],
        "symbolBox": [50, -100, 950, 700],
    }


def by_id(checks):
    return {check["id"]: check for check in checks}


def test_clean_alphabet_font_passes(make_font):
    font = make_font(alphabet_glyphs())

    checks = verify_contents(font["ttf"], alphabet_req())

    assert [c["id"] for c in checks] == CHECK_IDS
    for check in checks:
        assert set(check) == {"id", "category", "tier", "expected", "actual", "status"}
        assert check["category"] == "contents"
    statuses = {c["id"]: c["status"] for c in checks}
    assert statuses == {
        "cmap-coverage": "PASS",
        "no-empty-glyphs": "PASS",
        "metrics-match": "PASS",
        "advances-present": "PASS",
        "within-symbol-box": "N/A",
    }


def test_empty_x_fails_and_names_it(make_font):
    glyphs = alphabet_glyphs()
    glyphs["x"]["contours"] = []
    font = make_font(glyphs)

    checks = by_id(verify_contents(font["ttf"], alphabet_req(xHeight=None)))

    assert checks["no-empty-glyphs"]["status"] == "FAIL"
    assert checks["no-empty-glyphs"]["actual"] == "empty glyphs: ['x']"
    assert "space" not in checks["no-empty-glyphs"]["actual"]


def test_missing_codepoint_fails_and_lists_it(make_font):
    font = make_font(alphabet_glyphs())

    checks = by_id(verify_contents(font["ttf"], alphabet_req(codepoints=[0x48, 0x78, 0x20, 0x41])))

    assert checks["cmap-coverage"]["status"] == "FAIL"
    assert "U+0041" in checks["cmap-coverage"]["actual"]


def test_wrong_metrics_fail(make_font):
    font = make_font(alphabet_glyphs())

    checks = by_id(verify_contents(font["ttf"], alphabet_req(unitsPerEm=2048, capHeight=720)))

    assert checks["metrics-match"]["status"] == "FAIL"
    assert "2048" in checks["metrics-match"]["expected"]
    assert "720" in checks["metrics-match"]["expected"]


def test_symbols_inside_box_pass(make_font):
    font = make_font(symbol_glyphs([200, 0, 800, 600]))

    checks = by_id(verify_contents(font["ttf"], symbol_req()))

    assert checks["within-symbol-box"]["status"] == "PASS"
    assert checks["metrics-match"]["status"] == "PASS"


def test_symbol_outside_box_fails_and_names_it(make_font):
    font = make_font(symbol_glyphs([200, 0, 980, 600]))

    checks = by_id(verify_contents(font["ttf"], symbol_req()))

    assert checks["within-symbol-box"]["status"] == "FAIL"
    assert "star" in checks["within-symbol-box"]["actual"]
    assert "circle" not in checks["within-symbol-box"]["actual"]


def test_malformed_requirement_raises_naming_key(make_font):
    font = make_font(alphabet_glyphs())
    req = alphabet_req()
    del req["emptyOk"]

    with pytest.raises(ValueError, match="emptyOk"):
        verify_contents(font["ttf"], req)


def run_cli(*args):
    return subprocess.run([sys.executable, "-I", SCRIPT, *map(str, args)], check=False, capture_output=True, text=True)


def test_cli_exit_codes(tmp_path, make_font):
    font = make_font(alphabet_glyphs())
    good = tmp_path / "good.json"
    good.write_text(json.dumps(alphabet_req()))
    missing = tmp_path / "missing.json"
    missing.write_text(json.dumps(alphabet_req(codepoints=[0x41])))

    passed = run_cli(font["ttf"], good)
    failed = run_cli(font["ttf"], missing)

    assert passed.returncode == 0, passed.stderr
    assert [c["id"] for c in json.loads(passed.stdout)] == CHECK_IDS
    assert failed.returncode == 1
    assert by_id(json.loads(failed.stdout))["cmap-coverage"]["status"] == "FAIL"


def test_cli_bad_requirement_json_exits_nonzero(tmp_path, make_font):
    font = make_font(alphabet_glyphs())
    bad = tmp_path / "req.json"
    bad.write_text("{not json")

    result = run_cli(font["ttf"], bad)

    assert result.returncode not in (0, 1)
    assert "req.json" in result.stderr


def test_new_checks_are_not_emitted_when_their_keys_are_absent(make_font):
    font = make_font(alphabet_glyphs())

    ids = [c["id"] for c in verify_contents(font["ttf"], alphabet_req())]

    assert "uniform-advance" not in ids and "vertical-alignment" not in ids


def test_uniform_advance_passes_when_every_symbol_matches(make_font):
    font = make_font(symbol_glyphs([200, 0, 800, 600]))
    req = {**symbol_req(), "uniformAdvance": True}

    checks = verify_contents(font["ttf"], req)

    check = by_id(checks)["uniform-advance"]
    assert [c["id"] for c in checks] == [*CHECK_IDS, "uniform-advance"]
    assert check["status"] == "PASS", check
    assert check["category"] == "contents" and check["tier"] == 4


def test_uniform_advance_ignores_notdef_and_empty_ok_glyphs(make_font):
    glyphs = symbol_glyphs([200, 0, 800, 600])
    glyphs["space"] = {"unicode": 0x20, "advance": 250, "contours": []}
    # The fixture's .notdef has advance 600, unlike the symbols' 1000.
    font = make_font(glyphs)
    req = {**symbol_req(), "codepoints": [0xE000, 0xE001, 0x20], "emptyOk": ["space"], "uniformAdvance": True}

    assert by_id(verify_contents(font["ttf"], req))["uniform-advance"]["status"] == "PASS"


def test_uniform_advance_fails_and_names_the_odd_glyph(make_font):
    glyphs = symbol_glyphs([200, 0, 800, 600])
    glyphs["star"]["advance"] = 900
    font = make_font(glyphs)

    check = by_id(verify_contents(font["ttf"], {**symbol_req(), "uniformAdvance": True}))["uniform-advance"]

    assert check["status"] == "FAIL"
    assert "star" in check["actual"] and "900" in check["actual"]


def test_uniform_advance_false_emits_no_check(make_font):
    font = make_font(symbol_glyphs([200, 0, 800, 600]))

    ids = [c["id"] for c in verify_contents(font["ttf"], {**symbol_req(), "uniformAdvance": False})]

    assert ids == CHECK_IDS


def test_vertical_alignment_passes_within_tolerance(make_font):
    # The circle's box centre is at 350 and the star's at 355.
    font = make_font(symbol_glyphs([200, 50, 800, 660]))
    req = {**symbol_req(), "verticalAlign": {"axis": 350, "tolerance": 5}}

    checks = verify_contents(font["ttf"], req)

    check = by_id(checks)["vertical-alignment"]
    assert [c["id"] for c in checks] == [*CHECK_IDS, "vertical-alignment"]
    assert check["status"] == "PASS", check
    assert check["category"] == "contents" and check["tier"] == 4


def test_vertical_alignment_fails_and_names_the_off_axis_glyph(make_font):
    # star centre is 300, 50 below the axis.
    font = make_font(symbol_glyphs([200, 0, 800, 600]))
    req = {**symbol_req(), "verticalAlign": {"axis": 350, "tolerance": 5}}

    check = by_id(verify_contents(font["ttf"], req))["vertical-alignment"]

    assert check["status"] == "FAIL"
    assert "star" in check["actual"] and "300" in check["actual"]
    assert "circle" not in check["actual"]


@pytest.mark.parametrize(
    "extra",
    [
        {"uniformAdvance": 1},
        {"verticalAlign": {"axis": 300}},
        {"verticalAlign": {"axis": 300, "tolerance": -1}},
        {"verticalAlign": {"axis": 300.5, "tolerance": 2}},
        {"verticalAlign": {"axis": 300, "tolerance": 2, "glyphs": []}},
    ],
)
def test_malformed_optional_requirement_raises_naming_key(make_font, extra):
    font = make_font(symbol_glyphs([200, 0, 800, 600]))

    with pytest.raises(ValueError, match=next(iter(extra))):
        verify_contents(font["ttf"], {**symbol_req(), **extra})
