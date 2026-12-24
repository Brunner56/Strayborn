# a short mohawk: a strip of upright hair from the long bangs, between the ears, down to the nape. Adds to hstr.npz -> hcrest.npz (same layout; c marks its strands)
import numpy as np
from scipy.spatial import cKDTree as KT
b=np.load('body.npz');P=np.load('heat2.npz')['P'].astype(float);I=b['I'];rg=np.random.default_rng(11);N_S=5200
Nf=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);N=np.zeros_like(P)
for i in range(3):
    for k in range(3):N[:,k]+=np.bincount(I[:,i],Nf[:,k],len(P))
N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
# the line it stands on, front to back: x, y, z of the scalp, half width, length
LN=np.array([[-.007,-.097,1.652,.026,.044],[-.004,-.075,1.658,.027,.054],[-.001,-.050,1.659,.023,.064],[-.002,-.022,1.655,.023,.070],[-.002,.006,1.643,.024,.070],[-.002,.032,1.623,.024,.067],[-.002,.054,1.600,.023,.062],[-.002,.072,1.570,.021,.056],[-.002,.086,1.540,.018,.050],[-.002,.092,1.515,.014,.042],[-.002,.086,1.492,.010,.034]])
d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(LN[:,:3],axis=0),axis=1))];T=d[-1];at=lambda s,c:np.interp(s,d,LN[:,c]);C=lambda s:np.stack([at(s,0),at(s,1),at(s,2)],-1)
head=(P[:,2]>1.47)&(np.abs(P[:,0])<.05)&(P[:,1]>-.13);H=P[head];HN=N[head]
for _ in range(1):kt=KT(H)
# locks: each is a tapered, slightly curved bundle with its own root patch, lean, length and twist; its strands gather towards the point
NL=64;R=[]
fr=lambda s:(lambda t:t/np.linalg.norm(t))(C(min(s+.004,T))-C(max(s-.004,0)))
row=np.arange(NL)%3-1;ls=(np.arange(NL)+rg.uniform(.15,.85,NL))/NL*T
for L_ in range(NL):
    s0=ls[L_];w=at(s0,3);u0=row[L_]*.62+rg.uniform(-.16,.16);f=s0/T;mid=1-.20*abs(u0);tg=fr(s0);up=np.cross(tg,[-1,0,0]);up*=np.sign(up[2]*.4+up[1]*.6+1e-9);up/=np.linalg.norm(up);X_=np.array([1.,0,0])
    ln=at(s0,4)*rg.choice([.78,.95,1.08,1.28],p=[.2,.35,.3,.15])*mid;front=np.clip((.050-s0)/.050,0,1);sw=rg.normal(0,.15)+u0*.30+.06+.60*front;back=.85+.30*f+rg.uniform(-.16,.20)
    dr=up+tg*back+X_*sw;dr/=np.linalg.norm(dr);bend=tg*rg.uniform(.10,.24)-up*rg.uniform(.05,.15)+X_*(rg.normal(0,.09)+.12*front);rs,ru=rg.uniform(.0115,.0155),rg.uniform(.0070,.0095)*(w/.021)
    for i in range(int(round(N_S/NL))):
        q=np.sqrt(rg.random());th=rg.uniform(0,2*np.pi);a_,b_=q*np.cos(th),q*np.sin(th);s1=np.clip(s0+a_*rs,0,T);x=np.clip(u0*w+b_*ru,-w*1.05,w*1.05);g=C(s1)+X_*x
        dd,j=kt.query(g+up*.01,12);n=HN[j].mean(0);n/=np.linalg.norm(n);pr=H[j].mean(0);root=g-n*((g-pr)@n)-n*.002
        c0=C(s0)+X_*u0*w;dd,j=kt.query(c0+up*.01,12);cr=c0-n*((c0-H[j].mean(0))@n)
        l=ln*(1-.42*q*q*rg.random())*rg.uniform(.93,1.02);v=np.linspace(0,1,9)[:,None];ax=cr+(n*.35+dr*.65)*l*v*(1-v)+dr*l*v*v*1.0+dr*l*v*(1-v)*.9+bend*l*v**2.2
        off=root-cr;gather=(1-v**1.15*.90)*(1+.30*v*(1-v)*4*.5);X=ax+off*gather
        if rg.random()<.025:X=X+v**2*rg.normal(0,.0045,3)
        # rounded like a real lock: the normals turn outward from its middle
        rad=off-dr*(off@dr);rr=rad/(np.sqrt(rs*ru));nn=rr*1.05+up*.40+tg*.25*(-1 if a_<0 else 1)*0+X_*np.sign(u0)*abs(u0)*.55+n*.12+rg.normal(0,.07,3);nn=np.repeat((nn/np.linalg.norm(nn))[None],9,0)
        lay=.86+.14*((L_*7)%5)/4;sh=np.clip((.44+.56*np.clip(v[:,0]*1.7,0,1)**.8)*lay*(1-.30*np.clip(-a_,0,1)*q),0,1)
        R.append((X,nn,v[:,0],sh))
Pp,Np,t_,s_=[np.concatenate([r[k] for r in R]) for k in range(4)];o=np.arange(len(R)+1)*9;np.savez('hcrest.npz',P=Pp,N=Np,t=t_,s=s_,o=o,root=Pp[o[:-1]]);print(len(R),Pp.min(0),Pp.max(0))
z=np.load('hstr.npz');P0,o0=z['P'],z['o'];np.savez('hstr_all.npz',P=np.vstack([P0,Pp]),N=np.vstack([z['N'],Np]),t=np.r_[z['t'],t_],s=np.r_[z['s'],s_],o=np.r_[o0,o[1:]+o0[-1]],c=np.r_[np.zeros(len(o0)-1),np.ones(len(R))])
