import sys,numpy as np
from PIL import Image
# fill round spots from the cloth around them: in out x,y,r ...
a=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float).copy()
for s in sys.argv[3:]:
  x,y,r=map(int,s.split(','));R=r+6;b=a[y-R:y+R,x-R:x+R];g=np.mgrid[-R:R,-R:R];m=np.hypot(*g)<r;page=b.min(2)>200;cl=~m&~page;m&=1>0
  f=b.copy();f[m]=b[cl&(np.hypot(*g)>=r)].mean(0)
  for _ in range(900):
    q=(np.roll(f,1,0)+np.roll(f,-1,0)+np.roll(f,1,1)+np.roll(f,-1,1))/4;f[m]=q[m]
  n=np.random.default_rng(1).normal(0,2.2,f.shape[:2]);f[m]+=n[m][:,None];a[y-R:y+R,x-R:x+R]=f
Image.fromarray(a.clip(0,255).astype('uint8')).save(sys.argv[2])
