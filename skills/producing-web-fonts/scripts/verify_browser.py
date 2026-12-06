"""Behavior checks for a web font: does headless Chrome load it and draw text with it.

Usage: bash scripts/run.sh verify_browser.py <font.woff2> <family> <sample> [--css FILE] [--chrome PATH]

<family> is the CSS family name the page will ask for. <sample> is the text to
measure; for a symbols-only family pass the Private Use Area characters.

By default the page declares the font with an @font-face rule built from the
font itself. To test a hand-written or delivered stylesheet instead, pass
--css FILE (from Python, the font_face_css argument, with css_dir set to the
folder the stylesheet's paths are relative to; it defaults to the font's
folder). The stylesheet may declare any number of faces. Every file it loads
through url(...) is copied, at the same relative path, next to the test page,
so each face can load. A url that names a missing file, or a path outside the
stylesheet's folder, stops the script with an error naming it, and so does any
@import. `font-loads` judges only the face whose url names the font under test,
by its file name. Every file the stylesheet loads under that name must be the
font under test itself, or a byte-identical copy of it; otherwise the script
stops with an error naming both files, so a stale copy is never tested in its
place.

The text is measured at the font's own weight and style, so in a stylesheet
with several faces each run measures its own face.

Chrome is found in this order: the --chrome argument, the CHROME environment
variable, then the standard macOS install path. If that path does not exist
the script stops with an error naming it; the checks are never skipped.

Prints the check list as JSON. Exits 0 when no check fails, 1 when any check
fails, and 2 when it cannot run (missing font, missing Chrome, bad arguments).
"""

import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

from fontTools.ttLib import TTFont

DEFAULT_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

# Behavior checks are tier 5 (format-aware tool): a real browser parses the file,
# loads it through @font-face and measures text drawn with it. Nobody reads a
# screenshot here, so tier 3 (observation) would understate what the evidence is.
TIER = 5

# Text is measured at this size. Larger sizes make width differences easier to see.
FONT_SIZE_PX = 48
# Milliseconds of page time Chrome lets pass before it dumps the DOM, so the
# font load and the measuring script finish first.
VIRTUAL_TIME_MS = 5000
# Wall-clock limit for one Chrome run. A run that takes longer is treated as broken.
CHROME_TIMEOUT_S = 60

FALLBACKS = ["serif", "monospace"]


def resolve_chrome(chrome: str | None) -> str:
    """Pick the Chrome binary and fail loudly, naming the path, if it does not exist."""
    path = chrome or os.environ.get("CHROME") or DEFAULT_CHROME
    if not Path(path).is_file():
        raise FileNotFoundError(
            f"Chrome not found at {path}. Install Google Chrome, or pass --chrome / set CHROME to its binary."
        )
    return path


def run_chrome(chrome: str, args: list[str]) -> subprocess.CompletedProcess:
    """Run headless Chrome with a fresh throwaway profile that is deleted afterwards."""
    profile = tempfile.mkdtemp(prefix="chrome-profile-")
    try:
        command = [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--no-first-run",
            "--no-default-browser-check",
            f"--user-data-dir={profile}",
            f"--virtual-time-budget={VIRTUAL_TIME_MS}",
            *args,
        ]
        result = subprocess.run(command, capture_output=True, text=True, timeout=CHROME_TIMEOUT_S, check=False)
        if result.returncode != 0:
            raise RuntimeError(f"Chrome exited {result.returncode}: {command}\n{result.stderr[-2000:]}")
        return result
    finally:
        shutil.rmtree(profile, ignore_errors=True)


def font_family_name(woff2: Path) -> str:
    """The family name stored in the font: typographic family (name ID 16), else name ID 1."""
    name = TTFont(str(woff2))["name"]
    record = name.getName(16, 3, 1, 0x409) or name.getName(1, 3, 1, 0x409)
    if record is None:
        raise ValueError(f"{woff2} has no Windows English family name (name ID 16 or 1)")
    return record.toUnicode()


# fsSelection bit 0 marks an italic face.
FS_SELECTION_ITALIC = 0x01


def font_weight_and_style(woff2: Path) -> tuple[str, str]:
    """The CSS font-weight and font-style the font says it is.

    The weight is OS/2 usWeightClass. The style is italic when the OS/2
    fsSelection italic bit is set or the post table's italicAngle is not zero,
    so an oblique face with no italic bit is italic too. make_specimen.py uses
    the same rule; change both together.
    """
    font = TTFont(str(woff2))
    os2 = font["OS/2"]
    italic = bool(os2.fsSelection & FS_SELECTION_ITALIC) or font["post"].italicAngle != 0
    return str(os2.usWeightClass), "italic" if italic else "normal"


def _css_string(value: str) -> str:
    if '"' in value or "\\" in value or "\n" in value:
        raise ValueError(f"family name must not contain quotes, backslashes or newlines: {value!r}")
    return f'"{value}"'


def _script_json(value) -> str:
    # JSON is valid JavaScript. Escaping "<" stops a sample from closing the <script> tag.
    return json.dumps(value).replace("<", "\\u003c")


def _page(font_face_css: str, family: str, sample: str, weight: str, style: str) -> str:
    """A page that loads the font, measures the sample, and writes the results into the DOM.

    `font_face_css` holds the @font-face rules. The page asks for `family`, so a
    caller who passes the wrong name sees the checks fail instead of a silent
    fallback. Every request, measurement and check uses `weight` and `style`,
    so when the CSS declares several faces, the face under test is the one
    measured. The page also records which face Chrome loads for that request.
    """
    # Each fallback is measured twice: alone, and behind the requested family.
    stacks = {}
    for fallback in FALLBACKS:
        stacks[f"font-{fallback}"] = f"{_css_string(family)}, {fallback}"
        stacks[fallback] = fallback
    return f"""<!doctype html>
<html><head><meta charset="utf-8">
<style>
{font_face_css}
span {{ font-size: {FONT_SIZE_PX}px; white-space: pre; }}
</style></head>
<body><div id="spans"></div><pre id="result"></pre>
<script>
const family = {_script_json(family)};
const sample = {_script_json(sample)};
const stacks = {_script_json(stacks)};
const query = "{FONT_SIZE_PX}px " + JSON.stringify(family);
const styledQuery = {_script_json(style)} + " " + {_script_json(weight)} + " " + query;
const unquote = value => value.replace(/^"|"$/g, "");
async function measure() {{
  const out = {{}};
  // Load every declared face directly, so font-loads tests the file itself
  // even when the requested family name is wrong.
  const loadErrors = [];
  for (const face of document.fonts) {{
    try {{
      await face.load();
      loadErrors.push(null);
    }} catch (error) {{
      loadErrors.push(String(error));
    }}
  }}
  await document.fonts.load(query, sample);
  await document.fonts.ready;
  out.faces = [...document.fonts].map((f, i) => ({{family: unquote(f.family), status: f.status, error: loadErrors[i]}}));
  // The @font-face rules as Chrome parsed them, so each can be matched to its file.
  // Chrome lists the faces of document.fonts in the same order as these rules.
  out.rules = [];
  for (const sheet of document.styleSheets) {{
    for (const rule of sheet.cssRules) {{
      if (rule instanceof CSSFontFaceRule) {{
        out.rules.push({{
          family: unquote(rule.style.getPropertyValue("font-family")),
          src: rule.style.getPropertyValue("src"),
          weight: rule.style.getPropertyValue("font-weight"),
          style: rule.style.getPropertyValue("font-style"),
        }});
      }}
    }}
  }}
  // The faces Chrome picks when asked for this weight and style of the family.
  const styled = await document.fonts.load(styledQuery, sample);
  out.styled = styled.map(f => ({{family: unquote(f.family), status: f.status, weight: f.weight, style: f.style}}));
  out.check = document.fonts.check(styledQuery, sample);
  out.widths = {{}};
  for (const [key, stack] of Object.entries(stacks)) {{
    const span = document.createElement("span");
    span.style.fontFamily = stack;
    // The fallback-only spans use the same weight and style, so both widths
    // in each comparison are drawn at the face's own weight and style.
    span.style.fontWeight = {_script_json(weight)};
    span.style.fontStyle = {_script_json(style)};
    span.textContent = sample;
    document.getElementById("spans").appendChild(span);
    out.widths[key] = span.getBoundingClientRect().width;
  }}
  document.getElementById("result").textContent = JSON.stringify(out);
}}
measure().catch(error => {{
  document.getElementById("result").textContent = JSON.stringify({{scriptError: String(error)}});
}});
</script></body></html>
"""


def _check(check_id: str, expected: str, actual: str, passed: bool) -> dict:
    return {
        "id": check_id,
        "category": "behavior",
        "tier": TIER,
        "expected": expected,
        "actual": actual,
        "status": "PASS" if passed else "FAIL",
    }


def _results_from_dom(dom: str) -> dict:
    match = re.search(r'<pre id="result">(.*?)</pre>', dom, re.DOTALL)
    if not match or not match.group(1).strip():
        raise RuntimeError(f"the measuring script wrote no results; the DOM Chrome dumped was:\n{dom[:2000]}")
    results = json.loads(html.unescape(match.group(1)))
    if "scriptError" in results:
        raise RuntimeError(f"the measuring script failed in Chrome: {results['scriptError']}")
    return results


def _font_face_rule(declared: str, file_name: str, weight: str, style: str) -> str:
    """The @font-face rule for the font: its stored family name and its own weight and style."""
    return (
        f"@font-face {{ font-family: {_css_string(declared)}; "
        f'src: url("{quote(file_name)}") format("woff2"); '
        f"font-weight: {weight}; font-style: {style}; font-display: block; }}"
    )


def _css_weight(value: str) -> str:
    # Chrome may report the keyword forms; an undeclared weight is normal.
    return {"": "400", "normal": "400", "bold": "700"}.get(value, value)


def _css_style(value: str) -> str:
    # An undeclared style is normal.
    return value or "normal"


# A url(...) in CSS: quoted with " or ', or unquoted. CSS function names are
# case-insensitive, so URL(...) loads a file too.
URL_PATTERN = re.compile(r"""url\(\s*(?:"([^"]*)"|'([^']*)'|([^"')\s]+))\s*\)""", re.IGNORECASE)
# An @import, written with a plain string or with url(...). Group 1 is what it imports.
IMPORT_PATTERN = re.compile(r"""@import\s+(?:url\(\s*)?["']?([^"')\s;]*)""", re.IGNORECASE)


def _css_urls(css: str) -> list[str]:
    """Every url(...) in the CSS, as written, without its quotes."""
    return [next(group for group in match.groups() if group is not None) for match in URL_PATTERN.finditer(css)]


def _url_path(url: str) -> str:
    """The file path a url names: no query or fragment, percent-escapes decoded."""
    return unquote(urlsplit(url).path)


def _rule_loads_file(rule: dict, file_name: str) -> bool:
    return any(_url_path(url).rsplit("/", 1)[-1] == file_name for url in _css_urls(rule["src"]))


def font_files_in_css(css: str, css_dir: Path) -> list[str]:
    """The relative path of every file the CSS loads, checked to exist under css_dir.

    Raises FileNotFoundError naming the file when one is missing, and ValueError
    when the CSS has an @import (the imported sheet would not be checked), or
    when a url is absolute, has a scheme, or leaves css_dir.
    """
    for match in IMPORT_PATTERN.finditer(css):
        raise ValueError(
            f"the stylesheet imports {match.group(1)!r} with @import; put every @font-face rule in one stylesheet"
        )
    root = css_dir.resolve()
    paths = []
    for url in _css_urls(css):
        parts = urlsplit(url)
        relative = _url_path(url)
        if parts.scheme or parts.netloc or relative.startswith("/") or not relative:
            raise ValueError(f"the stylesheet loads {url!r}; only paths relative to {css_dir} can be tested")
        target = (root / relative).resolve()
        if root not in target.parents:
            raise ValueError(f"the stylesheet loads {url!r}, which is outside its folder {css_dir}")
        if not target.is_file():
            raise FileNotFoundError(f"the stylesheet loads {url!r}, but {target} does not exist")
        paths.append(relative)
    return paths


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require_font_under_test(woff2: Path, css_dir: Path, font_files: list[str]) -> None:
    """Every file the stylesheet loads under the font's file name is that font, or a byte-identical copy.

    The checks match a rule to the font by file name only, so a stale file of the
    same name next to the stylesheet would be tested in its place. Raises
    ValueError naming both files when one differs.
    """
    for relative in font_files:
        loaded = css_dir / relative
        if loaded.name != woff2.name or loaded.samefile(woff2) or _sha256(loaded) == _sha256(woff2):
            continue
        raise ValueError(
            f"the stylesheet loads {loaded}, which has the same name as the font under test {woff2} "
            "but different bytes; copy the font under test next to the stylesheet, or pass the file it loads"
        )


def check_font_loads(results: dict, file_name: str) -> dict:
    """Every @font-face rule that loads the file under test reaches status "loaded"."""
    if len(results["faces"]) != len(results["rules"]):
        raise RuntimeError(
            f"Chrome reported {len(results['faces'])} faces but {len(results['rules'])} @font-face rules, "
            "so faces cannot be matched to their files"
        )
    faces = [face for face, rule in zip(results["faces"], results["rules"]) if _rule_loads_file(rule, file_name)]
    statuses = [face["status"] for face in faces]
    errors = [face["error"] for face in faces if face["error"]]
    error_note = f"; load errors: {errors}" if errors else ""
    return _check(
        "font-loads",
        f'every @font-face rule that loads {file_name} reaches status "loaded" in Chrome',
        f"statuses of the faces that load {file_name}: {statuses or 'no rule loads it'}{error_note}",
        bool(statuses) and all(status == "loaded" for status in statuses),
    )


def check_style_mapping(results: dict, family: str, file_name: str, weight: str, style: str) -> dict:
    """The @font-face rule for the file declares the font's own weight and style, and
    Chrome, asked for that weight and style of the family, loads a face that has them."""
    rules = [rule for rule in results["rules"] if _rule_loads_file(rule, file_name)]
    declared = [(_css_weight(rule["weight"]), _css_style(rule["style"])) for rule in rules]
    styled = [(face["status"], _css_weight(face["weight"]), _css_style(face["style"])) for face in results["styled"]]
    rule_ok = declared == [(weight, style)]
    face_ok = bool(styled) and all(face == ("loaded", weight, style) for face in styled)
    return _check(
        "style-maps-weight-and-style",
        f"the @font-face rule for {file_name} declares font-weight {weight} and font-style {style} "
        "(from OS/2 usWeightClass, and the italic flag or a non-zero italic angle), "
        f'and asking for {style} {weight} "{family}" '
        "loads a face with that weight and style",
        f"rules for {file_name} declare (weight, style): {declared or 'none'}; "
        f"faces Chrome loaded (status, weight, style): {styled or 'none'}",
        rule_ok and face_ok,
    )


def verify_browser(
    woff2: Path,
    family: str,
    sample: str,
    chrome: str | None = None,
    font_face_css: str | None = None,
    css_dir: Path | None = None,
) -> list[dict]:
    woff2 = Path(woff2)
    if not woff2.is_file():
        raise FileNotFoundError(f"font file not found: {woff2}")
    if not sample:
        raise ValueError("sample text must not be empty")
    chrome_path = resolve_chrome(chrome)
    declared = font_family_name(woff2)
    weight, style = font_weight_and_style(woff2)
    if font_face_css is None:
        font_face_css = _font_face_rule(declared, woff2.name, weight, style)
    css_dir = woff2.parent if css_dir is None else Path(css_dir)
    font_files = font_files_in_css(font_face_css, css_dir)
    require_font_under_test(woff2, css_dir, font_files)

    with tempfile.TemporaryDirectory(prefix="verify-browser-") as tmp:
        # Every file the stylesheet loads sits at the same relative path from the
        # page as from the stylesheet, so each url(...) loads as written.
        for relative in font_files:
            target = Path(tmp) / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(css_dir / relative, target)
        page = Path(tmp) / "page.html"
        page.write_text(_page(font_face_css, family, sample, weight, style), encoding="utf-8")
        dom = run_chrome(chrome_path, ["--dump-dom", page.as_uri()]).stdout
    results = _results_from_dom(dom)

    checks = [check_font_loads(results, woff2.name)]

    # document.fonts.check also returns true when no face has the family at all,
    # because nothing is left to load. So the check also needs a loaded face whose
    # family is exactly the requested name.
    matching = [face["status"] for face in results["faces"] if face["family"] == family]
    checks.append(
        _check(
            "fonts-check-true",
            f'document.fonts.check("{style} {weight} {FONT_SIZE_PX}px \\"{family}\\"") is true '
            f'and a face named "{family}" is loaded',
            f'check returned {str(results["check"]).lower()}; faces named "{family}": {matching or "none"}',
            results["check"] is True and "loaded" in matching,
        )
    )

    checks.extend(compare_widths(family, results["widths"]))
    checks.append(check_style_mapping(results, family, woff2.name, weight, style))
    return checks


def compare_widths(family: str, widths: dict) -> list[dict]:
    """One check per fallback: the sample in the font must not be as wide as in that fallback.

    `widths` holds the measured widths the page writes: "font-<fallback>" is the
    sample in the requested family with that fallback behind it, "<fallback>" is
    the sample in the fallback alone. The page measures both at the font's own
    weight and style. Each fallback is judged on its own, so a width that
    happens to match one fallback fails only that fallback's check.
    """
    checks = []
    for fallback in FALLBACKS:
        ours, theirs = widths[f"font-{fallback}"], widths[fallback]
        checks.append(
            _check(
                f"differs-from-{fallback}-fallback",
                f'the sample is a different width in "{family}" than in plain {fallback}, '
                "both at the font's own weight and style",
                f"{ours:.2f}px in the font, {theirs:.2f}px in {fallback}",
                abs(ours - theirs) > 0.01,
            )
        )
    return checks


USAGE = "usage: verify_browser.py <font.woff2> <family> <sample> [--css FILE] [--chrome PATH]"


def _take_option(argv: list[str], flag: str) -> tuple[list[str], str | None]:
    """Remove `flag VALUE` from argv and return the rest and VALUE. Raise ValueError if VALUE is missing."""
    if flag not in argv:
        return argv, None
    at = argv.index(flag)
    if at + 1 >= len(argv):
        raise ValueError(f"{flag} needs a path")
    return argv[:at] + argv[at + 2 :], argv[at + 1]


def main(argv: list[str]) -> int:
    try:
        argv, chrome = _take_option(argv, "--chrome")
        argv, css_path = _take_option(argv, "--css")
    except ValueError as error:
        print(f"{error}\n{USAGE}", file=sys.stderr)
        return 2
    if len(argv) != 3:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        # A missing CSS file raises here, inside the try, so it exits 2 like any other input error.
        css = None if css_path is None else Path(css_path).read_text(encoding="utf-8")
        css_dir = None if css_path is None else Path(css_path).parent
        checks = verify_browser(Path(argv[0]), argv[1], argv[2], chrome=chrome, font_face_css=css, css_dir=css_dir)
    except Exception:  # noqa: BLE001
        # Exit 1 means "a check failed", so a crash must not exit 1 too.
        traceback.print_exc()
        print(f"ERROR: verify_browser.py could not check {argv[0]}", file=sys.stderr)
        return 2
    print(json.dumps(checks, indent=2))
    return 1 if any(check["status"] == "FAIL" for check in checks) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
