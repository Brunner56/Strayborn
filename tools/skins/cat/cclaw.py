# clean claws: the generator drew half of them as smudges. A small curved cone at each fingertip -> body.npz (claw: 1 on the new points)
import numpy as np
b=dict(np.load('body_pit.npz'));P,I=b['P'].astype(float),b['I'];n0=len(P);NP=[];NI=[];tips=[]
BY={1:[(-.046,.010),(-.018,.009),(.008,.008),(.030,.008)],-1:[(-.046,.010),(-.018,.009),(.008,.008),(.030,.008)]}
for s in(1,-1):
    h=(P[:,0]*s>.27)&(P[:,2]<.80)
    L=[]
    for yb,w in BY[s]:
        m=h&(abs(P[:,1]-yb)<w);q=P[m];d=np.array([-s*.62,-.12,-.78]);d/=np.linalg.norm(d);k=np.argsort(-(q@d))[:14];L.append((q[k].mean(0),d,.0125,.0034))
    th=np.array([s*.289,-.055,.787]);L.append((th,np.array([-s*.10,-.28,-.95])/np.linalg.norm([.10,.28,.95]),.0135,.0036))
    for c,d,ln,r in L:
        side=np.cross(d,[s*1.,0,0]);side/=np.linalg.norm(side);up=np.cross(side,d)   # up: the back of the finger
        if up[0]*s<0:up=-up
        base=len(NP)+n0;K,S=7,10;c0=c-d*.0045
        for i in range(K):
            t=i/K;cc=c0+d*ln*1.36*t-up*(.0042*t**2);rr=r*(1-t**1.6)*(1.0)+.0002
            for j in range(S):
                a=2*np.pi*j/S;NP.append(cc+side*np.cos(a)*rr*.78+up*np.sin(a)*rr)
        NP.append(c0+d*ln*1.36-up*.0042);tipi=len(NP)-1+n0;NP.append(c0-d*.001);bi=len(NP)-1+n0
        f=[]
        for i in range(K-1):
            for j in range(S):a,b_,c_,e=base+i*S+j,base+i*S+(j+1)%S,base+(i+1)*S+j,base+(i+1)*S+(j+1)%S;f+=[(a,b_,e),(a,e,c_)]
        for j in range(S):f+=[(base+(K-1)*S+j,base+(K-1)*S+(j+1)%S,tipi),(base+(j+1)%S,base+j,bi)]
        f=np.array(f);Q=np.array(NP);X=lambda i:Q[i-n0];v=(np.cross(X(f[:,1])-X(f[:,0]),X(f[:,2])-X(f[:,0]))*(X(f).mean(1)-X(f).mean((0,1)))).sum()
        if v<0:f=f[:,::-1]
        NI.append(f);tips.append(c)
print(np.round(tips,3).tolist());m=len(NP)
b['P']=np.r_[P,NP].astype('f4');b['I']=np.r_[I,np.concatenate(NI)].astype(I.dtype);b['C']=np.r_[b['C'],np.full((m,3),14.)];b['rim']=np.r_[b['rim'],np.zeros(m,b['rim'].dtype)];b['side']=np.r_[b['side'],np.zeros(m,'i1')];b['claw']=np.r_[np.zeros(n0,bool),np.ones(m,bool)]
np.savez('body.npz',**b);print(n0,'->',len(b['P']),len(b['I']))
