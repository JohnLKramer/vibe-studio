import json
import runpy
import shutil
import subprocess
from pathlib import Path

import pytest

from verify_svg import verify

SKILL = Path(__file__).resolve().parent.parent


def test_mini_card_example_passes_its_own_checks(tmp_path):
    gen = tmp_path / "make_graphic.py"
    shutil.copy(SKILL / "examples" / "mini-card" / "make_graphic.py", gen)
    ns = runpy.run_path(str(gen))
    svg = tmp_path / "card.svg"
    svg.write_text(ns["build"]())
    results = verify(svg, {"pip": 6})
    assert [r for r in results if r["result"] == "FAIL"] == []


@pytest.mark.skipif(not Path("/Applications/Google Chrome.app").exists(), reason="needs Google Chrome")
def test_render_script_makes_png_of_exact_size(tmp_path):
    svg = SKILL / "examples" / "mini-card" / "build" / "six-of-hearts.svg"
    out = tmp_path / "o.png"
    subprocess.run(["bash", str(SKILL / "scripts" / "render.sh"), str(svg), str(out), "250", "350"], check=True)
    from PIL import Image
    assert Image.open(out).size == (250, 350)
