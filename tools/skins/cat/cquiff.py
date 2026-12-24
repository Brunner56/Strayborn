# cat: the melted quiff behind the long lock still stood through the peak of the leather cap: sink it; the strands over it keep their shape. Run once after cpaw.py (heat2.npz)
import numpy as np
from scipy.spatial import cKDTree
P=np.load('heat2.npz')['P'].astype(float);h=np.load('hair.npy');K=np.round(np.load('kindv.npy'));st=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1));C=np.array([0,.02,1.60])
i=np.nonzero(h&(P[:,1]<-.05)&(P[:,2]>1.60))[0];o=(~h)&(P[:,2]>1.55);d=cKDTree(P[o]).query(P[i])[0];w=st(d/.016)*st((P[i,2]-1.605)/.02)*st((-.055-P[i,1])/.03);v=P[i]-C;r=np.linalg.norm(v,axis=1);print(len(i),'r',np.percentile(r,[5,50,95]).round(3),'w>.5',(w>.5).sum())
s=np.array([np.percentile(r[j],30) for j in cKDTree(P[i]).query_ball_point(P[i],.03)]);cut=np.clip(r-s,0,None)*.5+.008;P[i]-=v/r[:,None]*(cut*w)[:,None];print('sunk mm',(cut*w*1e3).max().round(1));np.savez('heat2.npz',P=P.astype('f4'))
