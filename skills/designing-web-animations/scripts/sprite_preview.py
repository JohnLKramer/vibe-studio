"""Write an HTML page that previews sprite frames for human review.

Usage: python3 -I sprite_preview.py OUT.html BG_COLOR WIDTH_PX FRAME [FRAME ...]

BG_COLOR is the site's real background (e.g. "#0f1a2b"). WIDTH_PX is the
sprite's on-screen width from the Visual Inventory's Look cell. Each frame is
shown at that width and enlarged 4x (capped at 640px), followed by a loop of
all frames at 8 fps. Use the source files (SVG, or PNG/WebP with
transparency) so the background shows through. Frame paths are written
relative to OUT.html so the page works when opened from disk.
"""

import html
import json
import os
import sys


def main() -> None:
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    out, bg, width, frames = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
    if not width.isdigit() or int(width) <= 0:
        sys.exit(f"WIDTH_PX must be a positive integer, got {width!r}")
    missing = [f for f in frames if not os.path.isfile(f)]
    if missing:
        sys.exit(f"Frame files not found: {missing}")

    w = int(width)
    big = min(w * 4, 640)
    base = os.path.dirname(os.path.abspath(out))
    srcs = [os.path.relpath(os.path.abspath(f), base) for f in frames]
    cells = "\n".join(
        f'<figure><img style="width:{w}px" src="{html.escape(s)}">'
        f'<img style="width:{big}px" src="{html.escape(s)}">'
        f"<figcaption>{html.escape(os.path.basename(s))}</figcaption></figure>"
        for s in srcs
    )
    page = f"""<!doctype html>
<meta charset="utf-8">
<title>Sprite review</title>
<style>
  body {{ background: {html.escape(bg)}; color: #ccc; font: 14px system-ui; margin: 24px; }}
  .row {{ display: flex; flex-wrap: wrap; gap: 32px; align-items: flex-end; }}
  figure {{ margin: 0; display: flex; flex-direction: column; gap: 8px; align-items: flex-start; }}
</style>
<h2>Loop at on-screen size ({w}px, 8 fps)</h2>
<img id="loop" style="width:{w}px" src="{html.escape(srcs[0])}">
<h2>Frames (on-screen size, then enlarged)</h2>
<div class="row">{cells}</div>
<script>
  const frames = {json.dumps(srcs)};
  let i = 0;
  setInterval(() => {{ i = (i + 1) % frames.length; document.getElementById("loop").src = frames[i]; }}, 125);
</script>
"""
    with open(out, "w") as fh:
        fh.write(page)
    print(os.path.abspath(out))


if __name__ == "__main__":
    main()
