import sys
from PIL import Image
im=Image.open(sys.argv[1]).convert("RGB"); print(im.size)
W,H=im.size
# scan rows/cols for card bounds: bright cream pixels
def px(x,y): return im.getpixel((x,y))
for y in (300,800,1400):
    xs=[x for x in range(W) if sum(px(x,y))>600]
    print('row',y,xs[0],xs[-1])
for x in (300,600,900):
    ys=[y for y in range(H) if sum(px(x,y))>600]
    print('col',x,ys[0],ys[-1])
