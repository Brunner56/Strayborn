# rabbit: whiskers off (thin sculpted wires, hair-coloured). body0.npz
import bpy,bmesh,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.sparse import coo_matrix
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components
z=np.load('low.npz');P,I,C=z['P'],z['I'],z['C'].astype(float);n=len(P)
N=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);A=np.zeros_like(P)
for i in range(3):np.add.at(A,I[:,i],N)
A/=np.linalg.norm(A,axis=1,keepdims=True)+1e-15
bv=BVHTree.FromPolygons(P.tolist(),I.tolist());th=np.full(n,1.)
q=np.nonzero((P[:,1]<-.105)&(P[:,2]>1.425)&(P[:,2]<1.515)&(np.abs(P[:,0])<.115))[0]
for i in q:
    h=bv.ray_cast(Vector(P[i]-A[i]*2e-4),Vector(-A[i]),.05)
    if h[0] is not None:th[i]=h[3]
E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);nb=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr()
w=(th<.0042)
m=w[E].all(1);_,L=connected_components(coo_matrix((np.ones(m.sum()),(E[m,0],E[m,1])),shape=(n,n)),directed=False);cn=np.bincount(L)
k=np.zeros(n,bool)
for c in np.nonzero(cn>12)[0]:
    s=L==c
    if not w[s].all():continue
    p=P[s];ext=np.linalg.norm(np.ptp(p,0));sv=np.linalg.svd(p-p.mean(0),compute_uv=False);ok=ext>.010 and sv[0]>4.4*sv[1] and p[:,1].mean()<-.112
    print('thin',c,s.sum(),p.mean(0).round(3),'len',ext.round(3),'aspect',(sv[0]/sv[1]).round(1),'whisker' if ok else '')
    if ok:k|=s
for _ in range(3):k|=(nb@k.astype(float)>0)
# each whisker is a closed finger of the skin: relax it flat against its own root, so no hole is ever cut
from scipy.sparse import diags,csc_matrix,eye
from scipy.sparse.linalg import spsolve
_,g=connected_components(nb,directed=False);c3=np.bincount(g);keep=(c3[g]>150)[I].all(1);used=np.unique(I[keep]);mp=np.full(n,-1);mp[used]=np.arange(len(used));J=mp[I[keep]];P2=P[used];C2=C[used];k=k[used];nn=len(P2)
E=np.concatenate([J[:,[0,1]],J[:,[1,2]],J[:,[2,0]]]);nb=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(nn,nn)).tocsr();nb.data[:]=1;S=diags(1/np.asarray(nb.sum(1)).ravel())@nb
q=np.nonzero(k)[0];M_=(eye(len(q))-S[q][:,q]).tocsc();o=np.nonzero(~k)[0];R=S[q][:,o]
P2=P2.copy();C2=C2.copy()
for c in range(3):P2[q,c]=spsolve(M_,R@P2[o,c]);C2[q,c]=spsolve(M_,R@C2[o,c])
rim=k.astype(float)
for _ in range(2):rim=np.maximum(rim,(S@rim>0)*1.)
for _ in range(10):P2=P2+(S@P2-P2)*(.6*rim)[:,None]
np.savez('body0.npz',P=P2,I=J,n0=nn,C=C2,rim=rim);print('verts',nn,'faces',len(J),'rim',(rim>0).sum())
