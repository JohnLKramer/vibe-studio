"""The worked examples compile, pass every check, and keep their parameters honest."""

import importlib.util
from pathlib import Path

import pytest
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

from compile_font import compile_font
from regress import regress
from verify_browser import verify_browser
from verify_contents import verify_contents
from verify_metadata import verify_metadata
from verify_structure import verify_structure

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"
EMPTY_CHANGE_SET = {"glyphs": [], "codepointsAdded": [], "metrics": [], "kerning": []}


def load_example(name: str):
    # Both examples are files named make_font.py, so each is loaded under its own module name.
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), EXAMPLES / name / "make_font.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


alpha = load_example("mini-alpha")
symbols = load_example("mini-symbols")


def build(example, style: str, out_dir: Path) -> dict:
    return compile_font(example.make_font(style, out_dir), out_dir)


@pytest.fixture(scope="module")
def fonts(tmp_path_factory):
    out = tmp_path_factory.mktemp("examples")
    return {
        "alpha-Regular": build(alpha, "Regular", out / "alpha-regular"),
        "alpha-Bold": build(alpha, "Bold", out / "alpha-bold"),
        "symbols-Regular": build(symbols, "Regular", out / "symbols-regular"),
    }


def statuses(checks: list[dict]) -> dict:
    return {check["id"]: check["status"] for check in checks}


def crossings(ttf: Path, char: str, y: float) -> list[float]:
    """The x positions where a horizontal line at height y crosses the glyph's straight edges, left to right."""
    font = TTFont(str(ttf))
    glyph_set = font.getGlyphSet()
    pen = DecomposingRecordingPen(glyph_set)
    glyph_set[font.getBestCmap()[ord(char)]].draw(pen)
    xs, start, current = [], None, None
    for op, args in pen.value:
        if op == "moveTo":
            start = current = args[0]
            continue
        if op == "lineTo":
            end = args[0]
        elif op == "closePath":
            end = start
        else:
            # Curves are skipped; the measuring heights are chosen to cross straight stems only.
            current = args[-1]
            continue
        (x0, y0), (x1, y1) = current, end
        if (y0 - y) * (y1 - y) < 0:
            xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        current = end
    return sorted(xs)


ALPHA_REQ = {
    "codepoints": [ord(c) for c in alpha.CHARACTERS],
    "unitsPerEm": alpha.UNITS_PER_EM,
    "ascender": alpha.ASCENDER,
    "descender": alpha.DESCENDER,
    "xHeight": alpha.X_HEIGHT,
    "capHeight": alpha.CAP_HEIGHT,
    "emptyOk": ["space"],
    "symbolBox": None,
}

SYMBOLS_REQ = {
    "codepoints": sorted(symbols.CODEPOINTS.values()),
    "unitsPerEm": symbols.UNITS_PER_EM,
    "ascender": symbols.ASCENDER,
    "descender": symbols.DESCENDER,
    "xHeight": None,
    "capHeight": None,
    "emptyOk": [],
    "symbolBox": list(symbols.SYMBOL_BOX),
    "uniformAdvance": True,
    # Every symbol's box is centred exactly on the axis, so no per-glyph exceptions are needed.
    "verticalAlign": {"axis": symbols.AXIS, "tolerance": 0},
}

# The examples carry labelled placeholder text, not a real licence or rights holder.
EXAMPLE_DECISIONS = {
    "fsType": 2,
    "copyright": "No copyright holder named by the user; see PROVENANCE.md",
    "license": "No licence chosen by the user; see PROVENANCE.md",
    "version": "1.000",
}


def test_both_generators_write_sources_that_compile(fonts):
    alpha_cmap = TTFont(str(fonts["alpha-Regular"]["ttf"])).getBestCmap()
    symbols_cmap = TTFont(str(fonts["symbols-Regular"]["ttf"])).getBestCmap()

    assert sorted(alpha_cmap) == sorted(ord(c) for c in alpha.CHARACTERS)
    assert symbols_cmap == {code: name for name, code in symbols.CODEPOINTS.items()}
    assert sorted(symbols.CODEPOINTS.values()) == list(range(0xE000, 0xE005))


def test_bold_stems_are_wider_than_regular_by_the_stem_ratio(fonts):
    regular, bold = fonts["alpha-Regular"]["ttf"], fonts["alpha-Bold"]["ttf"]
    ratio = alpha.STYLES["Bold"]["STEM"] / alpha.STYLES["Regular"]["STEM"]
    assert ratio > 1

    # Low on the glyph, where n and H are two straight stems and nothing else.
    for char in "nH":
        regular_x = crossings(regular, char, 100)
        bold_x = crossings(bold, char, 100)
        assert len(regular_x) == len(bold_x) == 4, char
        regular_stem = regular_x[1] - regular_x[0]
        bold_stem = bold_x[1] - bold_x[0]
        assert regular_stem == alpha.STYLES["Regular"]["STEM"], char
        assert bold_stem / regular_stem == pytest.approx(ratio), char


def test_os2_heights_match_the_declared_parameters(fonts):
    for style in ("Regular", "Bold"):
        os2 = TTFont(str(fonts[f"alpha-{style}"]["ttf"]))["OS/2"]
        assert (os2.sxHeight, os2.sCapHeight) == (alpha.X_HEIGHT, alpha.CAP_HEIGHT)


@pytest.mark.parametrize("key", ["alpha-Regular", "alpha-Bold", "symbols-Regular"])
def test_example_passes_every_structure_check(fonts, key):
    font = fonts[key]
    assert set(statuses(verify_structure(font["ttf"], font["woff2"])).values()) == {"PASS"}


@pytest.mark.parametrize("style", ["Regular", "Bold"])
def test_alpha_passes_every_contents_check(fonts, style):
    found = statuses(verify_contents(fonts[f"alpha-{style}"]["ttf"], ALPHA_REQ))

    # An alphabetic family has no symbol box, so that check is not applicable.
    assert found.pop("within-symbol-box") == "N/A"
    assert set(found.values()) == {"PASS"}


def test_symbols_pass_every_contents_check(fonts):
    checks = verify_contents(fonts["symbols-Regular"]["ttf"], SYMBOLS_REQ)
    found = statuses(checks)

    assert "uniform-advance" in found and "vertical-alignment" in found
    assert set(found.values()) == {"PASS"}, checks


@pytest.mark.parametrize(
    "key, family, style, weight",
    [
        ("alpha-Regular", alpha.FAMILY, "Regular", 400),
        ("alpha-Bold", alpha.FAMILY, "Bold", 700),
        ("symbols-Regular", symbols.FAMILY, "Regular", 400),
    ],
)
def test_example_passes_every_metadata_check(fonts, key, family, style, weight):
    req = {"family": family, "style": style, "weightClass": weight, "italic": False, "italicAngle": 0}
    checks = verify_metadata(fonts[key]["ttf"], {**req, **EXAMPLE_DECISIONS})

    assert set(statuses(checks).values()) == {"PASS"}, checks


def test_symbols_have_one_advance_and_no_kerning(fonts):
    font = TTFont(str(fonts["symbols-Regular"]["ttf"]))

    advances = {font["hmtx"][name][0] for name in symbols.CODEPOINTS}
    assert advances == {symbols.ADVANCE}
    # Kerning is not applicable to this family: the spec lists no pairs, so the
    # source has "kerning": [] and the font carries no GPOS table.
    assert "GPOS" not in font


@pytest.mark.parametrize(
    "key, family, sample",
    [
        ("alpha-Regular", alpha.FAMILY, alpha.CHARACTERS),
        ("alpha-Bold", alpha.FAMILY, alpha.CHARACTERS),
        ("symbols-Regular", symbols.FAMILY, "".join(map(chr, sorted(symbols.CODEPOINTS.values())))),
    ],
)
def test_example_passes_every_browser_check(fonts, key, family, sample):
    found = statuses(verify_browser(fonts[key]["woff2"], family, sample))

    assert set(found.values()) == {"PASS"}, found


@pytest.mark.parametrize("example", [alpha, symbols], ids=["alpha", "symbols"])
def test_rebuilt_regular_passes_regression_with_an_empty_change_set(fonts, example, tmp_path):
    known_good = fonts["alpha-Regular" if example is alpha else "symbols-Regular"]["ttf"]
    rebuilt = build(example, "Regular", tmp_path)

    assert set(statuses(regress(known_good, rebuilt["ttf"], EMPTY_CHANGE_SET)).values()) == {"PASS"}


@pytest.mark.parametrize("example", [alpha, symbols], ids=["alpha", "symbols"])
def test_default_output_goes_to_the_ignored_build_folder(example):
    path = example.make_font()

    folder = EXAMPLES / Path(example.__file__).parent.name
    assert path.parent == folder / "build"
    assert path.is_file()
    assert (folder / ".gitignore").read_text().split() == ["build/"]


def test_unknown_style_is_refused():
    with pytest.raises(ValueError, match="Italic"):
        alpha.make_font("Italic")
    with pytest.raises(ValueError, match="Bold"):
        symbols.make_font("Bold")
