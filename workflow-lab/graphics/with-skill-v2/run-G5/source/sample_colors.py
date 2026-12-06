"""Median color of a 9x9 patch at each x y pair. Usage: sample_colors.py img name:x:y ..."""
import sys, numpy as np
from PIL import Image
im=np.asarray(Image.open(sys.argv[1]).convert("RGB"))
for a in sys.argv[2:]:
    n,x,y=a.split(":");x=int(x);y=int(y)
    p=np.median(im[y-4:y+5,x-4:x+5].reshape(-1,3),axis=0).astype(int)
    print(n,x,y,'#%02x%02x%02x'%tuple(p))
