import json
import subprocess
import sys

import pytest
from conftest import square
from fontTools.ttLib import TTFont

from verify_metadata import verify_metadata

SCRIPT = __import__("verify_metadata").__file__

CHECK_IDS = ["metadata-names", "metadata-weight-and-italic", "metadata-license-and-embedding"]


def glyphs():
    return {"H": {"unicode": 0x48, "advance": 600, "contours": [square(100, 0, 500, 700)]}}


def matching_req(**overrides):
    # Matches the make_font fixture's defaults.
    req = {
        "family": "Test Fixture",
        "style": "Regular",
        "weightClass": 400,
        "italic": False,
        "italicAngle": 0,
        "fsType": 0,
        "copyright": "Test copyright",
        "license": "Test license",
        "version": "1.000",
    }
    req.update(overrides)
    return req


def by_id(checks):
    return {check["id"]: check for check in checks}


def test_matching_font_passes(make_font):
    font = make_font(glyphs())

    checks = verify_metadata(font["ttf"], matching_req())

    assert [c["id"] for c in checks] == CHECK_IDS
    for check in checks:
        assert set(check) == {"id", "category", "tier", "expected", "actual", "status"}
        assert check["category"] == "metadata"
        assert check["tier"] == 5
        assert check["status"] == "PASS", check


def test_italic_bold_font_passes(make_font):
    font = make_font(glyphs(), style="Bold Italic", weight=700, italic_angle=-12, fs_type=8, version="2.010")

    req = matching_req(style="Bold Italic", weightClass=700, italic=True, italicAngle=-12, fsType=8, version="2.010")
    checks = verify_metadata(font["ttf"], req)

    assert {c["status"] for c in checks} == {"PASS"}, checks


@pytest.mark.parametrize("angle", [-11.3, -9.7])
def test_italic_angle_that_is_not_a_binary_fraction_passes(make_font, angle):
    font = make_font(glyphs(), style="Italic", italic_angle=angle)

    req = matching_req(style="Italic", italic=True, italicAngle=angle)
    check = by_id(verify_metadata(font["ttf"], req))["metadata-weight-and-italic"]

    assert check["status"] == "PASS", check["actual"]


def test_italic_angle_that_really_differs_fails(make_font):
    font = make_font(glyphs(), style="Italic", italic_angle=-11.3)

    req = matching_req(style="Italic", italic=True, italicAngle=-12.0)
    check = by_id(verify_metadata(font["ttf"], req))["metadata-weight-and-italic"]

    assert check["status"] == "FAIL"
    assert "italicAngle" in check["actual"] and "-11.3" in check["actual"]


def test_wrong_family_name_fails_naming_the_field(make_font):
    font = make_font(glyphs())

    check = by_id(verify_metadata(font["ttf"], matching_req(family="Other Family")))["metadata-names"]

    assert check["status"] == "FAIL"
    assert "family" in check["actual"]
    assert "Test Fixture" in check["actual"] and "Other Family" in check["actual"]


def test_wrong_version_fails_names_check(make_font):
    font = make_font(glyphs(), version="1.001")

    check = by_id(verify_metadata(font["ttf"], matching_req()))["metadata-names"]

    assert check["status"] == "FAIL"
    assert "version" in check["actual"] and "1.001" in check["actual"]


def test_wrong_weight_class_fails_naming_the_field(make_font):
    font = make_font(glyphs())

    check = by_id(verify_metadata(font["ttf"], matching_req(weightClass=700)))["metadata-weight-and-italic"]

    assert check["status"] == "FAIL"
    assert "usWeightClass" in check["actual"] and "400" in check["actual"]


def test_italic_expected_but_upright_fails_naming_both_flags(make_font):
    font = make_font(glyphs())

    check = by_id(verify_metadata(font["ttf"], matching_req(italic=True)))["metadata-weight-and-italic"]

    assert check["status"] == "FAIL"
    assert "fsSelection" in check["actual"] and "macStyle" in check["actual"]


def test_wrong_fstype_fails_naming_the_field(make_font):
    font = make_font(glyphs(), fs_type=4)

    check = by_id(verify_metadata(font["ttf"], matching_req(fsType=0)))["metadata-license-and-embedding"]

    assert check["status"] == "FAIL"
    assert "fsType" in check["actual"] and "4" in check["actual"]


def test_missing_licence_string_fails_naming_the_field(make_font, tmp_path):
    font = make_font(glyphs())
    # A font from another tool may have no licence record at all.
    ttf = TTFont(str(font["ttf"]))
    ttf["name"].removeNames(nameID=13)
    stripped = tmp_path / "no-licence.ttf"
    ttf.save(str(stripped))

    check = by_id(verify_metadata(stripped, matching_req()))["metadata-license-and-embedding"]

    assert check["status"] == "FAIL"
    assert "license (name ID 13)" in check["actual"] and "missing" in check["actual"]


def test_wrong_copyright_fails(make_font):
    font = make_font(glyphs())

    check = by_id(verify_metadata(font["ttf"], matching_req(copyright="Copyright Someone Else")))[
        "metadata-license-and-embedding"
    ]

    assert check["status"] == "FAIL"
    assert "copyright (name ID 0)" in check["actual"]


@pytest.mark.parametrize("key", ["family", "weightClass", "italic", "license"])
def test_missing_requirement_raises_naming_key(make_font, key):
    font = make_font(glyphs())
    req = matching_req()
    del req[key]

    with pytest.raises(ValueError, match=key):
        verify_metadata(font["ttf"], req)


def test_unknown_requirement_raises(make_font):
    font = make_font(glyphs())

    with pytest.raises(ValueError, match="weight"):
        verify_metadata(font["ttf"], matching_req(weight=400))


def run_cli(*args):
    return subprocess.run([sys.executable, "-I", SCRIPT, *map(str, args)], check=False, capture_output=True, text=True)


def test_cli_exit_codes(tmp_path, make_font):
    font = make_font(glyphs())
    good = tmp_path / "good.json"
    good.write_text(json.dumps(matching_req()))
    wrong = tmp_path / "wrong.json"
    wrong.write_text(json.dumps(matching_req(fsType=8)))
    bad = tmp_path / "bad.json"
    bad.write_text("{not json")

    passed = run_cli(font["ttf"], good)
    failed = run_cli(font["ttf"], wrong)
    broken = run_cli(font["ttf"], bad)

    assert passed.returncode == 0, passed.stderr
    assert [c["id"] for c in json.loads(passed.stdout)] == CHECK_IDS
    assert failed.returncode == 1
    assert by_id(json.loads(failed.stdout))["metadata-license-and-embedding"]["status"] == "FAIL"
    assert broken.returncode == 2
    assert "bad.json" in broken.stderr
