# cat: the armholes. The edge between vest and furry arm is redrawn as one smooth line (seam.npy: metres from it, + = vest), and the strip on both sides,
# which the fold hid from the generator and which opens when an arm goes up, is painted on from the clean cloth and leather beside it
import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix,diags
from scipy.spatial import cKDTree
b=np.load('body.npz');u=np.load('uvc.npz');I=u['I'];uv=u['uv'];P=np.load('heat2b.npz')['P'].astype(float);kd=np.load('kindv.npy').astype(int);n=len(P)
E=np.unique(np.sort(np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]),1),axis=0);A=coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr();dg=np.maximum(np.asarray(A.sum(1)).ravel(),1);W=diags(1/dg)@A
st=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1));X,Y,Z=P.T
zn=(abs(X)>.118)&(Z>1.13)&(Z<1.45)&np.isin(kd,[0,1,4,12,13])
f=np.where(np.isin(kd,[0,4,12,13]),1.,-1.);f0=f.copy()
for _ in range(14):f=np.where(zn,.4*f+.6*(W@f),f0)
c=(f[E[:,0]]>0)!=(f[E[:,1]]>0);c&=zn[E].all(1)
from scipy.sparse.csgraph import connected_components as cc_
# the armhole is the longest line on each side; the rest are the collar and buttons
v_=np.zeros(n,bool);v_[E[c].ravel()]=1;k=v_[E].all(1);lb=cc_(coo_matrix((np.ones(k.sum()),(E[k,0],E[k,1])),shape=(n,n)),directed=False)[1];best=[np.bincount(lb[v_&(q*X>0)]).argmax() for q in(1,-1)];c&=np.isin(lb[E[:,0]],best);e=E[c];t=(f[e[:,0]]/(f[e[:,0]]-f[e[:,1]]))[:,None];Q=P[e[:,0]]*(1-t)+P[e[:,1]]*t
# keep the armhole's own points, not the collar's
sg=np.where(f>0,1,-1)
from scipy.sparse.csgraph import dijkstra
# distance along the surface: the two sides of the fold touch
e_=E[zn[E].all(1)];L=np.linalg.norm(P[e_[:,0]]-P[e_[:,1]],axis=1)+1e-7;G=coo_matrix((np.r_[L,L],(np.r_[e_[:,0],e_[:,1]],np.r_[e_[:,1],e_[:,0]])),shape=(n,n)).tocsr()
near=np.unique(e);d0=cKDTree(Q).query(P[near])[0]
M=coo_matrix((d0+1e-7,(np.zeros(len(near),int),near)),shape=(n,n)).tocsr();import scipy.sparse as sp
G2=sp.bmat([[G,coo_matrix((n,1))],[coo_matrix((d0+1e-7,(np.zeros(len(near),int),near)),shape=(1,n)),None]]).tocsr();D=dijkstra(G2,directed=True,indices=n)[:n]
s0=np.where(np.isfinite(D),D,9)*sg;s=np.where(np.isfinite(D),np.minimum(D,.04),.04)*sg
ds=s.copy();m=abs(s)<.03
for _ in range(2):ds=np.where(m,.5*ds+.5*(W@ds),ds)
s=ds;s[~zn]=.04;print('seam pts',len(Q),'near',(abs(s)<.012).sum())
np.save('seam.npy',np.where(np.isfinite(D)&(D<.04),s,9).astype('f4'))
np.savez('dbg.npz',P=P,I=I,C=np.where((abs(s)<.03)[:,None]&(D<.04)[:,None],np.where(s[:,None]>=0,[80,120,230],[220,40,40])*(1-abs(s)[:,None]/.04),b['C']))
