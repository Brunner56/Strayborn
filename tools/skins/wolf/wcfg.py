import numpy as np
H=1.85;YAW=0.0;OFF=(-.015,0.)
def to(P,direction=False):
    B=np.stack([-P[:,2],-P[:,0],P[:,1]],1).astype(float);c,s=np.cos(np.radians(YAW)),np.sin(np.radians(YAW));R=np.array([[c,-s,0],[s,c,0],[0,0,1]]);B=B@R.T
    if direction:return B
    z=np.load('/tmp/w/raw_y.npy');B=(B-[0,0,z[0]])*(H/(z[1]-z[0]));B[:,0]+=OFF[0];B[:,1]+=OFF[1];return B
