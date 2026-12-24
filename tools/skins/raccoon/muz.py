# whisker stumps off the muzzle: the short-furred white part is ironed; nose, mouth line and eyes stay
import numpy as np
from scipy.sparse import coo_matrix,diags
b=dict(np.load('body1.npz'));P,I,C=b['P'].astype(float),b['I'],b['C'];n=len(P);E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);E=np.r_[E,E[:,::-1]];A=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)).tocsr();A.data[:]=1;A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def sm(X,k):
    X=X.astype(float)
    for _ in range(k):X=X*.4+(A@X)*.6
    return X
x,y,z=P.T;l=sm(C@[.3,.59,.11]/255,3);st=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
nose=np.linalg.norm((P-[0,-.315,1.567])/[.036,.036,.034],axis=1)
w=st((-.165-y)/.03)*st((z-1.538)/.012)*st((1.628-z)/.012)*st((nose-1)/.25)*st((np.abs(x)-.006)/.012)*((l>.22)|(np.abs(x)>.03))
w=np.clip(sm(w,3),0,1);Q=P.copy()
# every point is dropped onto a smooth sheet fitted through the skin round it; crowded little triangles (the stumps) count for their area only
from scipy.spatial import cKDTree
fa=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);ar=np.bincount(I.ravel(),np.repeat(np.linalg.norm(fa,axis=1),3),n)+1e-12
N=np.stack([np.bincount(I.ravel(),np.repeat(fa[:,k],3),n) for k in range(3)],1);Ns=sm(N,12);Ns/=np.linalg.norm(Ns,axis=1,keepdims=True)
r=np.nonzero(z>1.5)[0];r=r[y[r]<-.12];T=cKDTree(P[r]);ii=np.nonzero(w>.02)[0]
for it in range(2):
    T=cKDTree(Q[r]);Q2=Q.copy()
    for v in ii:
        j=r[T.query_ball_point(Q[v],.015)];j=j[Ns[j]@Ns[v]>.3];D=Q[j]-Q[v];nn=Ns[v];a=np.cross(nn,[0,0,1.]);a/=np.linalg.norm(a);c=np.cross(nn,a);u,t,h=D@a/.015,D@c/.015,D@nn
        B=np.stack([np.ones_like(u),u,t,u*u,u*t,t*t],1);g=ar[j]*np.exp(-(u*u+t*t)*2);m=g.copy()
        for _ in range(6):
            k=np.linalg.lstsq(B*np.sqrt(m)[:,None],h*np.sqrt(m),rcond=None)[0];e=h-B@k;m=g/(1+(np.maximum(e,0)/.0004)**2+(np.minimum(e,0)/.0012)**2)
        Q2[v]+=nn*k[0]*w[v]
    Q=Q2
q_=np.zeros(n);q_[ii]=1
for _ in range(8):Q+=(A@Q-Q)*(.5*w)[:,None]
d=np.linalg.norm(Q-P,axis=1)*1e3;print('iron',(w>.5).sum(),'moved mm',np.percentile(d[w>.5],[50,90,99,100]).round(2));b['P']=Q.astype('f4');np.savez('body.npz',**b)
