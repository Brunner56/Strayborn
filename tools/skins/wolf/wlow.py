import numpy as np
from wcfg import to
from PIL import Image
from scipy.spatial import cKDTree
P=np.fromfile('lo_p.f32','f4').reshape(-1,3);I=np.fromfile('lo_i.u32','u4').reshape(-1,3);u,inv=np.unique(I,return_inverse=True);P=to(P[u]);I=inv.reshape(-1,3)
z=np.load('raw.npz');V=to(z['P']);C=np.asarray(Image.open('hi_basecolor.png'));U=z['U'];uv=lambda U:(( U[:,1]*4096).astype(int)%4096,(U[:,0]*4096).astype(int)%4096)
VC=C[uv(U)];d,k=cKDTree(V).query(P,k=12,workers=-1);n=to(z['N'],True)
print('dist',d[:,0].max(),P.min(0),P.max(0),len(P),len(I));np.savez('low.npz',P=P,I=I,C=VC[k].mean(1).astype('u1'),N=n[k[:,0]]);np.savez('hip.npz',V=V.astype('f4'),C=VC)
