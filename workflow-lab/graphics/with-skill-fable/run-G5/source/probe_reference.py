"""Read positions and colors from the reference photo.

Run: uv run --no-project --isolated --with pillow==13.0.0 --with numpy==2.5.5 python -I source/probe_reference.py
Prints the card and inner-frame boxes and a palette, and writes crops to reference/crops/.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
im = Image.open(ROOT / "reference" / "reference.png").convert("RGB")
a = np.asarray(im).astype(int)
H, W, _ = a.shape
lum = a.mean(axis=2)


def runs(mask):
    """Start and end of each run of True in a 1-D mask."""
    idx = np.where(mask)[0]
    if len(idx) == 0:
        return []
    out, s, p = [], idx[0], idx[0]
    for i in idx[1:]:
        if i != p + 1:
            out.append((s, p))
            s = i
        p = i
    out.append((s, p))
    return out


def zoom_crops():
    """Crops at 2x for counting features."""
    boxes = {"z_crown": (380, 170, 800, 290), "z_sleeve_ul": (290, 480, 500, 620), "z_stole_c": (460, 660, 580, 1050),
             "z_stole_r": (620, 490, 750, 860), "z_forearm_lr": (680, 900, 840, 1060), "z_hair": (430, 250, 790, 540),
             "z_sword_sleeve": (770, 370, 930, 540), "z_robe_r": (730, 510, 925, 900), "z_robe_l": (255, 550, 490, 1050),
             "z_hand_l": (400, 600, 580, 720), "z_hand_r": (600, 830, 760, 960), "z_sword_hand": (760, 200, 930, 400),
             "z_heart": (265, 220, 445, 450), "z_K": (130, 120, 250, 280)}
    out = ROOT / "reference" / "crops"
    out.mkdir(exist_ok=True)
    for k, (x0, y0, x1, y1) in boxes.items():
        c = im.crop((x0, y0, x1, y1))
        c.resize((c.width * 2, c.height * 2), Image.LANCZOS).save(out / f"{k}.png")
    print("zoom crops written")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "zoom":
        zoom_crops()
        sys.exit(0)
    # Card outline: bright paper against the dark background.
    for y in (400, 800, 1200, 1500):
        r = [x for x in runs(lum[y] > 140) if x[1] - x[0] > 300]
        print("card row", y, r)
    for x in (300, 600, 900):
        r = [y for y in runs(lum[:, x] > 140) if y[1] - y[0] > 300]
        print("card col", x, r)
    # Inner frame: a dark line inside the white margin. Scan from the card edge inward.
    for y in (250, 800, 1300):
        row = lum[y]
        left = [x for x in range(120, 400) if row[x] < 120]
        right = [x for x in range(800, 1060) if row[x] < 120]
        print("frame row", y, "left first dark", left[:3], "right last dark", right[-3:])
    for x in (400, 600, 800):
        col = lum[:, x]
        top = [y for y in range(60, 300) if col[y] < 120]
        bot = [y for y in range(1300, 1540) if col[y] < 120]
        print("frame col", x, "top first dark", top[:3], "bottom last dark", bot[-3:])
    pts = {"paper": (180, 600), "paper2": (1000, 900), "paper3": (600, 120), "red_heart": (340, 330),
           "red_heart2": (840, 1240), "K_red": (185, 200), "yellow": (600, 215), "yellow2": (330, 650),
           "dk_green": (560, 210), "dark_crown": (475, 225), "blue_sleeve": (840, 560), "red_robe": (520, 560),
           "green": (600, 980), "hair": (700, 420), "face": (560, 350), "frame": (258, 800), "frame2": (915, 800),
           "hatch_blue": (640, 650), "white_sleeve": (420, 560)}
    for k, p in pts.items():
        c = a[p[1], p[0]]
        print(f"{k:14s} {p}  #{c[0]:02x}{c[1]:02x}{c[2]:02x}")
    crops = {"index_tl": (120, 110, 260, 400), "crown": (380, 170, 800, 290), "face": (430, 260, 780, 520),
             "hand_sword": (760, 200, 930, 560), "left_arm": (250, 480, 620, 760), "middle": (250, 700, 930, 1100),
             "index_br": (940, 1100, 1070, 1480), "sleeve_right": (740, 380, 930, 860), "hand_lower": (600, 820, 820, 1000),
             "bottom_crown": (380, 1280, 800, 1420)}
    out = ROOT / "reference" / "crops"
    out.mkdir(exist_ok=True)
    for k, box in crops.items():
        im.crop(box).save(out / f"{k}.png")
    print("crops written to", out)
