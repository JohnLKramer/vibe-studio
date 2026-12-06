"""Helper: crop/zoom the reference, sample pixels. Usage: crop_tool.py crop in out x y w h [scale] | px in x y ..."""
import sys
from PIL import Image
c=sys.argv[1]
if c=="crop":
    im=Image.open(sys.argv[2]).convert("RGB"); x,y,w,h=map(int,sys.argv[4:8]); s=float(sys.argv[8]) if len(sys.argv)>8 else 1
    o=im.crop((x,y,x+w,y+h)); o=o.resize((int(w*s),int(h*s)),Image.LANCZOS); o.save(sys.argv[3]); print(o.size)
elif c=="size": print(Image.open(sys.argv[2]).size)
elif c=="px":
    im=Image.open(sys.argv[2]).convert("RGB"); a=list(map(int,sys.argv[3:]))
    for i in range(0,len(a),2): print(a[i],a[i+1],'#%02x%02x%02x'%im.getpixel((a[i],a[i+1])))
if c=="grid":
    from PIL import ImageDraw
    im=Image.open(sys.argv[2]).convert("RGB"); x,y,w,h=map(int,sys.argv[4:8]); s=float(sys.argv[8])
    o=im.crop((x,y,x+w,y+h)).resize((int(w*s),int(h*s)),Image.LANCZOS); d=ImageDraw.Draw(o)
    step=int(sys.argv[9]) if len(sys.argv)>9 else 50
    for gx in range((x//step+1)*step,x+w,step):
        d.line([( (gx-x)*s,0),((gx-x)*s,h*s)],fill=(0,200,255),width=1); d.text(((gx-x)*s+2,2),str(gx),fill=(0,0,0))
    for gy in range((y//step+1)*step,y+h,step):
        d.line([(0,(gy-y)*s),(w*s,(gy-y)*s)],fill=(0,200,255),width=1); d.text((2,(gy-y)*s+2),str(gy),fill=(0,0,0))
    o.save(sys.argv[3]); print(o.size)
