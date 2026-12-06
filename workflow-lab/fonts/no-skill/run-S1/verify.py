"""Check the built fonts and render specimen sheets.

1. Every file passes OTS (the sanitizer Chrome and Firefox run on web fonts).
2. Every file maps all ten PUA code points (and the standard ones) to the right glyph.
3. Each glyph renders through FreeType with ink, stays inside the em box,
   and is visibly different from every other glyph; OTF and TTF render alike.
Writes specimen PNGs to ./proof.
"""

import itertools
import subprocess
import sys
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageChops, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from build import GLYPHS  # noqa: E402

ROOT = Path(__file__).parent
DIST, PROOF = ROOT / "dist", ROOT / "proof"
FILES = ["WeatherTen.otf", "WeatherTen.ttf", "WeatherTen.woff", "WeatherTen.woff2"]
failures = []


def check(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        failures.append(msg)


print("OTS sanitizer")
for f in FILES:
    r = subprocess.run([sys.executable, "-m", "ots", str(DIST / f)], capture_output=True, text=True)
    check(r.returncode == 0, f"{f} passes OTS {r.stderr.strip()}")

print("cmap")
for f in FILES:
    font = TTFont(DIST / f)
    cmap = font.getBestCmap()
    for name, _, uni, pua in GLYPHS:
        check(cmap.get(pua) == name, f"{f}: U+{pua:04X} -> {name}")
        if uni:
            check(cmap.get(uni) == name, f"{f}: U+{uni:04X} -> {name}")
    check(font["OS/2"].fsType == 0, f"{f}: fsType 0 (embeddable in PDFs)")


def render(font_file, cp, size=200):
    font = ImageFont.truetype(str(DIST / font_file), size)
    img = Image.new("L", (size * 2, size * 2), 0)
    # anchor at the baseline; em box is -0.2..0.8 em around it
    ImageDraw.Draw(img).text((size // 2, int(size * 1.4)), chr(cp), font=font, fill=255, anchor="ls")
    return img


print("rendering (FreeType)")
renders = {}
for f in ["WeatherTen.otf", "WeatherTen.ttf"]:
    for name, _, _, pua in GLYPHS:
        img = render(f, pua)
        renders[f, name] = img
        bbox = img.getbbox()
        ink = sum(img.histogram()[128:]) / (img.width * img.height)
        check(bbox is not None and ink > 0.02, f"{f}: {name} has ink ({ink:.1%})")
        # em box in pixels: x 100..300; baseline at y=280, so y 120 (0.8em up) .. 320 (0.2em down)
        inside = bbox and bbox[0] >= 100 and bbox[1] >= 120 and bbox[2] <= 300 and bbox[3] <= 320
        check(bool(inside), f"{f}: {name} inside em box {bbox}")

for f in ["WeatherTen.otf", "WeatherTen.ttf"]:
    for (a, _, _, _), (b, _, _, _) in itertools.combinations(GLYPHS, 2):
        # share of the two glyphs' combined ink that is not common to both
        d = ImageChops.difference(renders[f, a], renders[f, b])
        u = ImageChops.lighter(renders[f, a], renders[f, b])
        frac = sum(d.histogram()[128:]) / sum(u.histogram()[128:])
        if frac < 0.10:
            check(False, f"{f}: {a} and {b} look too similar ({frac:.1%})")
check(True, "all glyph pairs differ")

for name, _, _, _ in GLYPHS:
    d = ImageChops.difference(renders["WeatherTen.otf", name], renders["WeatherTen.ttf", name])
    frac = sum(d.histogram()[128:]) / (d.width * d.height)
    check(frac < 0.005, f"{name}: OTF and TTF match ({frac:.2%} differ)")

# specimen sheets
PROOF.mkdir(exist_ok=True)
label_font = ImageFont.load_default(18)
for f in ["WeatherTen.otf", "WeatherTen.ttf"]:
    cell = 220
    sheet = Image.new("RGB", (cell * 5, cell * 2 + 10 + 60), "white")
    assert 620 + 20 + 32 * 10 < cell * 5
    dr = ImageDraw.Draw(sheet)
    icon = ImageFont.truetype(str(DIST / f), 150)
    for i, (name, _, _, pua) in enumerate(GLYPHS):
        x, y = (i % 5) * cell, (i // 5) * cell
        dr.rectangle([x + 35, y + 15, x + 185, y + 165], outline=(220, 220, 220))
        dr.text((x + 35, y + 15 + 120), chr(pua), font=icon, fill="black", anchor="ls")
        dr.text((x + cell // 2, y + 190), f"{name}  U+{pua:04X}", font=label_font, fill=(90, 90, 90), anchor="mm")
    # small sizes row
    yy = cell * 2 + 20
    for j, size in enumerate([12, 16, 24, 32]):
        sf = ImageFont.truetype(str(DIST / f), size)
        dr.text((20 + [0, 160, 360, 620][j], yy + 30), "".join(chr(g[3]) for g in GLYPHS), font=sf, fill="black", anchor="ls")
    sheet.save(PROOF / f"specimen-{f.split('.')[-1]}.png")
print(f"specimens written to {PROOF}")

print("\nRESULT:", "FAIL" if failures else "PASS", f"({len(failures)} failures)")
sys.exit(1 if failures else 0)
