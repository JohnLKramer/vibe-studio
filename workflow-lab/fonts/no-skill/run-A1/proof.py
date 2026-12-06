"""Rasterise the built fonts with FreeType (via Pillow) into PNG proofs."""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
OUT = os.path.join(HERE, "proofs")

LINES = [
    "ABCDEFGHIJKLM",
    "NOPQRSTUVWXYZ",
    "0123456789 #+-/:.,",
    "SHELF B-12  BIN 04",
    "LOT# 2026-0417",
    "AVATAR WAVY LT. TOYS",
]


def render(path, out, size=120):
    font = ImageFont.truetype(path, size)
    pad = 30
    lh = int(size * 1.25)
    img = Image.new("L", (1900, pad * 2 + lh * len(LINES)), 255)
    d = ImageDraw.Draw(img)
    for i, line in enumerate(LINES):
        y = pad + i * lh
        d.line([(0, y + size * 0.8), (1900, y + size * 0.8)], fill=220)  # baseline guide
        d.text((pad, y), line, font=font, fill=0, anchor="la")
    img.save(out)


def small(path, out):
    """Small sizes, as printed on a label at 180-300 dpi."""
    img = Image.new("L", (900, 260), 255)
    d = ImageDraw.Draw(img)
    y = 10
    for size in (12, 16, 20, 28, 40):
        font = ImageFont.truetype(path, size)
        d.text((10, y), "CABLE 7 / RACK 0O1I / 2026", font=font, fill=0)
        y += size + 14
    img.save(out)


def grid(path, out, chars, size=220, cols=7):
    """One glyph per cell with baseline / cap-height guides and advance box."""
    font = ImageFont.truetype(path, size)
    cw, ch = int(size * 1.05), int(size * 1.15)
    rows = (len(chars) + cols - 1) // cols
    img = Image.new("RGB", (cw * cols, ch * rows), "white")
    d = ImageDraw.Draw(img)
    for i, c in enumerate(chars):
        x0, y0 = (i % cols) * cw, (i // cols) * ch
        base = y0 + int(size * 0.85)
        cap = base - int(size * 0.70)
        d.line([(x0, base), (x0 + cw, base)], fill=(120, 170, 255))
        d.line([(x0, cap), (x0 + cw, cap)], fill=(255, 150, 150))
        adv = font.getlength(c)
        ox = x0 + (cw - adv) / 2
        d.rectangle([ox, cap - 10, ox + adv, base + 10], outline=(200, 200, 200))
        d.text((ox, base), c, font=font, fill="black", anchor="ls")
    img.save(out)


def main():
    os.makedirs(OUT, exist_ok=True)
    grid(os.path.join(FONTS, "Labelgeo-Bold.ttf"), os.path.join(OUT, "grid-letters.png"), "ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    grid(os.path.join(FONTS, "Labelgeo-Bold.ttf"), os.path.join(OUT, "grid-figures.png"), "0123456789#+-/:.,;!'()%")
    for ext in ("otf", "ttf"):
        p = os.path.join(FONTS, f"Labelgeo-Bold.{ext}")
        render(p, os.path.join(OUT, f"proof-{ext}.png"))
        small(p, os.path.join(OUT, f"small-{ext}.png"))
    print("proofs written to", OUT)


if __name__ == "__main__":
    sys.exit(main())
