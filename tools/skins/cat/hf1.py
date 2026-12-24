import numpy as np
from scipy.spatial import cKDTree as KT
from wcfg import to
P=np.load('heat2b.npz')['P'].astype(float);k=np.round(np.load('kindv.npy'));z=np.load('raw.npz');V=to(z['P'].astype(float));I=z['I']
q=np.round(V*2e5).astype('i8')+(1<<20);key=q[:,0]*(1<<42)+q[:,1]*(1<<21)+q[:,2];_,f,inv=np.unique(key,return_index=True,return_inverse=True);J=inv.ravel()[I];V=V[f]
d,l=KT(P).query(V);m=(k[l]==9)&(d<.006);print('to low',np.quantile(d[m],[.5,.9,.99]))
f=m[J].all(1)&(J[:,0]!=J[:,1])&(J[:,1]!=J[:,2])&(J[:,0]!=J[:,2]);u=np.unique(J[f]);mp=np.full(len(V),-1);mp[u]=np.arange(len(u));T=mp[J[f]];np.savez('hhair.npz',P=V[u],I=T);print(len(u),len(T))
p=V[u];a=np.linalg.norm(np.cross(p[T[:,1]]-p[T[:,0]],p[T[:,2]]-p[T[:,0]]),axis=1).sum()/2;print('area',a,p.min(0),p.max(0))
