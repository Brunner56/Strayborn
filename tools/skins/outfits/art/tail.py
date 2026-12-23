import sys,numpy as np
from PIL import Image
a=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float).copy();k=sys.argv[3]
for y in range(745,1090):
  if k=='T':e=212-19*(y-880)/165-2 if y<=1046 else 190
  else:
    r=a[y];l=r@[.3,.59,.11];tan=(r[:,0]-r[:,2]>30)&(l>75)|(l>225);leg=np.convolve(~tan,np.ones(10),'valid')>=9;leg[:204]=0;q=np.flatnonzero(leg[:330]);e=q[0] if len(q) else 204
    if y>1066:e=190
  a[y,:0]=0;E=globals().setdefault('L',[]);E.append(e)
L=np.array(L);p=np.pad(L,12,'edge');M=np.median(np.stack([p[i:i+len(L)] for i in range(25)]),0)
for y,e in zip(range(745,1090),M):
  e=int(e)
  if k=='T' and y<868:continue
  if k=='V' and y<765:continue
  if k=='V' and y<933:e=max(e,int(np.interp(y,[770,873,905,932],[253,248,246,237])))
  a[y,:e]=255
i=Image.fromarray(a.astype('u1')).resize((1097,1920),3);p=Image.new('RGB',(2048,2048),'white');p.paste(i,(475,64));p.save(sys.argv[2])
