import numpy as np
b=np.load('body0.npz');P=b['P'].astype(float);I=b['I'];out={}
for q in(1,-1):
    L=[]
    for h in np.arange(1.205,1.361,.0125):
        T=P[I]*[q,1,1];T=T[(T[:,:,2].min(1)<h)&(T[:,:,2].max(1)>h)];p=[]
        for t in T:
            for a,c in((0,1),(1,2),(2,0)):
                if (t[a,2]-h)*(t[c,2]-h)<0:p.append(t[a]+(t[c]-t[a])*(h-t[a,2])/(t[c,2]-t[a,2]))
        p=np.array(p);w=(.19,.24) if q>0 else (.185,.235);p=p[(p[:,0]>w[0])&(p[:,0]<w[1])&(p[:,1]>-.13)]
        for s,sg in((p[p[:,1]<.042],1),(p[p[:,1]>.042],-1)):
            if len(s)<3:continue
            i,j=s[:,0].argmin(),s[:,0].argmax();l=s[i,1]+(s[j,1]-s[i,1])*(s[:,0]-s[i,0])/(s[j,0]-s[i,0]);L.append(tuple(s[np.argmax((s[:,1]-l)*sg)].round(4)))
    L=np.array(L);k=np.linalg.lstsq(np.c_[np.ones(len(L)),L[:,1:]],L[:,0],rcond=None)[0];r=L[:,0]-(k[0]+L[:,1:]@k[1:]);print(q,k.round(3));print(np.c_[L,r.round(4)]);out[q]=[tuple(map(float,l)) for l in L]
open('cr.txt','w').write(repr(out))
