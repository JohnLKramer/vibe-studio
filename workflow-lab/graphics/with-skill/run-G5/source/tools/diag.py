import sys
from PIL import Image
import numpy as np
a=np.asarray(Image.open(sys.argv[1]).convert("L").resize((954,1473))).astype(float)
b=np.asarray(Image.open(sys.argv[2]).convert("RGBA"))
bg=np.full(b.shape[:2]+(3,),255.);al=b[:,:,3:]/255.
b=np.asarray(Image.fromarray((b[:,:,:3]*al+bg*(1-al)).astype('uint8')).convert("L")).astype(float)
for n,x in(('ref',a),('ren',b)):
    m=x<x.mean(); print(n,'mean',round(x.mean()),'inkfrac',round(m.mean(),3))
ma,mb=a<a.mean(),b<b.mean()
for name,(y0,y1) in{'top':(0,440),'mid':(440,1010),'bot':(1010,1473)}.items():
    A,B=ma[y0:y1],mb[y0:y1]; print(name,'iou',round((A&B).sum()/(A|B).sum(),3),'ref ink',round(A.mean(),3),'ren ink',round(B.mean(),3))
