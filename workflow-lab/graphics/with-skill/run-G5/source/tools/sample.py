import sys
from PIL import Image
im=Image.open(sys.argv[1]).convert("RGB")
pts=[a.split(',') for a in sys.argv[2:]]
for x,y in pts:
    x,y=int(x),int(y)
    # median over 9x9 block
    px=[im.getpixel((x+i,y+j)) for i in range(-4,5) for j in range(-4,5)]
    m=tuple(sorted(c[k] for c in px)[len(px)//2] for k in range(3))
    print((x,y),'#%02x%02x%02x'%m)
