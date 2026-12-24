import numpy as np
from scipy.ndimage import median_filter,gaussian_filter1d
J=eval(open('joints.txt').read());h=np.load('hip.npz');V=h['V'].astype(float);c=dict(np.load('cuff.npz'))
for sd in'LR':
    e,w=np.array(J['forearm.'+sd]),np.array(J['hand.'+sd]);L=np.linalg.norm(w-e);u=(w-e)/L;m=(V[:,0]*(1 if sd=='L' else -1)>.218)&(V[:,2]>.95)&(V[:,2]<1.30);p=V[m]-e;t=p@u/L;X=np.cross(u,[0,1.,0]);X/=np.linalg.norm(X);Y=np.cross(u,X);r=np.hypot(p@X,p@Y);a=np.arctan2(p@Y,p@X);k=r<.12;t,r,a=t[k],r[k],a[k]
    B=np.linspace(-np.pi,np.pi,49);H=[]
    for i in range(48):
        q=(a>=B[i])&(a<B[i+1])&(t>-.35)&(t<.40);b=((t[q]+.35)/.015).astype(int).clip(0,49);R=np.zeros(50);np.maximum.at(R,b,r[q]);R=median_filter(R,3);d=R[3:]-R[:-3];d[:5]=0;d[42:]=0;j=d.argmax();H.append((-.35+.015*(j+1.5),d[j]))
    H=np.array(H);print(sd,[tuple(v) for v in H[::2].round(3).tolist()]);c[sd+'t']=H[:,0];c[sd+'d']=H[:,1]
np.savez('cuff.npz',**c)
