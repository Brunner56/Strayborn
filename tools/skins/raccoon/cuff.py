import numpy as np
from scipy.ndimage import median_filter,gaussian_filter1d
J=eval(open('joints.txt').read());h=np.load('hip.npz');V=h['V'].astype(float);out={}
for sd in'LR':
    e,w=np.array(J['forearm.'+sd]),np.array(J['hand.'+sd]);L=np.linalg.norm(w-e);u=(w-e)/L;m=(V[:,0]*(1 if sd=='L' else -1)>.225)&(V[:,2]>.85)&(V[:,2]<1.25);p=V[m]-e;t=p@u/L;X=np.cross(u,[0,1.,0]);X/=np.linalg.norm(X);Y=np.cross(u,X);r=np.hypot(p@X,p@Y);a=np.arctan2(p@Y,p@X);k=r<.11;t,r,a=t[k],r[k],a[k]
    B=np.linspace(-np.pi,np.pi,49);H=[]
    for i in range(48):
        q=(a>=B[i])&(a<B[i+1])&(t>.1)&(t<.8);b=((t[q]-.1)/.015).astype(int);R=np.zeros(47);np.maximum.at(R,b,r[q]);R=median_filter(R,3);d=R[:-3]-R[3:];d[:4]=0;d[34:]=0;j=d.argmax();H.append((.1+.015*(j+2.5),d[j],R[j],R[j+3]))
    H=np.array(H);print(sd,H[::3].round(3).tolist());out[sd]=gaussian_filter1d(median_filter(H[:,0],5,mode='wrap'),1,mode='wrap')
    # the turned-up top of the cuff
    print(out[sd][::3].round(2))
np.savez('cuff.npz',B=(B[1:]+B[:-1])/2,**out)
