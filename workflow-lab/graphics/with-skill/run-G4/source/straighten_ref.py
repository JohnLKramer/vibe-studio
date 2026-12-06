"""Straighten the Joker into reference/cropped.png (600x900). Corners are in photo pixels: TL TR BR BL."""
import sys
from PIL import Image
import numpy as np
C=[tuple(map(float,a.split(","))) for a in sys.argv[1:5]]
W,H=600,900
src=Image.open("reference/reference.png").convert("RGB")
dst=[(0,0),(W,0),(W,H),(0,H)]
A=[];b=[]
for (x,y),(u,v) in zip(dst,C):
    A.append([x,y,1,0,0,0,-u*x,-u*y]);b.append(u)
    A.append([0,0,0,x,y,1,-v*x,-v*y]);b.append(v)
co=np.linalg.solve(np.array(A),np.array(b))
out=src.transform((W,H),Image.PERSPECTIVE,co.tolist(),Image.BICUBIC)
out.save("reference/cropped.png");print(out.size)
