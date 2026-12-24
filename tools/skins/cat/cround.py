# cat: the sculpted tufts round the back of the head stood through hat bands. Under the long strands they are not needed: round them off. Run once after ccrown.py (heat2.npz)
import numpy as np
from scipy.spatial import cKDTree
z=np.load('heat2.npz');P=z['P'].astype(float);h=np.load('hair.npy');st=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1));P0=P.copy()
C=np.array([.0,.02,1.60]);i=np.nonzero(h&(P[:,2]>1.565)&(P[:,1]>-.09))[0];v=P[i]-C;r=np.linalg.norm(v,axis=1);u=v/r[:,None]
# directions spread evenly, so dense tufts do not count double
_,k=np.unique((u*14).round().astype(int),axis=0,return_inverse=True);k=k.ravel();m=np.array([np.percentile(r[k==j],60) for j in range(k.max()+1)]);c=np.stack([np.bincount(k,u[:,a])/np.bincount(k) for a in range(3)],1)
W=np.exp(-((u[:,None]-c[None])**2).sum(-1)/(2*.24**2));s=(W*m).sum(1)/W.sum(1);e=r-s;w=st((P[i,2]-1.572)/.022)*st((P[i,1]+.085)/.035)
n=np.where(e>.0,s+e*.08,s+e*.35);P[i]=C+u*(r+(n-r)*w)[:,None];d=(n-r)*w*1e3
print(len(i),'moved mm',np.percentile(d,[0,2,10,50,90,98,100]).round(1));np.savez('heat2.npz',P=P.astype('f4'))
