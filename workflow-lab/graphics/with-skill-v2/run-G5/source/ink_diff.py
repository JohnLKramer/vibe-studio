"""Write an ink-mask difference picture: white agree-paper, black agree-ink, red ref-only ink, blue render-only ink. Usage: ink_diff.py ref render out"""
import sys, numpy as np
from PIL import Image
def load(p):
    im=Image.open(p).convert("RGBA"); bg=Image.new("RGBA",im.size,(255,255,255,255)); return Image.alpha_composite(bg,im).convert("RGB").resize((482,740))
def ink(im):
    l=np.asarray(im.convert("L"),dtype=float); return l<l.mean()
a,b=ink(load(sys.argv[1])),ink(load(sys.argv[2]))
o=np.full(a.shape+(3,),255,np.uint8); o[a&b]=(0,0,0); o[a&~b]=(255,0,0); o[~a&b]=(0,0,255)
Image.fromarray(o).save(sys.argv[3]); print("ref ink frac",a.mean(),"render ink frac",b.mean(),"iou",(a&b).sum()/(a|b).sum())
