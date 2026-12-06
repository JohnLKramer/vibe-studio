"""Mean luminance and mean RGB of named boxes (reference pixel coords) in reference vs render. Usage: region_stats.py ref.png render.png"""
import sys, numpy as np
from PIL import Image
def load(p):
    im=Image.open(p).convert("RGBA"); bg=Image.new("RGBA",im.size,(255,255,255,255)); return Image.alpha_composite(bg,im).convert("RGB").resize((482,740))
r=np.asarray(load(sys.argv[1])).astype(float); m=np.asarray(load(sys.argv[2])).astype(float)
boxes={"face":(470,290,590,430),"hair":(640,300,780,440),"beard":(470,440,620,500),"crown":(420,190,760,250),
 "sleeve1":(340,520,450,600),"arm":(660,540,720,800),"leftzone":(270,640,330,780),"rightpanel":(700,560,880,780),
 "centre":(540,500,650,700),"cuff":(760,390,900,500),"lowerleft":(270,820,420,1060),"lowerright":(700,1000,900,1100)}
def L(a): return (a[...,0]*.299+a[...,1]*.587+a[...,2]*.114)
for k,(x0,y0,x1,y1) in boxes.items():
    a=lambda im:im[int((y0-60)/2):int((y1-60)/2),int((x0-104)/2):int((x1-104)/2)]
    ra,ma=a(r),a(m)
    print(f"{k:10s} ref L={L(ra).mean():5.0f} rgb={ra.reshape(-1,3).mean(0).astype(int)}  mine L={L(ma).mean():5.0f} rgb={ma.reshape(-1,3).mean(0).astype(int)}")
