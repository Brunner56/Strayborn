import numpy as np
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
b=np.load('body.npz');P,I=b['P'].astype(float),b['I'];k=np.load('kind.npz');n0=int(np.load('links.npz')['n0']);print(n0,len(P),k.files)
E=np.r_[I[:,:2],I[:,1:],I[:,[2,0]]]
f=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);N=np.zeros_like(P)
for i in range(3):np.add.at(N,I[:,i],f)
N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
def comps(m):
  e=E[m[E].all(1)];l=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(P),)*2),False)[1];l=np.where(m,l,-1);return [np.nonzero(l==i)[0] for i in np.unique(l[m])]
B=k['btn'].copy()>.5
for c in comps(B):
  if len(c)>8:
    p=P[c];print('btn',len(c),p.mean(0).round(3),'ext',np.ptp(p,axis=0).round(3),'nrm',(N[c].mean(0)/np.linalg.norm(N[c].mean(0))).round(2))
nk=(k['shirt']>.5)&(k['chain']>.5)&(np.arange(len(P))<n0)
for c in comps(nk):
  if len(c)>30:p=P[c];print('neck',len(c),p.min(0).round(3),p.max(0).round(3))
np.savez('gm.npz',btn=B,nk=nk)
