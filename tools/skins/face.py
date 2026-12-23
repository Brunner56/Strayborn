# take stray spikes off the muzzle, brow and scarf in the game mesh (fur grows there anyway)
import numpy as np
from scipy.sparse import coo_matrix,diags
z=dict(np.load('/tmp/w/heat2.npz'));P=z.get('P0',z['P']).astype(float).copy();z['P0']=z['P'].copy() if 'P0' not in z else z['P0']
I=np.load('/tmp/w/uvc.npz')['I'];n=len(P);E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);E=np.concatenate([E,E[:,::-1]])
A=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)).tocsr();A.data[:]=1;A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
x,y,h=P[:,0],P[:,1],P[:,2]
face=(y<-.2)&(h>1.425)&(h<1.6)&(np.abs(x+.022)<.085)&~((y<-.325)&(h<np.where(x>-.014,1.481,1.49)))&~((h<1.475)&(np.abs(x+.022)<.06))&~((np.abs(h-1.52)<.013)&(np.abs(np.abs(x+.021)-.0405)<.024))
S=P.copy()
for _ in range(25):S=S*.4+(A@S)*.6
d=np.linalg.norm(P-S,axis=1);k=np.where(face,np.clip((d-.0008)/.001,0,1),0)
for _ in range(3):k=np.maximum(k,((A@(k>.6).astype(float))>.15)*face*1.)
Q=P.copy()
for _ in range(12):Q=Q+(A@Q-Q)*(.7*k)[:,None]
print('smoothed',(k>.1).sum(),'max move mm',np.abs(Q-P).max()*1000);z['P']=Q.astype('f4');np.savez('/tmp/w/heat2.npz',**z)
