"""Crop the Joker from the reference photo. Usage: crop_ref.py <x0> <y0> <x1> <y1> <out> [scale]"""
import sys
from PIL import Image
x0,y0,x1,y1=map(int,sys.argv[1:5]); im=Image.open("reference/reference.png").convert("RGB")
c=im.crop((x0,y0,x1,y1)); s=float(sys.argv[6]) if len(sys.argv)>6 else 1
if s!=1: c=c.resize((int(c.width*s),int(c.height*s)),Image.LANCZOS)
c.save(sys.argv[5]); print(c.size)
