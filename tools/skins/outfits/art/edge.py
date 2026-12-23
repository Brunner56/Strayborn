import sys,numpy as np
from PIL import Image
# redraw a stretch of silhouette: in out y0 y1 xin side(1 = page on the right)
i,o,y0,y1,xi,s=sys.argv[1:7];y0,y1,xi,s=int(y0),int(y1),int(xi),int(s)
a=np.asarray(Image.open(i).convert('RGB')).astype(float).copy()
def ed(y):
  x=xi
  while a[y,x].min()<170:x+=s
  return x
e0=np.mean([ed(y0-k) for k in range(3)]);e1=np.mean([ed(y1+k) for k in range(3)]);pr=lambda y,e:a[y,[int(round(e))-s*k for k in range(-4,60)]]
P0=np.mean([pr(y0-k,ed(y0-k)) for k in range(3)],0);P1=np.mean([pr(y1+k,ed(y1+k)) for k in range(3)],0)
N=int(sys.argv[7]) if len(sys.argv)>7 else 30
for y in range(y0,y1+1):
  t=(y-y0)/(y1-y0);e=int(round(e0+(e1-e0)*t))
  for k in range(-60,-4):
    a[y,e-s*k]=[252,252,252]
  for k in range(-4,N):
    w=1 if k<N-8 else (N-k)/8;a[y,e-s*k]=a[y,e-s*k]*(1-w)+w*(P0[k+4]*(1-t)+P1[k+4]*t)
Image.fromarray(a.clip(0,255).astype('uint8')).save(o)
