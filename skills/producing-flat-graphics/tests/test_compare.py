import json

import pytest
from PIL import Image, ImageDraw

from compare import load, main, measure


def disc(path, offset=0, size=(200, 200)):
    im = Image.new("RGB", size, "white")
    ImageDraw.Draw(im).ellipse([40 + offset, 40, 140 + offset, 140], fill="black")
    im.save(path)


def test_identical_images_score_perfect(tmp_path):
    a = tmp_path / "a.png"
    disc(a)
    m = measure(load(a), load(a))
    assert m == {"ink_iou": 1.0, "edge_f": 1.0, "color_diff": 0.0}


def test_shifted_shape_scores_lower(tmp_path):
    a, b = tmp_path / "a.png", tmp_path / "b.png"
    disc(a)
    disc(b, offset=40)
    m = measure(load(a), load(b))
    near = tmp_path / "n.png"
    disc(near, offset=2)
    n = measure(load(a), load(near))
    assert m["ink_iou"] < 0.5 and m["color_diff"] > 0
    assert m["edge_f"] < n["edge_f"] - 0.2


def test_small_shift_within_tolerance_keeps_edges_matched(tmp_path):
    a, b = tmp_path / "a.png", tmp_path / "b.png"
    disc(a)
    disc(b, offset=2)
    assert measure(load(a), load(b))["edge_f"] > 0.9


def test_transparent_pixels_flatten_to_white(tmp_path):
    p = tmp_path / "t.png"
    Image.new("RGBA", (10, 10), (0, 0, 0, 0)).save(p)
    assert load(p).getextrema() == ((255, 255), (255, 255), (255, 255))


def test_threshold_failure_exits_1_and_writes_sheet(tmp_path, capsys):
    a, b = tmp_path / "a.png", tmp_path / "b.png"
    disc(a)
    disc(b, offset=40)
    assert main(["c", str(a), str(b), str(tmp_path / "out"), "--min-ink-iou", "0.9"]) == 1
    assert (tmp_path / "out" / "sheet.png").exists()
    assert json.loads(capsys.readouterr().out)["failed"] == ["ink_iou"]


def test_passing_threshold_exits_0(tmp_path, capsys):
    a = tmp_path / "a.png"
    disc(a)
    assert main(["c", str(a), str(a), str(tmp_path / "out"), "--min-edge-f", "0.9"]) == 0
    capsys.readouterr()


def test_aspect_mismatch_exits_2(tmp_path, capsys):
    a, b = tmp_path / "a.png", tmp_path / "b.png"
    disc(a)
    disc(b, size=(300, 200))
    assert main(["c", str(a), str(b), str(tmp_path / "out")]) == 2
    capsys.readouterr()


def test_missing_file_exits_2(tmp_path, capsys):
    assert main(["c", str(tmp_path / "x.png"), str(tmp_path / "y.png"), str(tmp_path)]) == 2
    capsys.readouterr()


def test_region_measures_only_the_box(tmp_path, capsys):
    a, b = tmp_path / "a.png", tmp_path / "b.png"
    disc(a)
    disc(b, offset=40)
    # the box over the left edge of the disc differs; a blank corner box matches exactly
    assert main(["c", str(a), str(b), str(tmp_path / "o1"), "--region", "0", "0", "30", "30", "--min-ink-iou", "0.99"]) == 0
    assert main(["c", str(a), str(b), str(tmp_path / "o2"), "--region", "30", "30", "120", "120", "--min-ink-iou", "0.99"]) == 1
    capsys.readouterr()


def test_region_outside_render_exits_2(tmp_path, capsys):
    a = tmp_path / "a.png"
    disc(a)
    assert main(["c", str(a), str(a), str(tmp_path / "o"), "--region", "150", "150", "100", "100"]) == 2
    assert main(["c", str(a), str(a), str(tmp_path / "o"), "--region", "1", "2"]) == 2
    capsys.readouterr()
