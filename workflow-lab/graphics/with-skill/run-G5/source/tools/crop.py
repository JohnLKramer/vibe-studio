import sys
from PIL import Image
im=Image.open(sys.argv[1]).convert("RGB")
box=tuple(map(int,sys.argv[3:7])); im.crop(box).save(sys.argv[2]); print(im.crop(box).size)
