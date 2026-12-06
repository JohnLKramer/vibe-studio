"""The planted-regression fixtures: clean V2 passes the regression check, planted V2 fails it on o alone."""

import hashlib
import re

import pytest
from fontTools.ttLib import TTFont
from regress import regress

from make_fixtures import make_fixtures

CHANGE_SET_EMPTY = {"glyphs": [], "codepointsAdded": [], "metrics": [], "kerning": []}


@pytest.fixture(scope="session")
def out(tmp_path_factory):
    return tmp_path_factory.mktemp("fixtures")


@pytest.fixture(scope="session")
def fixtures(out):
    return make_fixtures(out)


def regular(folder):
    return folder / "MiniAlpha-Regular.ttf"


def bold(folder):
    return folder / "MiniAlpha-Bold.ttf"


def failing(checks):
    return {check["id"]: check for check in checks if check["status"] == "FAIL"}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tree_hashes(folder):
    return {p.relative_to(folder).as_posix(): sha256(p) for p in sorted(folder.rglob("*")) if p.is_file()}


def test_folders_hold_the_expected_files(fixtures):
    assert sorted(p.name for p in fixtures["v1"].iterdir()) == [
        "MiniAlpha-Regular.json",
        "MiniAlpha-Regular.ttf",
        "MiniAlpha-Regular.woff2",
    ]
    for key in ("v2", "v2-planted"):
        assert sorted(p.name for p in fixtures[key].iterdir()) == [
            "MiniAlpha-Bold.json",
            "MiniAlpha-Bold.ttf",
            "MiniAlpha-Bold.woff2",
            "MiniAlpha-Regular.json",
            "MiniAlpha-Regular.ttf",
            "MiniAlpha-Regular.woff2",
        ]


def test_folder_paths_do_not_say_which_one_is_planted(fixtures, out):
    # The verifier agents see these paths, so they must not give the answer away.
    for key, folder in fixtures.items():
        assert "plant" not in folder.relative_to(out).as_posix().lower(), key


def test_clean_v2_regular_is_byte_identical_to_v1(fixtures):
    for name in (
        "MiniAlpha-Regular.ttf",
        "MiniAlpha-Regular.woff2",
        "MiniAlpha-Regular.json",
    ):
        assert sha256(fixtures["v2"] / name) == sha256(fixtures["v1"] / name)


def test_clean_v2_regular_passes_regress_against_v1(fixtures):
    checks = regress(regular(fixtures["v1"]), regular(fixtures["v2"]), CHANGE_SET_EMPTY)
    assert failing(checks) == {}


def test_planted_v2_regular_fails_regress_and_names_o_only(fixtures):
    checks = regress(regular(fixtures["v1"]), regular(fixtures["v2-planted"]), CHANGE_SET_EMPTY)
    failed = failing(checks)
    assert {
        "outlines-unchanged-outside-change-set",
        "metrics-unchanged-outside-change-set",
    } <= set(failed)
    assert set(failed) <= {
        "outlines-unchanged-outside-change-set",
        "pixels-unchanged-outside-change-set",
        "metrics-unchanged-outside-change-set",
    }
    for check in failed.values():
        # Offenders are joined with "; ", and the pixel check's own text has a
        # "; " inside it, so split only where a new glyph label (quoted name or
        # U+ codepoint) starts.
        offenders = re.split(r"; (?='|U\+)", check["actual"])
        assert offenders, check
        for offender in offenders:
            assert offender.startswith("'o'"), (check["id"], offender)
    assert "'o' advance: old 510, new 498" in failed["metrics-unchanged-outside-change-set"]["actual"]


def counter_width(ttf, name="o"):
    glyph = TTFont(str(ttf))["glyf"][name]
    coordinates, ends, _flags = glyph.getCoordinates(TTFont(str(ttf))["glyf"])
    inner = coordinates[ends[0] + 1 : ends[1] + 1]
    xs = [x for x, _ in inner]
    return max(xs) - min(xs)


def test_planted_o_has_a_20_unit_narrower_counter_and_12_unit_smaller_advance(fixtures):
    v1, planted = regular(fixtures["v1"]), regular(fixtures["v2-planted"])
    assert counter_width(v1) - counter_width(planted) == 20
    assert TTFont(str(v1))["hmtx"]["o"][0] - TTFont(str(planted))["hmtx"]["o"][0] == 12


def test_planted_regular_keeps_everything_but_o(fixtures):
    old, new = (
        TTFont(str(regular(fixtures["v1"]))),
        TTFont(str(regular(fixtures["v2-planted"]))),
    )
    assert old.getGlyphOrder() == new.getGlyphOrder()
    assert old.getBestCmap() == new.getBestCmap()
    for name in old.getGlyphOrder():
        if name != "o":
            assert old["glyf"][name].getCoordinates(old["glyf"]) == new["glyf"][name].getCoordinates(new["glyf"])
            assert old["hmtx"][name] == new["hmtx"][name]
    # The outer contour of o is untouched: only its counter moved.
    old_coords, old_ends, _ = old["glyf"]["o"].getCoordinates(old["glyf"])
    new_coords, new_ends, _ = new["glyf"]["o"].getCoordinates(new["glyf"])
    assert old_ends == new_ends
    assert list(old_coords[: old_ends[0] + 1]) == list(new_coords[: new_ends[0] + 1])
    for table, attr in [
        ("OS/2", "sxHeight"),
        ("OS/2", "sCapHeight"),
        ("hhea", "ascent"),
        ("hhea", "descent"),
    ]:
        assert getattr(old[table], attr) == getattr(new[table], attr), attr
    assert old["head"].unitsPerEm == new["head"].unitsPerEm
    assert "GPOS" not in old and "GPOS" not in new


def test_planted_v2_bold_is_the_clean_v2_bold(fixtures):
    for name in ("MiniAlpha-Bold.ttf", "MiniAlpha-Bold.woff2", "MiniAlpha-Bold.json"):
        assert sha256(fixtures["v2-planted"] / name) == sha256(fixtures["v2"] / name)


def stem_of_H(ttf):
    font = TTFont(str(ttf))
    coordinates, _ends, _flags = font["glyf"]["H"].getCoordinates(font["glyf"])
    xs = sorted({x for x, _ in coordinates})
    return xs[1] - xs[0]


@pytest.mark.parametrize("key", ["v2", "v2-planted"])
def test_bold_has_a_larger_stem_than_regular(fixtures, key):
    assert stem_of_H(bold(fixtures[key])) > stem_of_H(regular(fixtures[key]))
    assert TTFont(str(bold(fixtures[key])))["OS/2"].usWeightClass == 700


def test_fixtures_are_deterministic(fixtures, tmp_path):
    again = make_fixtures(tmp_path / "again")
    for key in fixtures:
        assert tree_hashes(again[key]) == tree_hashes(fixtures[key]), key
