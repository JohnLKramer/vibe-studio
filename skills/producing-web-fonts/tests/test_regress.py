import json
import subprocess
import sys

import pytest

import regress
from compile_font import compile_font
from regress import regress as run_regress

SCRIPT = regress.__file__

CHECK_IDS = [
    "self-test-zero-diff",
    "outlines-unchanged-outside-change-set",
    "pixels-unchanged-outside-change-set",
    "metrics-unchanged-outside-change-set",
    "cmap-unchanged-outside-change-set",
    "kerning-unchanged-outside-change-set",
]


def square(x_min, y_min, x_max, y_max):
    return [[x_min, y_min, True], [x_min, y_max, True], [x_max, y_max, True], [x_max, y_min, True]]


def base_glyphs():
    return {
        ".notdef": {"unicode": None, "advance": 600, "contours": [square(100, 0, 500, 700)]},
        "n": {"unicode": 0x6E, "advance": 560, "contours": [square(60, 0, 140, 500), square(400, 0, 480, 500)]},
        "o": {"unicode": 0x6F, "advance": 560, "contours": [square(60, 0, 480, 500)]},
        "H": {"unicode": 0x48, "advance": 700, "contours": [square(80, 0, 180, 700), square(500, 0, 600, 700)]},
        "space": {"unicode": 0x20, "advance": 250, "contours": []},
    }


def base_kerning():
    return [["H", "o", -30]]


@pytest.fixture
def build(tmp_path):
    """Compile a font from glyphs and kerning, with optional source overrides; returns the TTF path."""
    counter = iter(range(1000))

    def _build(glyphs=None, kerning=None, **overrides):
        index = next(counter)
        source = {
            "family": "Regress Fixture",
            "style": "Regular",
            "unitsPerEm": 1000,
            "ascender": 800,
            "descender": -200,
            "weight": 400,
            "italicAngle": 0,
            "fsType": 0,
            "copyright": "Test copyright",
            "license": "Test license",
            "version": "1.000",
            "glyphs": base_glyphs() if glyphs is None else glyphs,
            "kerning": base_kerning() if kerning is None else kerning,
        }
        source.update(overrides)
        src = tmp_path / f"src{index}.json"
        src.write_text(json.dumps(source))
        return compile_font(src, tmp_path / f"out{index}")["ttf"]

    return _build


def change_set(glyphs=(), codepoints_added=(), metrics=(), kerning=()):
    return {
        "glyphs": list(glyphs),
        "codepointsAdded": list(codepoints_added),
        "metrics": list(metrics),
        "kerning": [list(pair) for pair in kerning],
    }


def by_id(checks):
    return {check["id"]: check for check in checks}


def statuses(checks):
    return {check["id"]: check["status"] for check in checks}


def wider_o():
    glyphs = base_glyphs()
    glyphs["o"]["contours"] = [square(60, 0, 520, 500)]
    return glyphs


def test_identical_files_pass_and_report_every_check(build):
    old = build()
    new = build()
    checks = run_regress(old, new, change_set())
    assert [c["id"] for c in checks] == CHECK_IDS
    assert all(c["status"] == "PASS" for c in checks), checks
    for check in checks:
        assert set(check) == {"id", "category", "tier", "expected", "actual", "status"}
        assert check["tier"] == 5
    categories = {c["id"]: c["category"] for c in checks}
    assert categories == {
        "self-test-zero-diff": "structure",
        "outlines-unchanged-outside-change-set": "structure",
        "pixels-unchanged-outside-change-set": "presentation",
        "metrics-unchanged-outside-change-set": "contents",
        "cmap-unchanged-outside-change-set": "structure",
        "kerning-unchanged-outside-change-set": "structure",
    }


def test_same_file_against_itself_passes(build):
    font = build()
    assert all(c["status"] == "PASS" for c in run_regress(font, font, change_set()))


def test_changed_o_outside_change_set_fails_and_names_o(build):
    checks = by_id(run_regress(build(), build(glyphs=wider_o()), change_set()))
    outlines = checks["outlines-unchanged-outside-change-set"]
    pixels = checks["pixels-unchanged-outside-change-set"]
    assert outlines["status"] == "FAIL"
    assert pixels["status"] == "FAIL"
    # The report names the glyph and gives old and new values.
    assert "o" in outlines["actual"] and "old" in outlines["actual"] and "new" in outlines["actual"]
    assert "520" in outlines["actual"] and "480" in outlines["actual"]
    assert "'o'" in pixels["actual"]
    # Glyphs that did not change are not named.
    assert "'n'" not in outlines["actual"] and "'H'" not in pixels["actual"]
    for check_id in (
        "metrics-unchanged-outside-change-set",
        "cmap-unchanged-outside-change-set",
        "kerning-unchanged-outside-change-set",
    ):
        assert checks[check_id]["status"] == "PASS"


def test_changed_o_inside_change_set_passes(build):
    checks = run_regress(build(), build(glyphs=wider_o()), change_set(glyphs=["o"]))
    assert all(c["status"] == "PASS" for c in checks), checks


def test_reordered_glyph_order_passes(build):
    glyphs = base_glyphs()
    reordered = {name: glyphs[name] for name in [".notdef", "space", "o", "H", "n"]}
    old, new = build(), build(glyphs=reordered)
    from fontTools.ttLib import TTFont

    assert TTFont(str(old)).getGlyphOrder() != TTFont(str(new)).getGlyphOrder()
    checks = run_regress(old, new, change_set())
    assert all(c["status"] == "PASS" for c in checks), checks


@pytest.mark.parametrize(
    "bad, named",
    [
        (change_set(glyphs=["q"]), "q"),
        (change_set(metrics=["lineGap"]), "lineGap"),
        (change_set(kerning=[["n", "o"]]), r"\['n', 'o'\]"),
        (change_set(codepoints_added=[0x71]), r"U\+0071"),
    ],
)
def test_unknown_change_set_name_raises_value_error(build, bad, named):
    font = build()
    with pytest.raises(ValueError, match=named):
        run_regress(font, font, bad)


def test_malformed_change_set_raises_value_error(build):
    font = build()
    with pytest.raises(ValueError, match="missing"):
        run_regress(font, font, {"glyphs": []})


def test_changed_advance_on_n_fails_metrics_unless_n_in_glyphs(build):
    glyphs = base_glyphs()
    glyphs["n"]["advance"] = 600
    old, new = build(), build(glyphs=glyphs)
    checks = by_id(run_regress(old, new, change_set()))
    metrics = checks["metrics-unchanged-outside-change-set"]
    assert metrics["status"] == "FAIL"
    assert "'n'" in metrics["actual"] and "560" in metrics["actual"] and "600" in metrics["actual"]
    # The outline and the rendered glyph are unchanged; only the advance moved.
    assert checks["outlines-unchanged-outside-change-set"]["status"] == "PASS"
    assert checks["pixels-unchanged-outside-change-set"]["status"] == "PASS"

    assert all(c["status"] == "PASS" for c in run_regress(old, new, change_set(glyphs=["n"])))


def test_changed_global_metric_fails_unless_declared(build):
    old, new = build(), build(ascender=850)
    metrics = by_id(run_regress(old, new, change_set()))["metrics-unchanged-outside-change-set"]
    assert metrics["status"] == "FAIL"
    assert "ascender" in metrics["actual"] and "800" in metrics["actual"] and "850" in metrics["actual"]
    checks = by_id(run_regress(old, new, change_set(metrics=["ascender"])))
    assert checks["metrics-unchanged-outside-change-set"]["status"] == "PASS"


def test_new_kerning_pair_outside_change_set_fails(build):
    old = build()
    new = build(kerning=base_kerning() + [["o", "n", -20]])
    kerning = by_id(run_regress(old, new, change_set()))["kerning-unchanged-outside-change-set"]
    assert kerning["status"] == "FAIL"
    assert "o" in kerning["actual"] and "n" in kerning["actual"] and "-20" in kerning["actual"]
    assert "H" not in kerning["actual"]

    checks = run_regress(old, new, change_set(kerning=[["o", "n"]]))
    assert all(c["status"] == "PASS" for c in checks), checks


def test_changed_kerning_value_fails_with_old_and_new(build):
    kerning = by_id(run_regress(build(), build(kerning=[["H", "o", -45]]), change_set()))[
        "kerning-unchanged-outside-change-set"
    ]
    assert kerning["status"] == "FAIL"
    assert "-30" in kerning["actual"] and "-45" in kerning["actual"]


def test_removed_glyph_fails_unless_listed(build):
    glyphs = base_glyphs()
    del glyphs["H"]
    old, new = build(), build(glyphs=glyphs, kerning=[])
    checks = by_id(run_regress(old, new, change_set()))
    assert checks["outlines-unchanged-outside-change-set"]["status"] == "FAIL"
    assert "'H'" in checks["outlines-unchanged-outside-change-set"]["actual"]
    assert checks["cmap-unchanged-outside-change-set"]["status"] == "FAIL"

    # The OS/2 cap height is the top of H, so removing H also changes it.
    declared = change_set(glyphs=["H"], kerning=[["H", "o"]], metrics=["capHeight"])
    assert all(c["status"] == "PASS" for c in run_regress(old, new, declared))


def test_added_glyph_passes_only_when_declared(build):
    glyphs = base_glyphs()
    glyphs["x"] = {"unicode": 0x78, "advance": 500, "contours": [square(50, 0, 450, 500)]}
    old, new = build(), build(glyphs=glyphs)
    checks = by_id(run_regress(old, new, change_set()))
    assert checks["outlines-unchanged-outside-change-set"]["status"] == "FAIL"
    assert "'x'" in checks["outlines-unchanged-outside-change-set"]["actual"]
    assert checks["cmap-unchanged-outside-change-set"]["status"] == "FAIL"

    # The OS/2 x-height is the top of x, so adding x also changes it.
    added = change_set(codepoints_added=[0x78], metrics=["xHeight"])
    assert all(c["status"] == "PASS" for c in run_regress(old, new, added))
    assert all(c["status"] == "PASS" for c in run_regress(old, new, change_set(glyphs=["x"], metrics=["xHeight"])))


def test_codepoint_remapped_to_other_glyph_fails(build):
    glyphs = base_glyphs()
    # U+006F now points at a new glyph 'o.alt' with a different outline; old 'o' loses its codepoint.
    glyphs["o"]["unicode"] = None
    glyphs["o.alt"] = {"unicode": 0x6F, "advance": 560, "contours": [square(60, 0, 520, 500)]}
    checks = by_id(run_regress(build(), build(glyphs=glyphs), change_set(glyphs=["o.alt"])))
    cmap = checks["cmap-unchanged-outside-change-set"]
    assert checks["outlines-unchanged-outside-change-set"]["status"] == "PASS"
    assert cmap["status"] == "PASS"
    # Without 'o.alt' declared, the new glyph and the changed codepoint are both regressions.
    checks = by_id(run_regress(build(), build(glyphs=glyphs), change_set()))
    assert checks["cmap-unchanged-outside-change-set"]["status"] == "FAIL"
    assert "U+006F" in checks["cmap-unchanged-outside-change-set"]["actual"]
    assert "U+006F" in checks["outlines-unchanged-outside-change-set"]["actual"]


def test_self_test_failure_raises(build, monkeypatch):
    font = build()
    real_render = regress._render_glyphs
    calls = []

    def flaky_render(path, names, canvas):
        images = real_render(path, names, canvas)
        calls.append(1)
        if len(calls) == 2:
            # Simulate a renderer that does not repeat itself on the second pass.
            images["o"] = images["o"].copy()
            images["o"][0, 0] = 255 - images["o"][0, 0]
        return images

    monkeypatch.setattr(regress, "_render_glyphs", flaky_render)
    with pytest.raises(RuntimeError, match="self-test"):
        run_regress(font, font, change_set())


def _cli(*args):
    return subprocess.run([sys.executable, "-I", SCRIPT, *map(str, args)], check=False, capture_output=True, text=True)


def test_cli_exit_codes(tmp_path, build):
    old, changed = build(), build(glyphs=wider_o())
    empty = tmp_path / "empty.json"
    empty.write_text(json.dumps(change_set()))

    passing = _cli(old, old, empty)
    assert passing.returncode == 0, passing.stderr
    assert [c["id"] for c in json.loads(passing.stdout)] == CHECK_IDS

    failing = _cli(old, changed, empty)
    assert failing.returncode == 1, failing.stderr
    assert statuses(json.loads(failing.stdout))["outlines-unchanged-outside-change-set"] == "FAIL"


def test_cli_bad_change_set_exits_two(tmp_path, build):
    font = build()
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps(change_set(glyphs=["q"])))
    result = _cli(font, font, bad)
    assert result.returncode == 2
    assert "q" in result.stderr


def _with_class_kerning(ttf, out, value):
    """Copy a font and replace its kerning with one class-based pair (GPOS PairPos format 2)."""
    from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
    from fontTools.ttLib import TTFont

    font = TTFont(str(ttf))
    del font["GPOS"]
    addOpenTypeFeaturesFromString(font, f"@L = [H n]; @R = [o space]; feature kern {{ pos @L @R {value}; }} kern;")
    font.save(str(out))
    return out


def test_class_based_kerning_change_is_found_per_pair(build, tmp_path):
    base = build()
    old = _with_class_kerning(base, tmp_path / "old.ttf", -30)
    new = _with_class_kerning(base, tmp_path / "new.ttf", -40)
    kerning = by_id(run_regress(old, new, change_set()))["kerning-unchanged-outside-change-set"]
    assert kerning["status"] == "FAIL"
    # Each glyph pair the classes expand to is reported with its old and new value.
    for pair in ("['H', 'o']", "['H', 'space']", "['n', 'o']", "['n', 'space']"):
        assert f"{pair}: old -30, new -40" in kerning["actual"]
    assert all(c["status"] == "PASS" for c in run_regress(old, old, change_set()))
