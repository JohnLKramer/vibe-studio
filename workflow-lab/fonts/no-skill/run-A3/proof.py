"""Render a PNG proof of a built font file with FreeType (via Pillow).

Usage: .venv/bin/python proof.py dist/FerriteMono-Regular.otf proof-otf.png
"""

import sys

from PIL import Image, ImageDraw, ImageFont

LINES = [
    "ABCDEFGHIJKLM",
    "NOPQRSTUVWXYZ",
    "abcdefghijklm",
    "nopqrstuvwxyz",
    "0123456789",
    "Il1 O0o rnm gq9 S5s Z2z",
    "cd bin 0x1F ls tmp",
]


def main(font_path, out_path):
    big = ImageFont.truetype(font_path, 96)
    small = ImageFont.truetype(font_path, 14)
    w, lh = 1400, 120
    img = Image.new("L", (w, lh * len(LINES) + 140), 255)
    d = ImageDraw.Draw(img)
    asc, _ = big.getmetrics()
    for i, text in enumerate(LINES):
        y = 20 + i * lh
        base = y + asc
        cap = base - 700 * 96 / 1000
        xh = base - 520 * 96 / 1000
        for gy in (base, cap, xh):
            d.line([(0, gy), (w, gy)], fill=200)
        d.text((20, y), text, font=big, fill=0)
    y = 20 + len(LINES) * lh
    d.text((20, y), "14px The quick brown fox jumps over the lazy dog 0123456789", font=small, fill=0)
    d.text((20, y + 30), "14px THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG", font=small, fill=0)
    img.save(out_path)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
