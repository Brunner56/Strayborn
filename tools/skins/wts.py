import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix,diags
z=np.load('heat.npz');W,G,Q,P=z['W'],list(z['G']),z['Q'],z['P'];C=np.load('lo_c.npy')/255.
n=len(P);I=np.fromfile('lo_i.u32','u4').reshape(-1,3);_,inv=np.unique(I,return_inverse=True);I=inv.reshape(-1,3)
d,k=cKDTree(Q).query(P,k=6,workers=-1);w=1/(d+2e-3)**2;w/=w.sum(1,keepdims=True)
Wl=(W[k]*w[...,None]).sum(1)
E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);E=np.concatenate([E,E[:,::-1]])
A=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)).tocsr();A.data[:]=1;A=diags(1/np.maximum(A.sum(1).A1 if hasattr(A.sum(1),'A1') else np.asarray(A.sum(1)).ravel(),1))@A
sm=lambda X,it,a=.6:[X:=X*(1-a)+(A@X)*a for _ in range(it)][-1]
# tail membership: warm or cream colour behind the seat, grown over the mesh
T=np.array([(0,-.02,.86),(-.06,.10,.75),(-.15,.18,.61),(-.215,.215,.49),(-.285,.22,.36)])
best=np.full(n,9.);u=np.zeros(n)
for i in range(4):
    a,b=T[i],T[i+1];v=b-a;t=np.clip((P-a)@v/(v@v),0,1);q=np.linalg.norm(P-a-t[:,None]*v,axis=1);m=q<best;best[m]=q[m];u[m]=i+t[m]
warm=(C[:,0]-C[:,2]>.22)&(C[:,0]>.25);cream=C.min(1)>.45
seed=((P[:,1]>.03)&(best<.3)&(P[:,2]>.3)).astype(float)
near=(P[:,1]>-.115)&(P[:,1]<=.03)&(P[:,2]>.42)&(P[:,2]<1.0)&(best<.33)&(warm|cream)&(P[:,0]<.115)&(P[:,0]>np.where(P[:,2]>.8,-.115,-.26))&(warm|(P[:,2]<.72))
legs=(np.abs(P[:,0])<.24)&(P[:,2]<.42)&(P[:,1]<.06)
tl=np.clip(seed+near,0,1)*(~legs);tl=sm(tl,6);tl=np.clip((tl-.3)/.4,0,1)
print('tail verts',(tl>.5).sum())
TW=np.zeros((n,4));i=np.minimum(3,np.floor(u-.5+1e-9).clip(0).astype(int));f=np.clip(u-.5-i,0,1);TW[np.arange(n),i]+=1-f;TW[np.arange(n),np.minimum(3,i+1)]+=f
root=np.clip(1-u/.45,0,1);root=root*root*(3-2*root)
g=G.index
# collar, scarf and lapels stay with the chest when the head turns
fur=(warm&(C[:,0]-C[:,1]>.12)&(C[:,1]>.2))|cream
coll=((P[:,2]<1.475)&~fur&((P[:,1]>-.2)|(P[:,2]<1.41))).astype(float)*np.clip((1.49-P[:,2])/.02,0,1)
coll=np.clip(sm(coll,8)*1.4-.2,0,1)
mv=Wl[:,g('head')]*coll;Wl[:,g('head')]-=mv;Wl[:,g('neck')]+=mv
mv=Wl[:,g('neck')]*coll*.75;Wl[:,g('neck')]-=mv;Wl[:,g('chest')]+=mv
# arms: hands rigid past the wrist, belt and hem on the hips
Wl=sm(Wl,4)
F=np.zeros((n,len(G)+4));F[:,:len(G)]=Wl*(1-tl[:,None]);F[:,len(G):]=TW*(tl*(1-root))[:,None];F[:,g('hips')]+=tl*root
o=np.argsort(-F,1);r=np.take_along_axis(F,o,1);r[:,4:]=0;r/=r.sum(1,keepdims=True)
F[:]=0;np.put_along_axis(F,o,r,1)
np.savez('wts.npz',F=F.astype('f4'),names=np.array(G+[f'tail.{i}' for i in range(4)]),tl=tl,coll=coll)
