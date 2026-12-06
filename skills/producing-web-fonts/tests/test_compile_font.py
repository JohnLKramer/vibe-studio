import json
from pathlib import Path

import pytest
from fontTools.ttLib import TTFont

from compile_font import compile_font

SQUARE = [[[100, 0, True], [100, 700, True], [500, 700, True], [500, 0, True]]]


def square_source(**overrides):
    source = {
        "family": "Test Square",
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
        "glyphs": {
            ".notdef": {"unicode": None, "advance": 600, "contours": SQUARE},
            "H": {"unicode": 0x48, "advance": 600, "contours": SQUARE},
        },
        "kerning": [],
    }
    source.update(overrides)
    return source


def write_source(tmp_path: Path, source: dict) -> Path:
    path = tmp_path / "font.json"
    path.write_text(json.dumps(source))
    return path


def test_compiles_square_font(tmp_path):
    src = write_source(tmp_path, square_source(kerning=[["H", "H", -40]]))

    outputs = compile_font(src, tmp_path / "out")

    ttf = TTFont(outputs["ttf"])
    assert ttf.getBestCmap()[0x48] == "H"
    assert ttf["OS/2"].usWeightClass == 400
    assert ttf["OS/2"].fsType == 0
    assert "GPOS" in ttf
    woff2 = TTFont(outputs["woff2"])
    assert woff2.flavor == "woff2"
    assert woff2.getGlyphOrder() == ttf.getGlyphOrder()


def test_missing_notdef_fails(tmp_path):
    source = square_source()
    del source["glyphs"][".notdef"]
    src = write_source(tmp_path, source)

    with pytest.raises(ValueError, match=r"\.notdef.*\['H'\]"):
        compile_font(src, tmp_path / "out")


def test_unknown_kerning_glyph_fails(tmp_path):
    src = write_source(tmp_path, square_source(kerning=[["H", "V", -40]]))

    with pytest.raises(ValueError, match="'V'"):
        compile_font(src, tmp_path / "out")


def test_os2_heights_are_the_tops_of_x_and_h(tmp_path):
    source = square_source()
    source["glyphs"]["x"] = {
        "unicode": 0x78,
        "advance": 600,
        "contours": [[[100, 0, True], [100, 520, True], [500, 520, True], [500, 0, True]]],
    }
    src = write_source(tmp_path, source)

    os2 = TTFont(compile_font(src, tmp_path / "out")["ttf"])["OS/2"]

    assert os2.sxHeight == 520
    assert os2.sCapHeight == 700


def test_os2_x_height_stays_zero_without_an_x(tmp_path):
    src = write_source(tmp_path, square_source())

    os2 = TTFont(compile_font(src, tmp_path / "out")["ttf"])["OS/2"]

    assert os2.sxHeight == 0
    assert os2.sCapHeight == 700


def test_writes_the_licence_embedding_and_version_keys(tmp_path):
    source = square_source(
        fsType=4, copyright="Copyright 2026 Jane Doe", license="Licensed to Acme only", version="2.013"
    )
    src = write_source(tmp_path, source)

    font = TTFont(compile_font(src, tmp_path / "out")["ttf"])

    assert font["OS/2"].fsType == 4
    assert font["name"].getDebugName(0) == "Copyright 2026 Jane Doe"
    assert font["name"].getDebugName(13) == "Licensed to Acme only"
    assert font["name"].getDebugName(5) == "Version 2.013"
    assert round(font["head"].fontRevision, 3) == 2.013


@pytest.mark.parametrize("key", ["fsType", "copyright", "license", "version"])
def test_missing_decision_key_fails_naming_it(tmp_path, key):
    source = square_source()
    del source[key]
    src = write_source(tmp_path, source)

    with pytest.raises(ValueError, match=f"'{key}'"):
        compile_font(src, tmp_path / "out")


@pytest.mark.parametrize("key", ["copyright", "license"])
def test_blank_text_key_fails_naming_it(tmp_path, key):
    src = write_source(tmp_path, square_source(**{key: "  "}))

    with pytest.raises(ValueError, match=f"'{key}'"):
        compile_font(src, tmp_path / "out")


@pytest.mark.parametrize("value", ["1", "1.0", "v1.000", "1.0000", 1.0])
def test_badly_formed_version_fails(tmp_path, value):
    src = write_source(tmp_path, square_source(version=value))

    with pytest.raises(ValueError, match="'version'"):
        compile_font(src, tmp_path / "out")


@pytest.mark.parametrize("value", [1, 3, 6, 16, 0x400, -1, "0"])
def test_fstype_that_is_not_a_valid_permission_fails(tmp_path, value):
    src = write_source(tmp_path, square_source(fsType=value))

    with pytest.raises(ValueError, match="'fsType'"):
        compile_font(src, tmp_path / "out")


@pytest.mark.parametrize(
    "contour",
    [
        [[100, 0, True]],
        # Two points draw a line with no area, which no-empty-glyphs would count as an outline.
        [[100, 0, True], [500, 700, True]],
    ],
)
def test_contour_with_fewer_than_three_points_fails_naming_the_glyph(tmp_path, contour):
    source = square_source()
    source["glyphs"]["I"] = {"unicode": 0x49, "advance": 600, "contours": [contour]}
    src = write_source(tmp_path, source)

    with pytest.raises(ValueError, match=r"glyphs\['I'\]\.contours\[0\].*at least 3 points"):
        compile_font(src, tmp_path / "out")


def test_contour_with_three_points_compiles(tmp_path):
    source = square_source()
    source["glyphs"]["A"] = {
        "unicode": 0x41,
        "advance": 600,
        "contours": [[[100, 0, True], [300, 700, True], [500, 0, True]]],
    }
    src = write_source(tmp_path, source)

    assert TTFont(compile_font(src, tmp_path / "out")["ttf"]).getBestCmap()[0x41] == "A"


@pytest.mark.parametrize("value", [0, 2, 4, 8, 0x104, 0x308])
def test_valid_fstype_values_are_written(tmp_path, value):
    src = write_source(tmp_path, square_source(fsType=value))

    assert TTFont(compile_font(src, tmp_path / "out")["ttf"])["OS/2"].fsType == value
