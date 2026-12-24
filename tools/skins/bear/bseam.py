# bear: where the vest ends and the flannel begins, for the vest dyes. A flood from sure vest and sure flannel that finds it hard to cross a
# crease, so the line falls in the fold under the collar and round the armholes (colour alone cannot tell a black check from black leather)
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
def seam(kd,P,I,C,fl,z0=1.02):
    n=len(P);f=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);N=np.zeros_like(P);[np.add.at(N,I[:,i],f) for i in range(3)];N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    E=np.unique(np.sort(np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]),1),axis=0);A=coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr();dg=np.maximum(np.asarray(A.sum(1)).ravel(),1)[:,None]
    S=C.copy();Ns=N.copy()
    for _ in range(3):S=S*.4+(A@S)/dg*.6
    for _ in range(2):Ns=Ns*.4+(A@Ns)/dg*.6
    r,g,b=S.T;red=(r/np.maximum(g,.01)>2.1)&(r-b>.12)&(r>.24)&fl
    use=np.isin(kd,[0,3,5])&(P[:,2]>z0)&(np.abs(P[:,0])<.36)&((kd!=0)|fl)
    d=P[E[:,1]]-P[E[:,0]];L=np.linalg.norm(d,axis=1)+1e-9;cv=np.maximum(0,-((Ns[E[:,1]]-Ns[E[:,0]])*d).sum(1)/L);w=L*(1+250*cv)
    k=use[E].all(1);G=coo_matrix((w[k],(E[k,0],E[k,1])),shape=(n,n)).tocsr()
    nov=use&(kd!=3);deep=use&(kd==3)&(dijkstra(coo_matrix((L[k],(E[k,0],E[k,1])),shape=(n,n)).tocsr(),directed=False,indices=np.nonzero(nov)[0],min_only=True)>.018)
    a=dijkstra(G,directed=False,indices=np.nonzero(deep)[0],min_only=True);c=dijkstra(G,directed=False,indices=np.nonzero(red)[0],min_only=True)
    o=kd.copy();v=use&(a<c);o[v]=3;q=use&(c<=a)&(kd==3);o[q]=0
    # stray specks join what is round them
    for _ in range(4):
        m=np.isin(o,[3,4]).astype(float);h=(A@m)/dg[:,0];o[use&(h>.6)&(o!=3)]=3;o[use&(h<.4)&(o==3)]=0
    # scraps of "vest" cut off from the rest, up in the neck fur, are not the vest
    from scipy.sparse.csgraph import connected_components
    q=np.isin(o,[3,4]);k=q[E].all(1);Lc=connected_components(coo_matrix((np.ones(k.sum()),(E[k,0],E[k,1])),shape=(n,n)),directed=False)[1];big=np.bincount(Lc)[Lc]>1500;s=(o==3)&~big&(P[:,2]>1.36);print('scraps',s.sum(),P[s].mean(0) if s.any() else '');o[s]=0
    # 7: vest leather down inside the armholes. It takes the dye, but stays in the shade when a raised arm turns it to the light
    from scipy.spatial import cKDTree
    q=(o==3)&(np.abs(P[:,0])>.19)&(P[:,2]>1.08)&(P[:,2]<1.50);t=np.isin(o,[0,5])&fl&(np.abs(P[:,0])>.19);o[q&((kd==5)|(cKDTree(P[t]).query(P)[0]<.012))]=7;print('armhole edge',(o==7).sum())
    print('to vest',(o==3).sum()-((o==3)&(kd==3)).sum(),'to flannel',((kd==3)&(o!=3)).sum());return o
