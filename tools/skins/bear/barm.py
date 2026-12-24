# bear: the armholes. The edge between vest and sleeve is redrawn as one smooth line (seam.npy: metres from it, + = vest), and the strip on both sides,
# which the fold hid from the generator and which opens when an arm goes up, is painted on from the clean cloth and leather beside it
import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix,diags
from scipy.spatial import cKDTree
b=np.load('body.npz');u=np.load('uvc.npz');I=u['I'];uv=u['uv'];P=np.load('heat2b.npz')['P'].astype(float);kd=np.load('kindv.npy').astype(int);n=len(P)
E=np.unique(np.sort(np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]),1),axis=0);A=coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr();dg=np.maximum(np.asarray(A.sum(1)).ravel(),1);W=diags(1/dg)@A
st=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1));X,Y,Z=P.T
zn=(abs(X)>.150)&(Z>1.05)&(Z<1.53)&np.isin(kd,[0,3,5,7])
f=np.where(np.isin(kd,[3,4,7]),1.,-1.);f0=f.copy()
for _ in range(14):f=np.where(zn,.4*f+.6*(W@f),f0)
c=(f[E[:,0]]>0)!=(f[E[:,1]]>0);c&=zn[E].all(1)
from scipy.sparse.csgraph import connected_components as cc_
# the armhole is the longest line on each side; the rest are the collar and buttons
v_=np.zeros(n,bool);v_[E[c].ravel()]=1;k=v_[E].all(1);lb=cc_(coo_matrix((np.ones(k.sum()),(E[k,0],E[k,1])),shape=(n,n)),directed=False)[1];best=[np.bincount(lb[v_&(q*X>0)]).argmax() for q in(1,-1)];c&=np.isin(lb[E[:,0]],best);e=E[c];t=(f[e[:,0]]/(f[e[:,0]]-f[e[:,1]]))[:,None];Q=P[e[:,0]]*(1-t)+P[e[:,1]]*t
# keep the armhole's own points, not the collar's
sg=np.where(f>0,1,-1)
from scipy.sparse.csgraph import dijkstra
# distance along the surface: the two sides of the fold touch
e_=E[zn[E].all(1)];L=np.linalg.norm(P[e_[:,0]]-P[e_[:,1]],axis=1)+1e-7;G=coo_matrix((np.r_[L,L],(np.r_[e_[:,0],e_[:,1]],np.r_[e_[:,1],e_[:,0]])),shape=(n,n)).tocsr()
near=np.unique(e);d0=cKDTree(Q).query(P[near])[0]
M=coo_matrix((d0+1e-7,(np.zeros(len(near),int),near)),shape=(n,n)).tocsr();import scipy.sparse as sp
G2=sp.bmat([[G,coo_matrix((n,1))],[coo_matrix((d0+1e-7,(np.zeros(len(near),int),near)),shape=(1,n)),None]]).tocsr();D=dijkstra(G2,directed=True,indices=n)[:n]
s0=np.where(np.isfinite(D),D,9)*sg;s=np.where(np.isfinite(D),np.minimum(D,.04),.04)*sg
ds=s.copy();m=abs(s)<.03
for _ in range(2):ds=np.where(m,.5*ds+.5*(W@ds),ds)
s=ds;s[~zn]=.04;print('seam pts',len(Q),'near',(abs(s)<.012).sum())
np.save('seam.npy',np.where(np.isfinite(D)&(D<.04),s,9).astype('f4'))
bc=np.asarray(Image.open('c_basecolor.png').convert('RGB')).copy();nm=np.asarray(Image.open('c_normal.png').convert('RGB')).copy()
# a colour for every vertex, read off the finished picture
sm=np.zeros((n,3));cn=np.zeros(n);from scipy import ndimage as nd
sf=np.stack([nd.uniform_filter(bc[...,k].astype('f4'),9) for k in range(3)],-1);fc=np.nonzero(m[I].any(1)|zn[I].any(1))[0]
for k in range(3):
    p=(uv[fc,k]*.8+uv[fc].mean(1)*.2)*[4096,-4096]+[0,4096];q=sf[p[:,1].astype(int).clip(0,4095),p[:,0].astype(int).clip(0,4095)];np.add.at(sm,I[fc,k],q);np.add.at(cn,I[fc,k],1)
V=sm/np.maximum(cn,1)[:,None]
RS,RV=.015,.013;hole=zn&(D<.04)&(((s<0)&(s>-RS))|((s>=0)&(s<RV))|((kd==5)&(s<0)&(s>-.035)))
r,g,bl=V.T;hole|=zn&(s0>0)&(D<.075)&(r>1.35*g)&(r-bl>8) # flannel red that ran onto the leather
C=V.copy()
for side in(1,-1):
    a=hole&(np.sign(s)==side);src=zn&(np.sign(s)==side)&~hole;As=A.multiply((np.sign(s)==side).astype(float)[None,:]).tocsr();ds_=np.maximum(np.asarray(As.sum(1)).ravel(),1e-9)
    # fill in from the rim, then even out
    done=src.copy();C[a]=0
    for _ in range(80):
        w=np.asarray(As@done.astype(float)).ravel();new=a&~done&(w>0)
        if not new.any():break
        C[new]=((As@(C*done[:,None]))[new])/w[new,None];done|=new
    for _ in range(25):C[a]=.35*C[a]+.65*((As@C)/ds_[:,None])[a]
sh=np.where(s<0,.42+.58*st(-s/.016),.50+.50*st(s/.012));shade=np.where(hole|(abs(s)<.02),sh,1);C*=shade[:,None]
wt=np.clip(np.where(hole,1.,0)+0,0,1);wt=np.maximum(wt,.55*(W@wt))
fc=np.nonzero(wt[I].max(1)>.01)[0];print('faces painted',len(fc),'verts',hole.sum());rg=np.random.default_rng(1);gr=nd.gaussian_filter(rg.standard_normal((512,512)),.8,mode='wrap');gr/=gr.std();b0=bc.astype('f4').copy();nf=nm.astype('f4')
# split along the seam: each texel takes the colour of its own side
for z_ in fc:
    p=uv[z_]*[4096,-4096]+[0,4096];vi=I[z_];lo=np.floor(p.min(0)-3).astype(int).clip(0);hi=np.ceil(p.max(0)+3).astype(int).clip(0,4095);XX,YY=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5);d=(p[1,0]-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(p[1,1]-p[0,1])
    if abs(d)<1e-6:continue
    q=((XX-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(YY-p[0,1]))/d;c_=((p[1,0]-p[0,0])*(YY-p[0,1])-(XX-p[0,0])*(p[1,1]-p[0,1]))/d;a=1-q-c_;T=(a>-.04)&(q>-.04)&(c_>-.04);w=np.stack([a,q,c_],-1).clip(0,1);w/=w.sum(-1,keepdims=True);sl=np.s_[lo[1]:hi[1]+1,lo[0]:hi[0]+1]
    ss_=w@s[vi];pos=s[vi]>=0;cw=w@C[vi]
    if pos.any() and not pos.all():
        cp=(w*pos)@C[vi]/np.maximum((w*pos).sum(-1),1e-3)[...,None];cm=(w*~pos)@C[vi]/np.maximum((w*~pos).sum(-1),1e-3)[...,None];k=np.clip(ss_/.0012+.5,0,1)[...,None];cw=cp*k+cm*(1-k)
    g_=st(w@wt[vi])[...,None];n_=1+.05*gr[lo[1]%512:lo[1]%512+1,:][0,(XX.astype(int)+7*YY.astype(int))%512][...,None]
    bc[sl][T]=(b0[sl]*(1-g_)+cw*n_*g_)[T].clip(0,255).astype('u1');nm[sl][T]=(nf[sl]*(1-.75*g_)+np.array([128,128,255.])*.75*g_)[T].astype('u1')
Image.fromarray(bc).save('f_basecolor.png',compress_level=1);Image.fromarray(nm).save('f_normal.png',compress_level=1)
np.savez('dbg.npz',P=P,I=I,C=np.where((abs(s)<.03)[:,None]&(D<.04)[:,None],np.where(s[:,None]>=0,[80,120,230],[220,40,40])*(1-abs(s)[:,None]/.04),C))
