import sys
from PIL import Image
im=Image.open(sys.argv[1]).convert("RGB")
def lum(p): return sum(p)/3
# right edge: scan row y from x=1100 leftwards to first bright; bottom edge: col x from bottom up
for y in (300,600,900,1200):
    for x in range(1177,0,-1):
        if lum(im.getpixel((x,y)))>150: print('right y',y,x);break
for x in (300,600,900):
    for y in range(1599,0,-1):
        if lum(im.getpixel((x,y)))>150: print('bottom x',x,y);break
for x in (400,600,900):
    for y in range(0,1600):
        pass
# top edge of front card at x=600: look for dark->bright transition near y 60 (above is the card behind)
for x in (300,600,900):
    col=[round(lum(im.getpixel((x,y)))) for y in range(40,90,3)]; print('top col',x,col)
for y in (400,800,1200):
    row=[round(lum(im.getpixel((x,y)))) for x in range(90,130,3)]; print('left row',y,row)
