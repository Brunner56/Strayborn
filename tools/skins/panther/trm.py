import numpy as np
from wcfg import to
from PIL import Image
from scipy.spatial import cKDTree
z=np.load('raw.npz');V=to(z['P']);U=z['U'];M=np.asarray(Image.open('hi_rm.png'));u=(U[:,1]*M.shape[0]).astype(int)%M.shape[0],(U[:,0]*M.shape[1]).astype(int)%M.shape[1];X=M[u].astype('f4')
P=np.load('body.npz')['P'];k=cKDTree(V).query(P,k=12,workers=-1)[1];X=X[k].mean(1);np.savez('trm.npz',R=X[:,1],M=X[:,2])
b=np.load('body.npz');np.savez('rmv.npz',P=b['P'],I=b['I'],C=np.stack([X[:,1],X[:,2],X[:,1]*0],1));print(np.percentile(X[:,1],[1,10,50,90,99]),np.percentile(X[:,2],[1,10,50,90,99]))
