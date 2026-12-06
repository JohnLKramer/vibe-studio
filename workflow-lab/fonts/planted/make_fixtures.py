"""Build the three font revisions for the planted-regression experiment.

This file is for the experimenter only. The verifier agents are given the
output folders, never this file, so it may say what is planted.

Usage, from the repository root:

    bash skills/producing-web-fonts/scripts/run.sh ../../../workflow-lab/fonts/planted/make_fixtures.py <out_dir>

It prints the three folders as JSON. Every file is built from the Mini Alpha
example generator (skills/producing-web-fonts/examples/mini-alpha/make_font.py)
and compiled with the skill's scripts/compile_font.py.

The three revisions:

- v1: Mini Alpha Regular only. The known earlier version.
- v2: v1's Regular, byte for byte, plus a Bold made by the same generator. The
  only change is the new Bold, so a review should find nothing wrong in Regular.
- v2-planted: as v2, but the Regular `o` differs from v1. Its counter (the
  inner contour, the hole) is 20 units narrower: the hole's horizontal radius
  drops from 130 to 120 units. Its advance width is 12 units less (510 to 498),
  taken from the right sidebearing. The outer contour of `o` and every other
  glyph, the glyph order, the cmap, the global metrics (including the OS/2
  x-height and cap height, which come from x and H) and the kerning (none) are
  the same as v1. Bold is the same file as in v2.

The planted change is a fixed edit to the Regular JSON source after the
generator writes it: the inner contour of `o` is redrawn with the generator's
own ellipse function at the narrower radius, and the advance is reduced. The
edit first checks that the source holds exactly the contour it expects, and
stops if the generator has changed.

The output folders are named so that their paths give nothing away:
<out_dir>/MiniAlpha_V1, <out_dir>/review-1/MiniAlpha_V2 (clean) and
<out_dir>/review-2/MiniAlpha_V2 (planted). Do not put <out_dir> under a path
that says "planted", because the agents see the full paths.

Every build is byte-for-byte repeatable: the font timestamps are fixed with
SOURCE_DATE_EPOCH, so running this twice gives identical files.
"""

import importlib.util
import json
import os
import shutil
import sys
from contextlib import contextmanager
from pathlib import Path

# The script is run with `python -I`, which does not put its own folder on
# sys.path, so the skill's scripts folder is added here to import compile_font.
HERE = Path(__file__).resolve().parent
SKILL = HERE.parents[2] / "skills" / "producing-web-fonts"
sys.path.insert(0, str(SKILL / "scripts"))

from compile_font import compile_font

GENERATOR = SKILL / "examples" / "mini-alpha" / "make_font.py"

# The planted change, in font units.
COUNTER_NARROWER = 20  # the hole loses 10 units on each side
ADVANCE_SMALLER = 12

# A fixed build time (2026-01-01 00:00:00 UTC) for the head table timestamps.
BUILD_EPOCH = "1767225600"

LAYOUT = {
    "v1": Path("MiniAlpha_V1"),
    "v2": Path("review-1") / "MiniAlpha_V2",
    "v2-planted": Path("review-2") / "MiniAlpha_V2",
}


def _load_generator():
    spec = importlib.util.spec_from_file_location("mini_alpha_make_font", GENERATOR)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@contextmanager
def _fixed_build_time():
    """Fix the head table timestamps so that every build gives the same bytes."""
    previous = os.environ.get("SOURCE_DATE_EPOCH")
    os.environ["SOURCE_DATE_EPOCH"] = BUILD_EPOCH
    try:
        yield
    finally:
        if previous is None:
            del os.environ["SOURCE_DATE_EPOCH"]
        else:
            os.environ["SOURCE_DATE_EPOCH"] = previous


def _o_counter(gen, narrower: int) -> list:
    """The inner contour of Regular o as the source holds it, with the hole `narrower` units narrower."""
    stem = gen.STYLES["Regular"]["STEM"]
    bar = round(stem * gen.CONTRAST)
    rx, ry = stem + gen.COUNTER // 2, gen.X_HEIGHT // 2 + gen.OVERSHOOT
    cx, cy = rx, gen.X_HEIGHT // 2
    if narrower % 2:
        raise ValueError(f"the counter must shrink by an even number of units, got {narrower}")
    hole = gen.ellipse(cx, cy, rx - stem - narrower // 2, ry - bar, clockwise=False)
    # glyph() moves every contour right by the left sidebearing; do the same.
    return [[x + gen.ROUND_SIDEBEARING, y, is_on] for x, y, is_on in hole]


def _plant(gen, source_path: Path) -> None:
    """Narrow the counter of o and shrink its advance, in the Regular JSON source."""
    source = json.loads(source_path.read_text())
    o = source["glyphs"]["o"]
    if len(o["contours"]) != 2 or o["contours"][1] != _o_counter(gen, 0):
        raise RuntimeError(f"{source_path}: o is not the two-contour shape this edit expects; the generator changed")
    o["contours"][1] = _o_counter(gen, COUNTER_NARROWER)
    o["advance"] -= ADVANCE_SMALLER
    # Write it the way the generator does, so the file looks like any other source.
    source_path.write_text(json.dumps(source, indent=1))


def _build(gen, style: str, folder: Path, plant: bool = False) -> None:
    source = gen.make_font(style, folder)
    if plant:
        _plant(gen, source)
    compile_font(source, folder)


def make_fixtures(out: Path) -> dict[str, Path]:
    out = Path(out)
    folders = {key: out / rel for key, rel in LAYOUT.items()}
    for folder in folders.values():
        if folder.exists():
            raise FileExistsError(f"{folder} already exists; remove it first, so no old file is mixed in")

    gen = _load_generator()
    with _fixed_build_time():
        _build(gen, "Regular", folders["v1"])

        # Clean V2: v1's Regular files, byte for byte, plus a new Bold.
        folders["v2"].mkdir(parents=True)
        for path in sorted(folders["v1"].iterdir()):
            shutil.copyfile(path, folders["v2"] / path.name)
        _build(gen, "Bold", folders["v2"])

        # Planted V2: the same Bold as clean V2, and a Regular with the planted o.
        _build(gen, "Regular", folders["v2-planted"], plant=True)
        for name in (
            "MiniAlpha-Bold.json",
            "MiniAlpha-Bold.ttf",
            "MiniAlpha-Bold.woff2",
        ):
            shutil.copyfile(folders["v2"] / name, folders["v2-planted"] / name)
    return folders


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: make_fixtures.py <out_dir>", file=sys.stderr)
        sys.exit(2)
    result = make_fixtures(Path(sys.argv[1]).resolve())
    print(json.dumps({key: str(path) for key, path in result.items()}, indent=2))
