import sys
from PIL import Image
import numpy as np
im=np.asarray(Image.open(sys.argv[1]).convert("L")).astype(float)
y,x0,x1=map(int,sys.argv[2:5])
row=im[y-2:y+3,x0:x1].mean(axis=0)
thr=row.mean()-8
dips=[];inside=False
for i,v in enumerate(row):
    if v<thr and not inside: inside=True;s=i
    if v>=thr and inside: inside=False;dips.append((x0+s+x0+i)//2//1 - x0)
print(len(dips),dips)
