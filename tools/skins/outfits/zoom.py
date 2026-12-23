# zoom.py npz out y0 y1 yaws [x0 x1] : close splats of a point set (P,N,C)
import sys;sys.path.insert(0,'/tmp/sk')
import numpy as np
from PIL import Image
def zoom(P,N,C,y0,y1,yaws,ctr=(0,.12),S=900,r=1,w=None):
  H=int((y1-y0)*S);W=w or int(H*1.15);out=[];g=(P[:,1]>y0)&(P[:,1]<y1);P,N,C=P[g],N[g],C[g]
  for a in yaws:
    t=np.radians(a);X=P[:,0]-ctr[0];Z=P[:,2]-ctr[1];u=np.cos(t)*X-np.sin(t)*Z;d=np.sin(t)*X+np.cos(t)*Z;nu=np.cos(t)*N[:,0]-np.sin(t)*N[:,2];nd_=np.sin(t)*N[:,0]+np.cos(t)*N[:,2];k=nd_>0;x=(W/2+u[k]*S).astype(int);y=(H-(P[k,1]-y0)*S).astype(int);l=.3+.7*np.clip(nu[k]*.4+N[k,1]*.5+nd_[k]*.76,0,1);o=np.argsort(d[k]);im=np.full((H,W,3),40.)
    for dx in range(r):
      for dy in range(r):
        xx=x+dx;yy=y+dy;q=(xx>=0)&(xx<W)&(yy>=0)&(yy<H);oo=o[q[o]];zb=im;zb[yy[oo],xx[oo]]=(C[k]*l[:,None])[oo]
    out.append(im)
  return Image.fromarray(np.clip(np.concatenate(out,1),0,255).astype('u1'))
