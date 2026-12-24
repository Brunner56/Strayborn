# direction in which the hair runs over the sculpted locks: along the ridges (least curvature), smoothed, pointing away from the parting -> hflow.npz
import numpy as np
from scipy.spatial import cKDTree as KT
from scipy.sparse import coo_matrix,diags
z=np.load('hhair.npz');P,I=z['P'],z['I'];n=len(P);PART=np.array([-.054,-.100,1.628])
E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);E=np.concatenate([E,E[:,::-1]]);A=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)).tocsr();A.data[:]=1;A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def sm(X,it):
    for _ in range(it):X=X*.4+(A@X)*.6
    return X
Ps=sm(P.copy(),4);F=np.cross(Ps[I[:,1]]-Ps[I[:,0]],Ps[I[:,2]]-Ps[I[:,0]]);N=np.stack([sum(np.bincount(I[:,j],F[:,k],n) for j in range(3)) for k in range(3)],1);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-15
t=KT(Ps);S=sm(P.copy(),220);h=((P-S)*N).sum(1)
T=np.zeros((n,3,3));K=40;d,j=t.query(Ps,K)
e=Ps[j]-Ps[:,None];dn=N[j]-N[:,None];ok=((N[j]*N[:,None]).sum(2)>.2)&(d<.006)
# tangent frame, least squares of dN = B e
a=np.cross(N,[0.3,.2,.93]);a/=np.linalg.norm(a,axis=1,keepdims=True);b=np.cross(N,a)
u=np.stack([(e*a[:,None]).sum(2),(e*b[:,None]).sum(2)],2)*ok[...,None];w=np.stack([(dn*a[:,None]).sum(2),(dn*b[:,None]).sum(2)],2)*ok[...,None]
G=np.einsum('nki,nkj->nij',u,u)+np.eye(2)*1e-9;C=np.einsum('nki,nkj->nij',u,w);B=np.linalg.solve(G,C);B=(B+B.transpose(0,2,1))/2;v,V=np.linalg.eigh(B)
i=np.abs(v).argmin(1);q=V[np.arange(n),:,i];D=a*q[:,:1]+b*q[:,1:];an=np.abs(np.abs(v[:,0])-np.abs(v[:,1]))
# rough guide: away from the parting, then down
g=P-PART;r=np.linalg.norm(g,axis=1);k=np.clip((r-.02)/.10,0,1)[:,None];g=g/(r[:,None]+1e-9)*(1-.75*k)+k*np.array([.25,0,-1.]);g-=N*(g*N).sum(1,keepdims=True);g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-9
ali=np.abs((D*g).sum(1));print('ridge vs guide',np.quantile(ali,[.1,.25,.5,.75]))
wt=np.minimum(an,np.quantile(an,.8))*(ali**2);wt/=wt.mean()
M=D[:,:,None]*D[:,None]*wt[:,None,None]+.25*g[:,:,None]*g[:,None]
M=sm(M.reshape(n,9),14)
for _ in range(2):  # smooth across gaps between locks lying close
    d2,j2=t.query(Ps,24);f=((N[j2]*N[:,None]).sum(2)>.5)*np.exp(-(d2/.004)**2);M=(M[j2]*f[...,None]).sum(1)/f.sum(1)[:,None]
M=M.reshape(n,3,3);Q=np.eye(3)-N[:,:,None]*N[:,None];M=Q@M@Q;v,V=np.linalg.eigh(M);D=V[:,:,2];D*=np.sign((D*g).sum(1,keepdims=True)+1e-12);D/=np.linalg.norm(D,axis=1,keepdims=True)+1e-9
print('after',np.quantile((D*g).sum(1),[.02,.1,.25,.5]))
np.savez('hflow.npz',P=P,I=I,N=N,D=D,h=h)
