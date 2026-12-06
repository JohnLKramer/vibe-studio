"""Side by side crop of reference.png and a render (render px grid = crop coords). Usage: side_by_side.py cropped.png render.png out x y w h scale  (x y w h in render px)"""
import sys
from PIL import Image
r=Image.open(sys.argv[1]).convert("RGB").resize((482,740)); m=Image.open(sys.argv[2]).convert("RGBA")
bg=Image.new("RGBA",m.size,(255,255,255,255)); m=Image.alpha_composite(bg,m).convert("RGB")
x,y,w,h=map(int,sys.argv[4:8]); s=float(sys.argv[8])
a=r.crop((x,y,x+w,y+h)).resize((int(w*s),int(h*s))); b=m.crop((x,y,x+w,y+h)).resize((int(w*s),int(h*s)))
o=Image.new("RGB",(a.width*2+6,a.height),(255,0,255)); o.paste(a,(0,0)); o.paste(b,(a.width+6,0)); o.save(sys.argv[3])
