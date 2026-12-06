import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from conftest import square
from fontTools.ttLib import TTFont
from make_specimen import make_specimen
from verify_browser import compare_widths, font_weight_and_style, verify_browser

SCRIPT = __import__("verify_browser").__file__
SHOOT = Path(SCRIPT).parent / "shoot.sh"

CHECK_IDS = [
    "font-loads",
    "fonts-check-true",
    "differs-from-serif-fallback",
    "differs-from-monospace-fallback",
    "style-maps-weight-and-style",
]

# The fixture's family name, as compiled into its name table.
FAMILY = "Test Fixture"
SAMPLE = "HoH"


def letter_glyphs():
    # Wide, unusual advances so no fallback font can match the sample's width by chance.
    return {
        "H": {"unicode": 0x48, "advance": 1300, "contours": [square(100, 0, 1200, 700)]},
        "o": {"unicode": 0x6F, "advance": 900, "contours": [square(100, 0, 800, 500)]},
        "space": {"unicode": 0x20, "advance": 250, "contours": []},
    }


def symbol_glyphs():
    # A symbols-only family: one Private Use Area character drawn as a square.
    return {"uniE000": {"unicode": 0xE000, "advance": 1000, "contours": [square(100, 0, 900, 800)]}}


def by_id(checks):
    return {check["id"]: check for check in checks}


def test_compiled_font_passes_every_check(make_font):
    font = make_font(letter_glyphs())

    checks = verify_browser(font["woff2"], FAMILY, SAMPLE)

    assert [c["id"] for c in checks] == CHECK_IDS
    for check in checks:
        assert set(check) == {"id", "category", "tier", "expected", "actual", "status"}
        assert check["category"] == "behavior"
        assert check["tier"] == 5
        assert check["status"] == "PASS", check


def test_symbols_only_font_differs_from_both_fallbacks(make_font):
    font = make_font(symbol_glyphs(), family="Test Symbols")

    checks = by_id(verify_browser(font["woff2"], "Test Symbols", "\ue000"))

    for check_id in CHECK_IDS:
        assert checks[check_id]["status"] == "PASS", checks[check_id]


def test_wrong_family_name_fails_fonts_check(make_font):
    font = make_font(letter_glyphs())

    checks = by_id(verify_browser(font["woff2"], "Not The Family", SAMPLE))

    # The file itself still loads; only the name the page asks for is wrong.
    assert checks["font-loads"]["status"] == "PASS"
    assert checks["fonts-check-true"]["status"] == "FAIL"
    assert "Not The Family" in checks["fonts-check-true"]["actual"]
    assert checks["differs-from-serif-fallback"]["status"] == "FAIL"


def test_width_equal_to_serif_only_fails_the_serif_check():
    # Risk 3: a sample can match one fallback's width by chance. Only that fallback's check may fail.
    widths = {"font-serif": 120.0, "serif": 120.0, "font-monospace": 120.0, "monospace": 150.0}

    checks = by_id(compare_widths(FAMILY, widths))

    assert checks["differs-from-serif-fallback"]["status"] == "FAIL"
    assert checks["differs-from-monospace-fallback"]["status"] == "PASS"


def test_width_equal_to_monospace_only_fails_the_monospace_check():
    widths = {"font-serif": 120.0, "serif": 90.0, "font-monospace": 120.0, "monospace": 120.0}

    checks = by_id(compare_widths(FAMILY, widths))

    assert checks["differs-from-serif-fallback"]["status"] == "PASS"
    assert checks["differs-from-monospace-fallback"]["status"] == "FAIL"


def test_regular_font_maps_to_weight_400_normal(make_font):
    font = make_font(letter_glyphs())

    check = by_id(verify_browser(font["woff2"], FAMILY, SAMPLE))["style-maps-weight-and-style"]

    assert check["status"] == "PASS", check
    assert check["category"] == "behavior" and check["tier"] == 5
    assert "400" in check["expected"] and "normal" in check["expected"]


def test_italic_font_maps_to_style_italic(make_font):
    font = make_font(letter_glyphs(), style="Italic", weight=400, italic_angle=-10)

    check = by_id(verify_browser(font["woff2"], FAMILY, SAMPLE))["style-maps-weight-and-style"]

    assert check["status"] == "PASS", check
    assert "400" in check["expected"] and "italic" in check["expected"]


def test_bold_font_maps_to_weight_700(make_font):
    font = make_font(letter_glyphs(), style="Bold", weight=700)

    check = by_id(verify_browser(font["woff2"], FAMILY, SAMPLE))["style-maps-weight-and-style"]

    assert check["status"] == "PASS", check
    assert "700" in check["expected"] and "normal" in check["expected"]


def test_face_declared_with_the_wrong_weight_fails(make_font):
    font = make_font(letter_glyphs())
    name = font["woff2"].name
    # A hand-written stylesheet that declares the Regular file as weight 700.
    css = f'@font-face {{ font-family: "{FAMILY}"; src: url("{name}") format("woff2"); font-weight: 700; }}'

    checks = by_id(verify_browser(font["woff2"], FAMILY, SAMPLE, font_face_css=css))

    # The file still loads under the right name; only its weight is declared wrongly.
    assert checks["font-loads"]["status"] == "PASS"
    assert checks["style-maps-weight-and-style"]["status"] == "FAIL"
    assert "700" in checks["style-maps-weight-and-style"]["actual"]


def face_rule(file_name, weight):
    return f'@font-face {{ font-family: "{FAMILY}"; src: url("{file_name}") format("woff2"); font-weight: {weight}; }}'


def two_face_delivery(make_font, folder):
    """A Regular and a Bold copied into one folder, with a fonts.css that declares both."""
    return delivery_of(make_font, folder, letter_glyphs())


def test_two_face_stylesheet_passes_for_each_face(make_font, tmp_path):
    regular, bold, css = two_face_delivery(make_font, tmp_path / "delivery")

    for font in (regular, bold):
        checks = verify_browser(font, FAMILY, SAMPLE, font_face_css=css.read_text(), css_dir=css.parent)

        for check in checks:
            assert check["status"] == "PASS", (font.name, check)


def test_cli_two_face_stylesheet_passes_for_each_face(make_font, tmp_path):
    regular, bold, css = two_face_delivery(make_font, tmp_path / "delivery")

    for font in (regular, bold):
        result = run_cli(font, FAMILY, SAMPLE, "--css", css)

        assert result.returncode == 0, (font.name, result.stdout, result.stderr)


def without_o():
    glyphs = letter_glyphs()
    del glyphs["o"]
    return glyphs


def delivery_of(make_font, folder, bold_glyphs):
    """A Regular with every letter glyph and a Bold drawn from bold_glyphs, with a fonts.css for both."""
    folder.mkdir()
    regular = make_font(letter_glyphs())["woff2"]
    bold = make_font(bold_glyphs, style="Bold", weight=700)["woff2"]
    for font in (regular, bold):
        shutil.copyfile(font, folder / font.name)
    css = folder / "fonts.css"
    css.write_text(face_rule(regular.name, 400) + "\n" + face_rule(bold.name, 700) + "\n")
    return folder / regular.name, folder / bold.name, css


def test_bold_run_measures_the_bold_face_and_fails_when_it_lacks_a_sample_glyph(make_font, tmp_path):
    # The Bold has no "o", but the Regular has one. Measured at the Regular's
    # weight, the sample would look drawn in the font; measured at 700, the "o"
    # falls back, so the Bold run must fail.
    regular, bold, css = delivery_of(make_font, tmp_path / "delivery", without_o())

    regular_checks = by_id(verify_browser(regular, FAMILY, "o", font_face_css=css.read_text(), css_dir=css.parent))
    bold_checks = by_id(verify_browser(bold, FAMILY, "o", font_face_css=css.read_text(), css_dir=css.parent))

    assert regular_checks["differs-from-serif-fallback"]["status"] == "PASS", regular_checks
    assert regular_checks["differs-from-monospace-fallback"]["status"] == "PASS", regular_checks
    assert bold_checks["differs-from-serif-fallback"]["status"] == "FAIL", bold_checks
    assert bold_checks["differs-from-monospace-fallback"]["status"] == "FAIL", bold_checks


def test_bold_run_passes_when_the_bold_face_has_every_sample_glyph(make_font, tmp_path):
    _, bold, css = delivery_of(make_font, tmp_path / "delivery", letter_glyphs())

    checks = verify_browser(bold, FAMILY, "o", font_face_css=css.read_text(), css_dir=css.parent)

    for check in checks:
        assert check["status"] == "PASS", check


def test_stylesheet_file_with_the_same_name_but_other_bytes_fails_naming_both(make_font, tmp_path):
    # A stale copy of the font sits next to fonts.css under the same file name.
    font = make_font(letter_glyphs(), version="2.000")["woff2"]
    stale = make_font(letter_glyphs(), version="1.000")["woff2"]
    assert font.name == stale.name
    delivery = tmp_path / "delivery"
    delivery.mkdir()
    shutil.copyfile(stale, delivery / stale.name)
    css = delivery / "fonts.css"
    css.write_text(face_rule(stale.name, 400))

    with pytest.raises(ValueError) as error:
        verify_browser(font, FAMILY, SAMPLE, font_face_css=css.read_text(), css_dir=css.parent)
    result = run_cli(font, FAMILY, SAMPLE, "--css", css)

    assert str(font) in str(error.value) and str(delivery / stale.name) in str(error.value)
    assert result.returncode == 2
    assert str(font) in result.stderr and str(delivery / stale.name) in result.stderr


def test_stylesheet_file_that_is_a_byte_identical_copy_passes(make_font, tmp_path):
    font = make_font(letter_glyphs())["woff2"]
    delivery = tmp_path / "delivery"
    delivery.mkdir()
    shutil.copyfile(font, delivery / font.name)
    css = delivery / "fonts.css"
    css.write_text(face_rule(font.name, 400))

    result = run_cli(font, FAMILY, SAMPLE, "--css", css)

    assert result.returncode == 0, (result.stdout, result.stderr)


def rejected_stylesheets(font_name, outside):
    """(test id, stylesheet, the url the error must name) for every url the script refuses."""
    return [
        ("parent folder", face_rule(f"../{font_name}", 400), f"../{font_name}"),
        ("escaped parent folder", face_rule(f"%2e%2e/{font_name}", 400), f"%2e%2e/{font_name}"),
        ("symlink out of the folder", face_rule("link.woff2", 400), "link.woff2"),
        ("file scheme", face_rule(f"file://{outside}", 400), f"file://{outside}"),
        ("scheme-relative", face_rule("//host/x.woff2", 400), "//host/x.woff2"),
        ("data url", face_rule("data:font/woff2;base64,AAAA", 400), "data:font/woff2;base64,AAAA"),
        ("absolute path", face_rule(str(outside), 400), str(outside)),
        ("drive letter", face_rule("C:/fonts/x.woff2", 400), "C:/fonts/x.woff2"),
        (
            "uppercase URL",
            f'@font-face {{ font-family: "{FAMILY}"; src: URL("https://x/a.woff2") format("woff2"); }}',
            "https://x/a.woff2",
        ),
        ("import string", f'@import "other.css";\n{face_rule(font_name, 400)}', "other.css"),
        ("import url", f"@import url(other.css);\n{face_rule(font_name, 400)}", "other.css"),
        ("uppercase import", f'@IMPORT "other.css";\n{face_rule(font_name, 400)}', "other.css"),
    ]


def rejection_setup(make_font, tmp_path):
    """A font in a delivery folder, with other.css beside it and link.woff2 pointing out of the folder."""
    font = make_font(letter_glyphs())["woff2"]
    delivery = tmp_path / "delivery"
    delivery.mkdir()
    shutil.copyfile(font, delivery / font.name)
    (delivery / "other.css").write_text("")
    outside = tmp_path / "outside.woff2"
    shutil.copyfile(font, outside)
    (delivery / "link.woff2").symlink_to(outside)
    return delivery / font.name, delivery, outside


REJECTION_IDS = [case[0] for case in rejected_stylesheets("x", Path("/x"))]


@pytest.mark.parametrize("case", REJECTION_IDS)
def test_stylesheet_url_that_is_not_a_file_in_its_folder_is_refused(make_font, tmp_path, case):
    font, delivery, outside = rejection_setup(make_font, tmp_path)
    _, css, url = next(c for c in rejected_stylesheets(font.name, outside) if c[0] == case)

    with pytest.raises(ValueError) as error:
        verify_browser(font, FAMILY, SAMPLE, font_face_css=css, css_dir=delivery)

    assert repr(url) in str(error.value)


@pytest.mark.parametrize("case", REJECTION_IDS)
def test_cli_stylesheet_url_that_is_not_a_file_in_its_folder_exits_two(make_font, tmp_path, case):
    font, delivery, outside = rejection_setup(make_font, tmp_path)
    _, css, url = next(c for c in rejected_stylesheets(font.name, outside) if c[0] == case)
    css_path = delivery / "fonts.css"
    css_path.write_text(css)

    result = run_cli(font, FAMILY, SAMPLE, "--css", css_path)

    assert result.returncode == 2, (result.stdout, result.stderr)
    assert repr(url) in result.stderr


def test_oblique_face_without_italic_in_its_name_is_italic_in_the_check_and_the_specimen(make_font, tmp_path):
    # An oblique face: a slant angle, but no "Italic" in the style name, so no fsSelection italic bit.
    font = make_font(letter_glyphs(), style="Oblique", italic_angle=-10)["woff2"]
    assert not TTFont(str(font))["OS/2"].fsSelection & 0x01

    check = by_id(verify_browser(font, FAMILY, SAMPLE))["style-maps-weight-and-style"]
    page = make_specimen([font], FAMILY, "text", tmp_path / "pages" / "text.html", ["HoH"]).read_text()

    assert font_weight_and_style(font) == ("400", "italic")
    assert check["status"] == "PASS", check
    assert "italic" in check["expected"]
    assert "font-style: italic" in page


def test_stylesheet_path_in_a_subfolder_is_resolved_from_the_stylesheet(make_font, tmp_path):
    font = make_font(letter_glyphs())["woff2"]
    (tmp_path / "site" / "fonts").mkdir(parents=True)
    shutil.copyfile(font, tmp_path / "site" / "fonts" / font.name)
    css = tmp_path / "site" / "fonts.css"
    css.write_text(face_rule(f"fonts/{font.name}", 400))

    result = run_cli(tmp_path / "site" / "fonts" / font.name, FAMILY, SAMPLE, "--css", css)

    assert result.returncode == 0, (result.stdout, result.stderr)


def test_stylesheet_naming_a_missing_file_fails_loudly(make_font, tmp_path):
    font = make_font(letter_glyphs())["woff2"]
    css = face_rule(font.name, 400) + "\n" + face_rule("Gone-Bold.woff2", 700)

    with pytest.raises(FileNotFoundError, match="Gone-Bold.woff2"):
        verify_browser(font, FAMILY, SAMPLE, font_face_css=css)


def test_cli_stylesheet_naming_a_missing_file_exits_two(make_font, tmp_path):
    font = make_font(letter_glyphs())["woff2"]
    css = font.parent / "fonts.css"
    css.write_text(face_rule(font.name, 400) + "\n" + face_rule("Gone-Bold.woff2", 700))

    result = run_cli(font, FAMILY, SAMPLE, "--css", css)

    assert result.returncode == 2
    assert "Gone-Bold.woff2" in result.stderr


def test_font_loads_fails_when_the_stylesheet_does_not_load_the_font_under_test(make_font, tmp_path):
    regular, bold, css = two_face_delivery(make_font, tmp_path / "delivery")
    only_bold = face_rule(bold.name, 700)

    checks = by_id(verify_browser(regular, FAMILY, SAMPLE, font_face_css=only_bold, css_dir=css.parent))

    assert checks["font-loads"]["status"] == "FAIL"
    assert regular.name in checks["font-loads"]["actual"]


def test_file_name_with_url_special_characters_loads(make_font, tmp_path):
    font = make_font(letter_glyphs())["woff2"]
    odd = tmp_path / 'Odd "name" (1).woff2'
    shutil.copyfile(font, odd)

    checks = verify_browser(odd, FAMILY, SAMPLE)

    for check in checks:
        assert check["status"] == "PASS", check


def test_missing_chrome_raises_with_the_path_tried(make_font):
    font = make_font(letter_glyphs())

    with pytest.raises(FileNotFoundError, match="/nonexistent"):
        verify_browser(font["woff2"], FAMILY, SAMPLE, chrome="/nonexistent")


def test_chrome_env_var_is_used_when_no_argument(make_font, monkeypatch):
    font = make_font(letter_glyphs())
    monkeypatch.setenv("CHROME", "/nonexistent-from-env")

    with pytest.raises(FileNotFoundError, match="/nonexistent-from-env"):
        verify_browser(font["woff2"], FAMILY, SAMPLE)


def run_cli(*args):
    return subprocess.run([sys.executable, "-I", SCRIPT, *map(str, args)], check=False, capture_output=True, text=True)


def test_cli_prints_json_and_exits_zero_when_clean(make_font):
    font = make_font(letter_glyphs())

    result = run_cli(font["woff2"], FAMILY, SAMPLE)

    assert result.returncode == 0, result.stderr
    assert [c["id"] for c in json.loads(result.stdout)] == CHECK_IDS


def test_cli_exits_one_on_failure(make_font):
    font = make_font(letter_glyphs())

    result = run_cli(font["woff2"], "Not The Family", SAMPLE)

    assert result.returncode == 1
    assert by_id(json.loads(result.stdout))["fonts-check-true"]["status"] == "FAIL"


def test_cli_css_option_tests_the_given_stylesheet(make_font, tmp_path):
    font = make_font(letter_glyphs())
    name = font["woff2"].name
    # The stylesheets sit next to the font, as a delivered fonts.css does.
    good = font["woff2"].parent / "good.css"
    good.write_text(f'@font-face {{ font-family: "{FAMILY}"; src: url("{name}") format("woff2"); font-weight: 400; }}')
    wrong = font["woff2"].parent / "wrong.css"
    wrong.write_text(f'@font-face {{ font-family: "{FAMILY}"; src: url("{name}") format("woff2"); font-weight: 700; }}')

    passed = run_cli(font["woff2"], FAMILY, SAMPLE, "--css", good)
    failed = run_cli(font["woff2"], FAMILY, SAMPLE, "--css", wrong)

    assert passed.returncode == 0, passed.stderr
    assert failed.returncode == 1, failed.stderr
    check = by_id(json.loads(failed.stdout))["style-maps-weight-and-style"]
    assert check["status"] == "FAIL" and "700" in check["actual"]


def test_cli_css_option_without_a_readable_file_exits_two(make_font, tmp_path):
    font = make_font(letter_glyphs())

    no_path = run_cli(font["woff2"], FAMILY, SAMPLE, "--css")
    missing = run_cli(font["woff2"], FAMILY, SAMPLE, "--css", tmp_path / "nope.css")

    assert no_path.returncode == 2
    assert "--css" in no_path.stderr
    assert missing.returncode == 2
    assert "nope.css" in missing.stderr


def test_specimen_kinds_reference_the_font_and_items(make_font, tmp_path):
    font = make_font(letter_glyphs())
    pages = tmp_path / "pages"
    pages.mkdir()

    text = make_specimen([font["woff2"]], FAMILY, "text", pages / "text.html", ["HoH oHo"])
    pairs = make_specimen([font["woff2"]], FAMILY, "pairs", pages / "pairs.html", ["Ho", "oH"])
    grid = make_specimen([font["woff2"]], FAMILY, "symbols-grid", pages / "grid.html", ["Ho"])

    for page in (text, pairs, grid):
        html = page.read_text()
        assert "@font-face" in html
        # The font is referenced by a relative path, so the page works from its own folder.
        assert "../out0/" in html
        assert str(tmp_path) not in html
    text_html = text.read_text()
    for size in ("12px", "16px", "48px"):
        assert size in text_html
    assert "font-kerning: normal" in pairs.read_text()
    assert "U+0048" in grid.read_text() and "U+006F" in grid.read_text()


def test_specimen_rejects_unknown_kind(make_font, tmp_path):
    font = make_font(letter_glyphs())

    with pytest.raises(ValueError, match="poster"):
        make_specimen([font["woff2"]], FAMILY, "poster", tmp_path / "x.html", ["H"])


def test_shoot_writes_a_png_of_the_specimen(make_font, tmp_path):
    font = make_font(symbol_glyphs(), family="Test Symbols")
    page = make_specimen([font["woff2"]], "Test Symbols", "symbols-grid", tmp_path / "grid.html", ["\ue000"])
    png = tmp_path / "grid.png"

    result = subprocess.run(
        ["bash", str(SHOOT), str(page), str(png), "600", "400"], check=False, capture_output=True, text=True
    )

    assert result.returncode == 0, result.stderr
    assert png.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_shoot_fails_when_the_page_is_missing(tmp_path):
    result = subprocess.run(
        ["bash", str(SHOOT), str(tmp_path / "nope.html"), str(tmp_path / "out.png"), "600", "400"],
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode != 0
    assert "nope.html" in result.stderr
    assert not (tmp_path / "out.png").exists()
