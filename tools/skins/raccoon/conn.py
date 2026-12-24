import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc
b=np.load('body.npz');P,I=b['P'],b['I'];n=len(P);E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]])
for q in(1,-1):
    for z0 in np.arange(.8,1.32,.02):
        m=(P[:,2]>z0-.004)&(P[:,2]<z0+.024)&(P[:,2]<1.322)&(P[:,0]*q>0);e=E[m[E].all(1)];k,l=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),False)
        ii=np.nonzero(m)[0];big=[c for c in np.unique(l[ii]) if (l[ii]==c).sum()>15];
        for c in big:
            s=ii[l[ii]==c];x=P[s,0]*q
            if x.min()<.17 and x.max()>.27:
                g=s[(x>.19)&(x<.225)];print(q,round(z0,2),'joined',len(s),x.min().round(3),x.max().round(3),'y of points near crease',np.unique(P[g,1].round(2)))
