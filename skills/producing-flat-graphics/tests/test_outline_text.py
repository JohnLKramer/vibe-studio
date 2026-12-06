import pytest
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

from outline_text import main, outline


@pytest.fixture
def font(tmp_path):
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder([".notdef", "A"])
    fb.setupCharacterMap({65: "A"})
    pen = TTGlyphPen(None)
    pen.moveTo((0, 0)); pen.lineTo((0, 700)); pen.lineTo((500, 700)); pen.lineTo((500, 0)); pen.closePath()
    sq = pen.glyph()
    fb.setupGlyf({".notdef": sq, "A": sq})
    fb.setupHorizontalMetrics({".notdef": (600, 0), "A": (600, 0)})
    fb.setupHorizontalHeader(ascent=800, descent=-200)
    fb.setupNameTable({"familyName": "T", "styleName": "R"})
    fb.setupOS2()
    fb.setupPost()
    p = tmp_path / "t.ttf"
    fb.save(p)
    return p


def test_outline_scales_flips_and_advances(font):
    d, width = outline(font, "AA", size=100, x=10, y=200)
    assert d.startswith("M10 200") or d.startswith("M10,200")
    assert width == pytest.approx(120)  # two advances of 600/1000 * 100


def test_missing_character_raises(font):
    with pytest.raises(KeyError):
        outline(font, "B", 100, 0, 0)


def test_cli_prints_path_and_exit_codes(font, capsys):
    assert main(["o", str(font), "A", "--size", "50", "--x", "0", "--y", "50"]) == 0
    assert capsys.readouterr().out.startswith("<path ")
    assert main(["o", str(font), "B", "--size", "50", "--x", "0", "--y", "50"]) == 2
    assert main(["o", str(font), "A"]) == 2
    capsys.readouterr()
