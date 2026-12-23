import numpy as np
from PIL import Image
def shade(P,C,N,views,W=520,H=900,box=None):
  """dense point splat; views = yaw degrees. y up, +z front"""
  out=[];lo,hi=(P.min(0),P.max(0)) if box is None else map(np.array,box);c=(lo+hi)/2;s=min(H*.96/(hi[1]-lo[1]),W*.96/max(hi[0]-lo[0],hi[2]-lo[2]))
  for a in views:
    a=np.radians(a);R=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]]);Q=(P-c)@R.T;M=N@R.T;k=M[:,2]>0;Q,M,K=Q[k],M[k],C[k];x=(W/2+Q[:,0]*s).astype(int);y=(H/2-Q[:,1]*s).astype(int);g=(x>=0)&(x<W)&(y>=0)&(y<H);x,y,Q,M,K=x[g],y[g],Q[g],M[g],K[g];o=np.argsort(Q[:,2]);im=np.full((H,W,3),40.);l=.35+.65*np.clip(M@np.array([.4,.5,.76]),0,1);im[y[o],x[o]]=(K*l[:,None])[o];out.append(im)
  return Image.fromarray(np.clip(np.concatenate(out,1)*1.25,0,255).astype('u1'))
