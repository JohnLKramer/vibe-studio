import sys
from PIL import Image
import numpy as np
a=np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float)
b=np.asarray(Image.open(sys.argv[2]).convert("RGBA")).astype(float)
b=b[:,:,:3]*b[:,:,3:]/255+255*(1-b[:,:,3:]/255)
for n,(x0,y0,x1,y1) in {'margin L':(0,300,150,1100),'margin bottom':(0,1360,954,1473),'panel top':(160,125,290,170),'robe':(160,450,810,1000),'hearts big':(170,190,330,360)}.items():
    A,B=a[y0:y1,x0:x1],b[y0:y1,x0:x1]
    print(n,'diff',round(np.abs(A-B).mean()/255,3),'ref',A.reshape(-1,3).mean(0).astype(int),'ren',B.reshape(-1,3).mean(0).astype(int))
