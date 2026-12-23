# drop the tail (the game draws the skin's own) and put the design on a square white page
# prepfront.py in out y0 y1 xmax rule : left of the leg's edge goes white between those rows
import sys,numpy as np
from PIL import Image
a=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int).copy();H,W=a.shape[:2]
y0,y1,xm=[int(v) for v in sys.argv[3:6]];E=[]
for y in range(y0,y1):
  r=a[y,:420];tan=(r.sum(1)>690)|((r[:,1]>.62*r[:,0])) # page, fur, black tip
  leg=~tan;c=np.convolve(leg,np.ones(12),'valid');x=np.flatnonzero(c>=11);E.append(x[0] if len(x) else 0)
E=np.array(E);k=15;P=np.pad(E,k,'edge');M=np.median(np.stack([P[i:i+len(E)] for i in range(2*k+1)]),0)
for y,e in zip(range(y0,y1),M):
  e=int(e);a[y,:max(0,e-1)]=255;a[y,e-1:e+1]=(a[y,e-1:e+1]+255*np.array([[2],[1]]))//np.array([[3],[2]])
a[y1:y1+45,:xm]=255
i=Image.fromarray(a.clip(0,255).astype('uint8')).resize((int(W*1920/H),1920),3)
p=Image.new('RGB',(2048,2048),'white');p.paste(i,((2048-i.width)//2,64));p.save(sys.argv[2])
