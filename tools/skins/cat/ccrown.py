# cat: the quiff left a knob on the melted crown that pushed through caps: level what stands over the scalp around it. Run once after casm.py (heat2.npz)
import numpy as np
from scipy.spatial import cKDTree
z=np.load('heat2.npz');P=z['P'].astype(float);h=np.load('hair.npy');i=np.nonzero(h&(P[:,2]>1.645))[0];st=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1));P0=P.copy()
for _ in range(4):
    Q=P[i];m=np.array([np.percentile(Q[j,2],45) for j in cKDTree(Q[:,:2]).query_ball_point(Q[:,:2],.024)]);m=np.array([m[j].mean() for j in cKDTree(Q[:,:2]).query_ball_point(Q[:,:2],.012)]);e=Q[:,2]-m-.0015;P[i,2]-=np.where(e>0,e*.75,0)*st((P0[i,2]-1.665)/.012)*st((P[i,1]+.112)/.02)
print('levelled mm',((P0-P)[i,2]*1e3).max().round(1),'top',P[h][:,2].max());np.savez('heat2.npz',P=P.astype('f4'))
