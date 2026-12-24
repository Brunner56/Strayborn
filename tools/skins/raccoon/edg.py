# hem of the jacket (height by angle), front edges of the jacket (x by height): from the full sculpt
import numpy as np
from scipy.ndimage import median_filter,gaussian_filter1d
h=np.load('hip.npz');V=h['V'].astype(float);x,y,z=V.T
# front edges: depth map, 1.5 mm cells
S=.0015;m=(np.abs(x)<.16)&(y<.02)&(z>.88)&(z<1.60);gx=((x[m]+.16)/S).astype(int);gz=((z[m]-.88)/S).astype(int);D=np.full((int(.72/S)+1,int(.32/S)+1),.05);np.minimum.at(D,(gz,gx),y[m]);D=median_filter(D,5)
zs=np.arange(.90,1.52,.01);out=[]
g=lambda v:np.interp(v,[.91,1.056,1.238,1.49],[.13,.107,.0885,.07]);gl=lambda v:np.interp(v,[.91,1.056,1.238,1.394,1.49],[.11,.097,.079,.062,.063])
E={-1:[],1:[]}
for zz in zs:
    r=D[int((zz-.88)/S)-2:int((zz-.88)/S)+3].mean(0)
    for s,gg in((-1,g(zz)),(1,gl(zz))):
        c=[]
        for xx in np.arange(gg-.016,gg+.016,S):
            i=lambda v:int((s*v+.16)/S);a=r[i(xx-.006)];b=r[i(xx+.004)];c.append((a-b,xx))   # shirt lies deeper (larger y)
        j=max(c);E[s].append((j[1],j[0]))
for s in E:
    e=np.array(E[s]);ex=median_filter(e[:,0],7);E[s]=gaussian_filter1d(ex,1.5);print(s,np.c_[zs,e,E[s]][::4].round(3).tolist())
# hem
A=np.arctan2(x,-(y-.0));H=[]
rr=np.hypot(x,y)
bins=np.linspace(-np.pi,np.pi,73)
for i in range(72):
    m=(A>=bins[i])&(A<bins[i+1])&(z>.86)&(z<1.02)&(rr<.30);zz=((z[m]-.86)/.004).astype(int);R=np.zeros(41);np.maximum.at(R,zz.clip(0,40),rr[m]);R=median_filter(R,3)
    d=R[3:]-R[:-3];k=d[:30].argmax();H.append((np.degrees((bins[i]+bins[i+1])/2),.86+.004*(k+1.5),d[k]))
H=np.array(H);print(H[::2].round(3).tolist());np.savez('edg.npz',zs=zs,R=E[-1],L=E[1],H=H)
