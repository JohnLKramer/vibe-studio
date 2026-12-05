"""Build a contact sheet for the open-brief funnel. Usage: python3 -I make_contact_sheet.py <funnel_dir> <brief>

Reads <funnel_dir>/c*/concept.md and sketch.png. Writes <funnel_dir>/sheet/index.html.
The human picks 2 or 3 candidates by sketch and concept sentence. Picks and notes
autosave in the browser; "Copy my picks" outputs JSON to paste back into the chat.
"""
import glob
import html
import os
import shutil
import sys

funnel, brief = sys.argv[1], sys.argv[2]
out = os.path.join(funnel, "sheet")
img = os.path.join(out, "img")
shutil.rmtree(out, ignore_errors=True)
os.makedirs(img)

cards = []
for d in sorted(glob.glob(os.path.join(funnel, "c[0-9]*"))):
    cid = os.path.basename(d)
    concept = open(os.path.join(d, "concept.md")).read().strip()
    shutil.copy(os.path.join(d, "sketch.png"), os.path.join(img, cid + ".png"))
    cards.append(f"""
<figure class="card" data-id="{cid}">
  <a href="img/{cid}.png" target="_blank"><img src="img/{cid}.png" alt="Sketch {cid}"></a>
  <figcaption>
    <label class="pick"><input type="checkbox"> Pick this one</label>
    <p>{html.escape(concept)}</p>
    <textarea placeholder="Notes (optional): what you like, what to keep or drop"></textarea>
  </figcaption>
</figure>""")

page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Concept sheet</title>
<style>
  body {{ font: 16px/1.4 system-ui, sans-serif; margin: 2rem auto; max-width: 1400px; padding: 0 1rem 6rem; color: #222; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(420px, 1fr)); gap: 1.25rem; }}
  .card {{ margin: 0; border: 1px solid #ddd; border-radius: 8px; padding: .75rem; background: #fafafa; }}
  .card.picked {{ border-color: #36c; box-shadow: 0 0 0 2px #36c; }}
  .card img {{ width: 100%; display: block; border-radius: 4px; background: #fff; }}
  .pick {{ font-weight: 600; }}
  textarea {{ width: 100%; min-height: 3.5rem; box-sizing: border-box; }}
  .bar {{ position: fixed; left: 0; right: 0; bottom: 0; background: #fff; border-top: 1px solid #ccc; padding: .6rem 1rem; }}
  button {{ font-size: 1rem; padding: .5rem 1.1rem; }}
  pre {{ background: #f0f0f0; padding: 1rem; overflow: auto; max-height: 40vh; margin: .5rem 0 0; }}
</style></head><body>
<h1>Concept sheet</h1>
<p><b>Brief:</b> {html.escape(brief)}</p>
<p>Each card is a rough sketch of a different idea. Judge the sketch and the one-sentence concept, not the polish. Pick 2 or 3 to be drawn in full. Picks save as you go. Click a sketch to open it large.</p>
<div class="grid">{''.join(cards)}</div>
<div class="bar"><button id="export">Copy my picks</button> <span id="msg"></span><pre id="out" hidden></pre></div>
<script>
const KEY = 'concept-sheet-' + location.pathname;
function collect() {{
  const res = {{}};
  document.querySelectorAll('.card').forEach(c => {{
    res[c.dataset.id] = {{ picked: c.querySelector('input').checked, note: c.querySelector('textarea').value }};
    c.classList.toggle('picked', c.querySelector('input').checked);
  }});
  return res;
}}
function save() {{ localStorage.setItem(KEY, JSON.stringify(collect())); }}
const saved = JSON.parse(localStorage.getItem(KEY) || 'null');
if (saved) for (const [id, v] of Object.entries(saved)) {{
  const c = document.querySelector('.card[data-id="' + id + '"]');
  if (!c) continue;
  c.querySelector('input').checked = v.picked;
  c.querySelector('textarea').value = v.note || '';
}}
collect();
document.addEventListener('change', save);
document.addEventListener('input', save);
document.getElementById('export').onclick = () => {{
  const res = collect();
  const text = JSON.stringify(res, null, 2);
  const n = Object.values(res).filter(v => v.picked).length;
  document.getElementById('out').hidden = false;
  document.getElementById('out').textContent = text;
  document.getElementById('msg').textContent = n >= 2 && n <= 3 ? 'Copied. Paste it into the chat.' : 'Copied, but you picked ' + n + ' (aim for 2 or 3).';
  if (navigator.clipboard) navigator.clipboard.writeText(text).catch(() => {{}});
}};
</script></body></html>"""

with open(os.path.join(out, "index.html"), "w") as f:
    f.write(page)
print(os.path.join(out, "index.html"))
