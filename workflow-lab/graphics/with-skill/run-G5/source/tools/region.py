import sys
from PIL import Image
import numpy as np
im=np.asarray(Image.open(sys.argv[1]).convert("RGB"))
for a in sys.argv[2:]:
    x0,y0,x1,y1=map(int,a.split(','))
    r=im[y0:y1,x0:x1].reshape(-1,3); m=np.median(r,axis=0).astype(int)
    print(a,'#%02x%02x%02x'%tuple(m))
