import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc
from scipy.interpolate import CubicSpline
X=np.array([(-.004,.140,.93),(-.004,.168,.88),(-.003,.190,.80),(0,.200,.70),(0,.212,.60),(-.002,.220,.50),(-.003,.223,.40),(-.004,.221,.30),(-.004,.216,.20),(-.004,.211,.12),(-.004,.210,.076)])
k=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];np.save('tailx.npy',CubicSpline(k,X)(np.linspace(0,k[-1],43)))
b=np.load('body.npz');P,I=b['P'],b['I'];E=np.r_[I[:,:2],I[:,1:],I[:,[2,0]]]
for top in(.92,.88,.84,.80,.74,.66,.58,.5,.4,.3):
    m=(P[:,2]<top)&(P[:,2]>.0);e=E[m[E].all(1)];n,l=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(P),)*2),False)
    tl=l[np.nonzero(m&(P[:,1]>.27))[0]];t=np.bincount(tl).argmax();s=l==t;q=P[s];print(top,s.sum(),'x',q[:,0].min().round(3),q[:,0].max().round(3),'y',q[:,1].min().round(3),q[:,1].max().round(3))
