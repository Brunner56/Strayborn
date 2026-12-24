# long strands: each one runs along the flow over the sculpted locks from the parting to a tip -> hstr.npz (P points, N normals, t 0..1, s light in the folds, o where each strand starts)
import numpy as np
from scipy.spatial import cKDTree as KT
import sys
z=np.load('hflow.npz');P,I,N,D,h=[z[k] for k in('P','I','N','D','h')];rg=np.random.default_rng(5);n=int(sys.argv[1]) if len(sys.argv)>1 else 10500
from scipy.sparse import coo_matrix
t=KT(P);PART=np.array([-.030,-.090,1.668]);ST=.0022
A=np.linalg.norm(np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]),axis=1);hf=h[I].mean(1);A=A*(1+.8*np.clip(hf/.003,-1,1));f=rg.choice(len(I),n,p=A/A.sum());w=rg.dirichlet([1,1,1],n);X0=(P[I[f]]*w[...,None]).sum(1);N0=N[I[f]].mean(1);N0/=np.linalg.norm(N0,axis=1,keepdims=True)
def look(X,Np):
    d,j=t.query(X,10);a=np.clip((N[j]*Np[:,None]).sum(2),0,1)**2+1e-4;w=a/(d+.0007)**2;w/=w.sum(1,keepdims=True);nn=(N[j]*w[...,None]).sum(1);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9;dd=(D[j]*w[...,None]).sum(1);c=(P[j]*w[...,None]).sum(1);return d[:,0],nn,dd,c,(h[j]*w).sum(1)
def trace(sg,mx):
    X,Nn,V=X0.copy(),N0.copy(),np.zeros((n,3));live=np.ones(n,bool);out=[];first=True
    for s in range(mx):
        d,nn,dd,c,hh=look(X,Nn);dd-=nn*(dd*nn).sum(1,keepdims=True);dd/=np.linalg.norm(dd,axis=1,keepdims=True)+1e-9;dd*=sg
        live&=first|((dd*V).sum(1)>.75);V=dd if first else V*.72+dd*.28;V/=np.linalg.norm(V,axis=1,keepdims=True)+1e-9;first=False
        off=((X-c)*nn).sum(1,keepdims=True);X=X-nn*off*.6;live&=d<.0032;
        if sg<0:live&=np.linalg.norm(X-PART,axis=1)>.010
        out.append((X.copy(),nn.copy(),hh.copy(),live.copy()));X=X+V*ST;Nn=nn
        if not live.any():break
    return out,V
dn,_=trace(1,130);up,_=trace(-1,130);R=[];L=[];B0=[]
for i in range(n):
    a=[(q[0][i],q[1][i],q[2][i]) for q in dn if q[3][i]];b=[(q[0][i],q[1][i],q[2][i]) for q in up[1:] if q[3][i]]
    if len(a)+len(b)<9:continue
    s=b[::-1]+a;X=np.array([q[0] for q in s]);Nn=np.array([q[1] for q in s]);hh=np.array([q[2] for q in s])
    B0.append((X,Nn,hh))
# where does each strand stop: at the real tip of a lock, or half way down with others running on beside it?
Q=np.concatenate([b[0] for b in B0]);rem=np.concatenate([(len(b[0])-1-np.arange(len(b[0])))*ST for b in B0]);G=np.concatenate([np.gradient(b[0],axis=0) for b in B0]);G/=np.linalg.norm(G,axis=1,keepdims=True)+1e-9
go=rem>.022;kq=KT(Q[go]);Gq=G[go];n_mid=0
for X,Nn,hh in B0:
    m=len(X);X=X[:max(9,m-int(rg.integers(2,7)))];Nn=Nn[:len(X)];hh=hh[:len(X)];m=len(X);e=X[-1]-X[max(0,m-14)];e/=np.linalg.norm(e)+1e-9
    j=kq.query_ball_point(X[-1],.0045);mid=len(j)>0 and (Gq[j]@e>.75).sum()>40;n_mid+=mid
    if mid and rg.random()<.75:continue
    # hairs in a lock do not all reach its tip, and those that do run on a little past it
    if rg.random()<.6:
        c=int(m*(1-.4*rg.random()**1.6));X,Nn,hh=X[:c],Nn[:c],hh[:c]
    elif not mid:
        k=int(rg.uniform(1,8));tl=[X[-1]]
        for _ in range(k):e=e+np.array([0,0,-.035]);e/=np.linalg.norm(e);tl.append(tl[-1]+e*ST)
        X=np.vstack([X,tl[1:]]);Nn=np.vstack([Nn,np.repeat(Nn[-1:],k,0)]);hh=np.r_[hh,np.repeat(hh[-1],k)]
    m=len(X)
    if m<9:continue
    for _ in range(5):X[1:-1]=X[1:-1]*.5+(X[:-2]+X[2:])*.25
    u=np.linspace(0,1,m);fly=rg.random()<.05;lift=.0003+.0011*rg.random()**2+(fly*rg.uniform(.002,.006))*u**1.5;X=X+Nn*(np.sin(np.pi*np.clip(u*1.15,0,.5))**.7*lift)[:,None]
    # a slow drift of its own, so neighbours do not lie like combed wire
    ph=rg.uniform(0,6.28,2);sd=np.cross(Nn,np.gradient(X,axis=0));sd/=np.linalg.norm(sd,axis=1,keepdims=True)+1e-9;X=X+sd*((.0007+.002*fly)*u*np.sin(u*rg.uniform(3,8)+ph[0]))[:,None]
    ln=m*ST;k=int(np.clip(round(ln/.0095),4,26))+1;v=np.linspace(0,m-1,k);ii=v.astype(int).clip(0,m-2);fr=(v-ii)[:,None];g=lambda Q:Q[ii]*(1-fr)+Q[ii+1]*fr;R.append((g(X),g(Nn),g(hh[:,None])[:,0],np.linspace(0,1,k)));L.append(ln)
# tips: the hairs that end close together are drawn into one point, sideways only, so every lock ends fine and not like a brush
en=np.array([r[0][-1] for r in R]);ed=np.array([r[0][-1]-r[0][-3] for r in R]);ed/=np.linalg.norm(ed,axis=1,keepdims=True)+1e-9;kt=KT(en);c=en.copy()
for _ in range(3):c=np.array([c[j].mean(0) for j in kt.query_ball_point(c,.011)])
for i,r in enumerate(R):
    d=c[i]-en[i];d-=ed[i]*(d@ed[i]);l_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(r[0],axis=0),axis=1))];w=np.clip(1-(l_[-1]-l_)/min(.055,l_[-1]),0,1);r[0][:]=r[0]+d*(.72*w*w*(3-2*w))[:,None]
P_=np.concatenate([r[0] for r in R]);N_=np.concatenate([r[1] for r in R]);H_=np.concatenate([r[2] for r in R]);t_=np.concatenate([r[3] for r in R]);o=np.r_[0,np.cumsum([len(r[0]) for r in R])]
s=np.clip(.62+H_/.0032*.42,.06,1);L=np.array(L);print('mid',n_mid,'strands',len(R),'points',len(P_),'length',np.quantile(L,[.05,.5,.95]),'light',np.quantile(s,[.05,.5,.95]));np.savez('hstr.npz',P=P_,N=N_,t=t_,s=s,o=o)
# the dyed lock: strands that run over the purple of the painted model -> hstr.npz gets d (1 = dyed) per strand
b_=np.load('body.npz');C=b_['C'].astype(float);C=C/255. if C.max()>1.5 else C;Pb=np.load('heat2b.npz')['P'].astype(float);hk=np.round(np.load('kindv.npy'))==9;pu=(np.minimum(C[:,0],C[:,2])/np.maximum(C[:,1],.02)>1.55)&(C.max(1)>.12);w_=KT(Pb[hk]).query(P_,3)[1];v=pu[hk][w_].mean(1);dy=np.array([v[a:q].mean() for a,q in zip(o[:-1],o[1:])])>.5
print('dyed strands',dy.sum());np.savez('hstr.npz',P=P_,N=N_,t=t_,s=s,o=o,d=dy)
