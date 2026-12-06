import sys
from PIL import Image
import numpy as np
from collections import deque
im=np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(int)
for a in sys.argv[2:]:
    x0,y0,x1,y1=map(int,a.split(','))
    r=im[y0:y1,x0:x1]; m=(r[:,:,2]>r[:,:,0]+25)&(r[:,:,2]>90)&(r[:,:,0]<150)
    seen=np.zeros(m.shape,bool);n=0;sizes=[]
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            if m[i,j] and not seen[i,j]:
                q=deque([(i,j)]);seen[i,j]=True;c=0
                while q:
                    p,k=q.popleft();c+=1
                    for dp,dk in((1,0),(-1,0),(0,1),(0,-1)):
                        pp,kk=p+dp,k+dk
                        if 0<=pp<m.shape[0] and 0<=kk<m.shape[1] and m[pp,kk] and not seen[pp,kk]:
                            seen[pp,kk]=True;q.append((pp,kk))
                if c>=60: n+=1;sizes.append(c)
    print(a,n,sizes)
