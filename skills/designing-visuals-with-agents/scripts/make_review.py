"""Build a blind review page. Usage: python3 -I make_review.py <lab_dir> <out_name>

Writes <lab_dir>/<out_name>/index.html with randomly labelled images, and the
label-to-source key to <lab_dir>/<out_name>-key.json (outside the page dir).
Ratings autosave in the browser, so reloading the page keeps them.
"""
import html
import json
import os
import random
import shutil
import sys

lab, out_name = sys.argv[1], sys.argv[2]
dev = os.path.join(lab, "dev")
out = os.path.join(lab, out_name)
img_dir = os.path.join(out, "img")
shutil.rmtree(out, ignore_errors=True)
os.makedirs(img_dir)

briefs = [
    {
        "id": "card",
        "brief": 'A fun, flashy business card for James "Joji" Johnson. One look at Joji\'s card tells us what a very creative graphic designer he is.',
        "sources": {
            "baseline v2": "baseline-v2/joji-card.png",
            "full workflow, A revised": "run-card-02/revisions/design-A-rev.png",
            "full workflow, B revised": "run-card-02/revisions/design-B-rev.png",
            "lean original": "lean-card/design.png",
            "lean revised": "lean-card/revisions/design-rev.png",
        },
    },
    {
        "id": "axolotl",
        "brief": "A small pink axolotl sitting on a mushroom looking kawaii.",
        "sources": {
            "baseline v2": "baseline-v2/axolotl.png",
            "full workflow, A revised": "run-axolotl-01/revisions/design-A-rev.png",
            "full workflow, B revised": "run-axolotl-01/revisions/design-B-rev.png",
            "lean original": "lean-axolotl/design.png",
            "lean revised": "lean-axolotl/revisions/design-rev.png",
        },
    },
    {
        "id": "can",
        "brief": "A rusty transmission fluid can that looks like it is decades old.",
        "sources": {
            "baseline v2": "baseline-v2/rusty-can.png",
            "full workflow, A revised": "run-can-01/revisions/design-A-rev.png",
            "full workflow, B revised": "run-can-01/revisions/design-B-rev.png",
            "lean original": "lean-can/design.png",
            "lean revised": "lean-can/revisions/design-rev.png",
        },
    },
]

if len(sys.argv) > 3:
    # Optional: a JSON file holding a list of {id, brief, sources} replaces the list above.
    with open(sys.argv[3]) as f:
        briefs = json.load(f)

rng = random.SystemRandom()
letters = list("KMPQRTWXZ")
key = {}
sections = []
for b in briefs:
    items = list(b["sources"].items())
    rng.shuffle(items)
    labels = rng.sample(letters, len(items))
    key[b["id"]] = {}
    cards = []
    options = "".join(f'<option value="{l}">{l}</option>' for l in sorted(labels))
    for label, (source_name, rel) in zip(labels, items):
        fname = os.urandom(6).hex() + ".png"
        shutil.copy(os.path.join(dev, rel), os.path.join(img_dir, fname))
        key[b["id"]][label] = {"source": source_name, "file": rel}
        cards.append(
            f"""
<figure class="card" data-brief="{b['id']}" data-label="{label}">
  <a href="img/{fname}" target="_blank"><img src="img/{fname}" alt="Candidate {label}"></a>
  <figcaption>
    <h3>Candidate {label}</h3>
    <div class="scale">Score: <span class="end">1 worst</span>
      {''.join(f'<label><input type="radio" name="{b["id"]}-{label}-score" value="{n}">{n}</label>' for n in range(1, 6))}
      <span class="end">5 best</span></div>
    <textarea data-note placeholder="Notes: what works, what doesn't"></textarea>
  </figcaption>
</figure>"""
        )
    ref_html = ""
    if b.get("reference"):
        # Optional approved sketch shown above the candidates, not part of the scoring.
        ref_name = os.urandom(6).hex() + ".png"
        shutil.copy(os.path.join(dev, b["reference"]), os.path.join(img_dir, ref_name))
        ref_html = (f'<div class="ref"><b>{html.escape(b.get("reference_label", "Reference"))}</b><br>'
                    f'<a href="img/{ref_name}" target="_blank"><img src="img/{ref_name}" alt="Reference" style="max-width:320px"></a></div>')
    sections.append(
        f"""
<section data-brief="{b['id']}">
  <h2>{html.escape(b['brief'])}</h2>
  {ref_html}
  <p class="status"><span class="count">0</span> of {len(items)} scored.
    Your favorite:
    <select class="fav"><option value="">(choose)</option>{options}</select></p>
  <div class="grid">{''.join(cards)}</div>
</section>"""
    )

page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>Blind review</title>
<style>
  body {{ font: 16px/1.4 system-ui, sans-serif; margin: 2rem auto; max-width: 1400px; padding: 0 1rem 6rem; color: #222; }}
  .hint {{ color: #555; margin-top: 0 }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(420px, 1fr)); gap: 1.25rem; }}
  .card {{ margin: 0; border: 1px solid #ddd; border-radius: 8px; padding: .75rem; background: #fafafa; }}
  .card img {{ width: 100%; height: auto; display: block; border-radius: 4px; background: #fff; }}
  h3 {{ margin: .6rem 0 .3rem }}
  .scale label {{ margin: 0 .5rem; }}
  .end {{ color: #777; font-size: .85rem; }}
  .status {{ background: #eef; padding: .5rem .75rem; border-radius: 6px; position: sticky; top: 0; z-index: 2; }}
  textarea {{ width: 100%; min-height: 4rem; box-sizing: border-box; margin-top: .4rem; }}
  section {{ margin-bottom: 3rem; }}
  .bar {{ position: fixed; left: 0; right: 0; bottom: 0; background: #fff; border-top: 1px solid #ccc; padding: .6rem 1rem; }}
  button {{ font-size: 1rem; padding: .5rem 1.1rem; }}
  pre {{ background: #f0f0f0; padding: 1rem; overflow: auto; max-height: 40vh; margin: .5rem 0 0; }}
</style></head><body>
<h1>Blind review</h1>
<p class="hint">Labels are random and say nothing about how an image was made. <b>Score 1 (worst) to 5 (best)</b> against the brief, choose a favorite per brief, and add notes. Your answers save as you go. Click an image to open it full size. When you are done, press "Copy my results" at the bottom.</p>
{''.join(sections)}
<div class="bar"><button id="export">Copy my results</button> <span id="msg"></span><pre id="out" hidden></pre></div>
<script>
const KEY = 'blind-review-{out_name}';
function collect() {{
  const res = {{}};
  document.querySelectorAll('section').forEach(s => {{
    const b = s.dataset.brief;
    res[b] = {{ favorite: s.querySelector('select.fav').value || null, candidates: {{}} }};
    s.querySelectorAll('.card').forEach(c => {{
      const r = c.querySelector('input[type=radio]:checked');
      res[b].candidates[c.dataset.label] = {{ score: r ? +r.value : null, note: c.querySelector('textarea').value }};
    }});
    s.querySelector('.count').textContent = Object.values(res[b].candidates).filter(x => x.score).length;
  }});
  return res;
}}
function save() {{ localStorage.setItem(KEY, JSON.stringify(collect())); }}
function restore() {{
  const saved = JSON.parse(localStorage.getItem(KEY) || 'null');
  if (saved) for (const [b, v] of Object.entries(saved)) {{
    const s = document.querySelector('section[data-brief="' + b + '"]');
    if (!s) continue;
    s.querySelector('select.fav').value = v.favorite || '';
    for (const [l, c] of Object.entries(v.candidates)) {{
      const card = s.querySelector('.card[data-label="' + l + '"]');
      if (!card) continue;
      if (c.score) card.querySelector('input[value="' + c.score + '"]').checked = true;
      card.querySelector('textarea').value = c.note || '';
    }}
  }}
  collect();
}}
document.addEventListener('change', save);
document.addEventListener('input', save);
document.getElementById('export').onclick = () => {{
  const res = collect();
  const text = JSON.stringify(res, null, 2);
  const out = document.getElementById('out');
  out.hidden = false; out.textContent = text;
  const missing = Object.entries(res).filter(([b, v]) => !v.favorite || Object.values(v.candidates).some(c => !c.score)).map(([b]) => b);
  document.getElementById('msg').textContent = missing.length
    ? 'Copied, but these briefs are incomplete (missing a score or favorite): ' + missing.join(', ')
    : 'Copied. Paste it into the chat.';
  if (navigator.clipboard) navigator.clipboard.writeText(text).catch(() => {{}});
}};
restore();
</script>
</body></html>"""

with open(os.path.join(out, "index.html"), "w") as f:
    f.write(page)
with open(os.path.join(lab, out_name + "-key.json"), "w") as f:
    json.dump(key, f, indent=2)
print(os.path.join(out, "index.html"))
