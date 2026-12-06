"""Rank 40x40 render-px cells by ink-fraction difference (ref minus render). Usage: cell_diff.py ref render [n]"""
import sys, numpy as np
from PIL import Image
def load(p):
    im=Image.open(p).convert("RGBA"); bg=Image.new("RGBA",im.size,(255,255,255,255)); return Image.alpha_composite(bg,im).convert("RGB").resize((482,740))
def ink(im):
    l=np.asarray(im.convert("L"),dtype=float); return l<l.mean()
a,b=ink(load(sys.argv[1])),ink(load(sys.argv[2])); n=int(sys.argv[3]) if len(sys.argv)>3 else 14
rows=[]
for y in range(0,740-39,40):
    for x in range(0,482-39,40):
        ra,rb=a[y:y+40,x:x+40].mean(),b[y:y+40,x:x+40].mean(); rows.append((ra-rb,x,y,ra,rb))
rows.sort(key=lambda r:-abs(r[0]))
for d,x,y,ra,rb in rows[:n]: print(f"cell render({x},{y}) orig({104+2*x},{58+2*y}) ref ink {ra:.2f} mine {rb:.2f} diff {d:+.2f}")
