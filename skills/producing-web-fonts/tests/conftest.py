import json
import sys
from pathlib import Path

import pytest

# Tests run with `python -I`, which leaves the working directory off sys.path.
# Put the skill's scripts/ directory on it so tests can import the scripts.
SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))


def square(x_min, y_min, x_max, y_max, clockwise=True):
    """A rectangle contour. Clockwise is the TrueType direction for an outer contour."""
    points = [[x_min, y_min, True], [x_min, y_max, True], [x_max, y_max, True], [x_max, y_min, True]]
    return points if clockwise else list(reversed(points))


@pytest.fixture
def make_font(tmp_path):
    """Compile a small test font from a glyph dict and return {"ttf": Path, "woff2": Path}."""
    from compile_font import compile_font

    counter = iter(range(1000))

    def build(
        glyphs,
        family="Test Fixture",
        style="Regular",
        weight=400,
        italic_angle=0,
        fs_type=0,
        copyright="Test copyright",
        license="Test license",
        version="1.000",
    ):
        index = next(counter)
        source = {
            "family": family,
            "style": style,
            "unitsPerEm": 1000,
            "ascender": 800,
            "descender": -200,
            "weight": weight,
            "italicAngle": italic_angle,
            "fsType": fs_type,
            "copyright": copyright,
            "license": license,
            "version": version,
            "glyphs": {".notdef": {"unicode": None, "advance": 600, "contours": [square(100, 0, 500, 700)]}, **glyphs},
            "kerning": [],
        }
        src = tmp_path / f"font{index}.json"
        src.write_text(json.dumps(source))
        return compile_font(src, tmp_path / f"out{index}")

    return build
