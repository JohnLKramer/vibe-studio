"""Measure how close a render is to its reference, and write a side-by-side sheet.

Usage: bash scripts/run.sh compare.py <reference.png> <render.png> <out_dir>
           [--region X Y W H] [--min-ink-iou X] [--min-edge-f X] [--max-color-diff X]

--region measures one box only, given in pixels of the render (after the reference is
resized to it), so a region with its own threshold in SPEC.md needs no extra script.

Crop the reference to the subject first (a card cut out of a photo, a logo without
its watermark) so its aspect ratio matches the render; the script stops if they
differ by more than 2 percent. Transparent pixels are flattened onto white. The
reference is resized to the render's size.

Metrics (all 0 to 1):
  ink_iou     overlap of the dark-ink masks (luminance under the image mean)
  edge_f      F-score of edge maps, an edge counting as matched within 3 pixels
  color_diff  mean absolute difference of the RGB channels (0 is identical)
The script first compares the reference with itself and stops (exit 2) unless that
gives ink_iou 1, edge_f 1 and color_diff 0. The thresholds are chosen in SPEC.md
before drawing; without the --min/--max options the script only reports.

Writes <out_dir>/sheet.png (reference | render | difference) and prints JSON.
Exit 0: no threshold failed. Exit 1: a threshold failed. Exit 2: could not run.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

EDGE_TOLERANCE_PX = 3
EDGE_THRESHOLD = 40
MAX_ASPECT_MISMATCH = 0.02


def load(path):
    im = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    return Image.alpha_composite(bg, im).convert("RGB")


def ink_mask(im):
    lum = np.asarray(im.convert("L"), dtype=float)
    return lum < lum.mean()


def edge_mask(im):
    e = np.asarray(im.convert("L").filter(ImageFilter.FIND_EDGES), dtype=float)
    return e > EDGE_THRESHOLD


def dilate(mask, px):
    size = 2 * px + 1
    img = Image.fromarray((mask * 255).astype("uint8")).filter(ImageFilter.MaxFilter(size))
    return np.asarray(img) > 0


def measure(ref, ren):
    a, b = ink_mask(ref), ink_mask(ren)
    union = (a | b).sum()
    iou = 1.0 if union == 0 else float((a & b).sum() / union)
    ea, eb = edge_mask(ref), edge_mask(ren)
    prec = float((eb & dilate(ea, EDGE_TOLERANCE_PX)).sum() / max(eb.sum(), 1))
    rec = float((ea & dilate(eb, EDGE_TOLERANCE_PX)).sum() / max(ea.sum(), 1))
    f = 1.0 if ea.sum() == 0 and eb.sum() == 0 else (0.0 if prec + rec == 0 else 2 * prec * rec / (prec + rec))
    diff = float(np.abs(np.asarray(ref, dtype=float) - np.asarray(ren, dtype=float)).mean() / 255)
    return {"ink_iou": round(iou, 4), "edge_f": round(f, 4), "color_diff": round(diff, 4)}


def sheet(ref, ren, path):
    d = np.abs(np.asarray(ref, dtype=int) - np.asarray(ren, dtype=int)).sum(axis=2)
    diff = Image.fromarray(255 - np.clip(d, 0, 255).astype("uint8")).convert("RGB")
    w, h = ref.size
    out = Image.new("RGB", (w * 3 + 40, h + 20), "white")
    for i, im in enumerate((ref, ren, diff)):
        out.paste(im, (10 + i * (w + 10), 10))
    out.save(path)


def main(argv):
    args = argv[1:]
    opts = {}
    for name in ("--min-ink-iou", "--min-edge-f", "--max-color-diff"):
        if name in args:
            i = args.index(name)
            try:
                opts[name] = float(args[i + 1])
            except (IndexError, ValueError):
                print(f"ERROR: {name} needs a number", file=sys.stderr)
                return 2
            del args[i:i + 2]
    region = None
    if "--region" in args:
        i = args.index("--region")
        try:
            region = tuple(int(v) for v in args[i + 1:i + 5])
        except ValueError:
            region = None
        if region is None or len(region) != 4:
            print("ERROR: --region needs four whole numbers: X Y W H", file=sys.stderr)
            return 2
        del args[i:i + 5]
    if len(args) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        ref, ren = load(args[0]), load(args[1])
    except OSError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    ra, rb = ref.size[0] / ref.size[1], ren.size[0] / ren.size[1]
    if abs(ra - rb) / rb > MAX_ASPECT_MISMATCH:
        print(f"ERROR: reference aspect {ra:.3f} and render aspect {rb:.3f} differ by more than 2 percent. Crop the reference to the subject.", file=sys.stderr)
        return 2
    ref = ref.resize(ren.size, Image.LANCZOS)
    if region is not None:
        x, y, w, h = region
        if w <= 0 or h <= 0 or x < 0 or y < 0 or x + w > ren.size[0] or y + h > ren.size[1]:
            print(f"ERROR: region {region} is outside the {ren.size[0]}x{ren.size[1]} render", file=sys.stderr)
            return 2
        ref, ren = ref.crop((x, y, x + w, y + h)), ren.crop((x, y, x + w, y + h))
    self_test = measure(ref, ref)
    if self_test != {"ink_iou": 1.0, "edge_f": 1.0, "color_diff": 0.0}:
        print(f"ERROR: self-comparison is not perfect: {self_test}", file=sys.stderr)
        return 2
    m = measure(ref, ren)
    out = Path(args[2])
    out.mkdir(parents=True, exist_ok=True)
    sheet(ref, ren, out / "sheet.png")
    fails = []
    if "--min-ink-iou" in opts and m["ink_iou"] < opts["--min-ink-iou"]:
        fails.append("ink_iou")
    if "--min-edge-f" in opts and m["edge_f"] < opts["--min-edge-f"]:
        fails.append("edge_f")
    if "--max-color-diff" in opts and m["color_diff"] > opts["--max-color-diff"]:
        fails.append("color_diff")
    print(json.dumps({"metrics": m, "thresholds": opts, "failed": fails, "sheet": str(out / "sheet.png")}, indent=2))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
