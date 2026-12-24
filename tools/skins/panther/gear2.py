# the sculpt melted the small metal parts of the jacket front: model the buttons, the necklace and the fang afresh and press the lumps they replace flat.  heat2.npz, kind.npz, hip.npz -> gear2.npz (pexport.py adds it, pfin.py paints over the lumps)
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from PIL import Image
from scipy import ndimage as nd
P=np.load('heat2.npz')['P'].astype(float);k=np.load('kind.npz');h=np.load('hip.npz');n0=int(np.load('links.npz')['n0']);HV=h['V'].astype(float);HC=h['C']/255.;idx=np.arange(len(P));body=idx<n0
vel=(k['vel']>.5)&body;shirt=(k['shirt']>.5)&body;nk=np.load('gm.npz')['nk']&body;nrm=lambda v:v/np.linalg.norm(v)
V=[];F=[];U=[];S=[];nv=0;P1=P.copy();old=np.zeros(len(P),'u1')  # old: 1 lump that becomes velvet, 2 lump that becomes shirt
rs=np.random.default_rng(3)
def add(v,f,src):
    global nv
    c=v-v.mean(0);u,_,t=np.linalg.svd(c[::max(1,len(c)//400)],full_matrices=False);q=c@t[:2].T;q=(q-q.min(0))/max(np.ptp(q,axis=0).max(),1e-9)
    n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);
    V.append(v);F.append(f+nv);U.append(q);S.append((nv,nv+len(v),src));nv+=len(v)
def revolve(pr,o,X,Y,Z,ns=36,relief=None):
    """turn a profile [(radius, height)...] about Z through o"""
    a=np.arange(ns)/ns*2*np.pi;v=[]
    for r,z in pr:v.append(o+np.outer(np.cos(a)*r,X)+np.outer(np.sin(a)*r,Y)+z*Z)
    m=len(pr);v=np.concatenate(v);i,j=np.meshgrid(np.arange(m-1),np.arange(ns),indexing='ij');i=i.ravel();j=j.ravel();q=lambda a,b:a*ns+b%ns
    return v,np.r_[np.c_[q(i,j),q(i,j+1),q(i+1,j)],np.c_[q(i,j+1),q(i+1,j+1),q(i+1,j)]]
BT=[(-.133,None,1.583),(-.138,None,1.527),(-.094,None,1.276),(-.108,None,1.187),(-.120,None,1.105),(.124,None,1.588),(.133,None,1.530),(.165,None,1.468),(.093,None,1.277),(.116,None,1.065),(.125,None,1.040),(.170,None,1.103),(-.157,.008,1.617),(.150,.018,1.617),(-.300,-.008,1.403)]
g=HC.max(1);sat=(g-HC.min(1))/np.maximum(g,.02);br=(g>.34)&(sat<.35)
for x,y,z in BT:
    c=np.array([x,0 if y is None else y,z])
    w=np.hypot(HV[:,0]-x,HV[:,2]-z)<.016 if y is None else np.linalg.norm(HV-c,axis=1)<.020
    if y is None:w&=HV[:,1]<.05
    if y is None:
        yy=np.median(HV[w&br][:,1]);w&=np.abs(HV[:,1]-yy)<.02
    b=HV[w&br]
    if len(b)<40:print('no button at',x,z,len(b));continue
    # outline of the lump, and the plane of the cloth round it
    o=(b.min(0)+b.max(0))/2;o=np.median(b,axis=0)*.5+o*.5
    d=np.linalg.norm(P-o,axis=1);ring=vel&(d>.014)&(d<.026);R=P[ring];q=R.mean(0);nn=np.linalg.svd(R-q)[2][2];out=o-np.array([0,.0,z]);out[2]=0;nn=nn if nn@out>0 else -nn
    if abs(c[1])>0 and z>1.6:nn=nn if nn[2]>0 else -nn
    nb=np.linalg.svd(b-b.mean(0),full_matrices=False);nb,fl=nb[2][2],nb[1][2]/nb[1][1];nb=nb if nb@nn>0 else -nb;nc=nn;res=np.abs((R-q)@nn);R=R[res<np.quantile(res,.7)];q=R.mean(0);n2=np.linalg.svd(R-q)[2][2];nn=n2 if n2@nn>0 else -n2;nc=nn;nn=nrm(nb+.25*nn);q=R[np.argsort(np.linalg.norm(R-o,axis=1))[:len(R)//2]].mean(0);q=o-nn*np.median((o-R)@nn)
    o=o-nn*((o-q)@nn);lat=b-o;lat=lat-np.outer(lat@nn,nn);rad=np.quantile(np.linalg.norm(lat,axis=1),.93)
    r=.0122 if z<1.62 and abs(x)<.2 else .0105;X=nrm(np.cross(nn,[0,0,1.]) if abs(nn[2])<.9 else np.cross(nn,[0,1.,0]));Y=np.cross(nn,X)
    dl=P-o;hh=dl@nn;lt=np.linalg.norm(dl-np.outer(hh,nn),axis=1);m=vel&(lt<.0155)&(hh>-.004)&(hh<.016)&(d<.03);f=np.clip((.0165-lt)/.004,0,1)[m];P1[m]-=np.outer((hh[m]+.0012)*f*(hh[m]>-.0012),nn);old[m]=1
    s=r/.0122;pr=[(r*1.0,-.003),(r*1.0,.0016*s),(r*.985,.0024*s),(r*.94,.0029*s),(r*.88,.0029*s),(r*.83,.0025*s),(r*.80,.0021*s),(r*.76,.0022*s),(r*.66,.0032*s),(r*.52,.0041*s),(r*.36,.0048*s),(r*.18,.0052*s),(r*.02,.0053*s)]
    v,f=revolve(pr,o,X,Y,nn);j=np.nonzero(vel)[0][cKDTree(P[vel]).query(o,30)[1]];add(v,f,j);print('button',o.round(3),'cloth',nc.round(2),'flat',fl.round(2),'n',nn.round(2),'lump r',rad.round(4),'verts pressed',m.sum())
# necklace: middle line of the melted rope, read from the bright points on the shirt
w=(np.abs(HV[:,0])<.092)&(HV[:,2]>1.452)&(HV[:,2]<1.60)&(HV[:,1]<-.02)&(g>.45)&(sat<.25);near=cKDTree(P[nk]).query(HV[w])[0]<.006;R=HV[w][near];C0=np.array([-.004,1.60]);a=np.arctan2(R[:,0]-C0[0],C0[1]-R[:,2]);bins=np.linspace(np.quantile(a,.002),np.quantile(a,.998),34);L=[]
for i in range(len(bins)-1):
    m=(a>=bins[i])&(a<bins[i+1])
    if m.sum()>15:L.append(np.median(R[m],axis=0))
L=np.array(L);L=nd.gaussian_filter1d(L,1.3,axis=0,mode='nearest');print('necklace ends',L[0].round(3),L[-1].round(3),'pts',len(L))
sv=np.nonzero(shirt&~nk&(P[:,2]>1.3)&(cKDTree(P[nk]).query(P)[0]>.004))[0];ts=cKDTree(P[sv])
def cloth(p):
    d,j=ts.query(p,40);R=P[sv[j]];q=R.mean(0);n=np.linalg.svd(R-q)[2][2];n=n if n[1]<0 else -n;return q,n,sv[j]
for i in np.nonzero(nk|(shirt&(cKDTree(P[nk]).query(P)[0]<.004)&(P[:,2]>1.38)))[0]:
    q,n,_=cloth(P[i]);t=(P[i]-q)@n;P1[i]=P[i]-n*max(0,t+.0010);old[i]=2
kn=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]
for i in range(len(L)):q,n,_=cloth(L[i]);L[i]-=n*((L[i]-q)@n-.0042)
L=nd.gaussian_filter1d(L,1.,axis=0,mode='nearest');kn=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))];cs=CubicSpline(kn,L);PIT=.0093;hl,hw,wr=.0062,.0044,.00165
def tube(mid,rad,out,nvv,closed):
    """round wire along mid; rad per point"""
    nu=len(mid);tn=(np.roll(mid,-1,0)-np.roll(mid,1,0)) if closed else np.gradient(mid,axis=0);tn/=np.linalg.norm(tn,axis=1,keepdims=True);y=out-tn*(tn@out)[:,None] if out.ndim==1 else out;y/=np.linalg.norm(y,axis=1,keepdims=True);n1=np.cross(tn,y);B=np.arange(nvv)/nvv*2*np.pi
    v=(mid[:,None]+(n1[:,None]*np.cos(B)[None,:,None]+y[:,None]*np.sin(B)[None,:,None])*np.broadcast_to(rad,nu)[:,None,None]).reshape(-1,3);a_,b_=np.meshgrid(np.arange(nu if closed else nu-1),np.arange(nvv),indexing='ij');ix=lambda a,b:(a%nu)*nvv+(b%nvv);f=np.r_[np.c_[ix(a_,b_).ravel(),ix(a_+1,b_).ravel(),ix(a_,b_+1).ravel()],np.c_[ix(a_+1,b_).ravel(),ix(a_+1,b_+1).ravel(),ix(a_,b_+1).ravel()]]
    ce=np.repeat(mid,nvv,0);nn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);return v,f if (nn*(v[f].mean(1)-ce[f].mean(1))).sum()>0 else f[:,::-1]
n_l=int(kn[-1]/PIT)
for i in range(n_l+1):
    o=cs(i*kn[-1]/n_l);t=nrm(cs(i*kn[-1]/n_l,1));q,n,j=cloth(o);y=nrm(n-t*(n@t));x=np.cross(y,t);an=np.radians(38 if i%2 else -38);x,y=x*np.cos(an)+y*np.sin(an),-x*np.sin(an)+y*np.cos(an);A=np.arange(20)/20*2*np.pi;p=lambda v:np.sign(v)*np.abs(v)**.8
    add(*tube(o+np.outer(p(np.cos(A))*hl,t)+np.outer(p(np.sin(A))*hw,x),wr,y,8,True),j)
# the fang: a silver cap on a small ring, hanging from the lowest link
bot=L[np.argmin(L[:,2])];q,n,_=cloth(np.array([0,bot[1],1.42]));ex=nrm(np.array([1.,0,0])-n*n[0]);ez=np.cross(ex,n);ez=ez if ez[2]>0 else -ez
at=lambda x,z,h:(lambda p:p-n*((p-q)@n-h))(q+ex*(x-q[0])+ez*((z-q[2])/ez[2]))
xb=bot[0];src=cloth(at(-.005,1.42,0))[2]
A=np.arange(20)/20*2*np.pi;o=at(xb,bot[2]-.0065,.0062);add(*tube(o+np.outer(np.cos(A)*.0052,ez)+np.outer(np.sin(A)*.0046,n*.9+ex*.35),.0013,nrm(np.cross(ez,n*.9+ex*.35)),8,True),src)
K=np.array([(xb,-.0100),(xb-.0052,-.0200),(xb-.0066,-.0310),(xb-.0015,-.0420),(xb+.0085,-.0515),(xb+.0190,-.0580)]);cz=CubicSpline(np.arange(6),K);tt=np.linspace(0,5,40);M=np.array([at(a,bot[2]+b,.0068-.0022*(s/5)) for s,(a,b) in zip(tt,cz(tt))])
rr=np.interp(tt,[0,.05,.7,1.6,3,4.3,4.85,5],[.0005,.0050,.0062,.0066,.0053,.0028,.0010,.0002]);add(*tube(M,rr,n,16,False),src)
cc=M[:9];add(*tube(np.r_[cc[:1]-(cc[1]-cc[0])*.05,cc,cc[-1:]+(cc[-1]-cc[-2])*.05],np.r_[.0004,rr[:9]*1.0+.0011,rr[8]*.9],n,16,False),src)
V=np.concatenate(V);F=np.concatenate(F);U=np.concatenate(U)
# ease the pressed cloth and a little of what lies round it, so no crumpled facet is left to catch the light
I=np.load('body.npz')['I'];E=np.r_[I[:,:2],I[:,1:],I[:,[2,0]]];E=np.unique(np.sort(E,1),axis=0);E=np.r_[E,E[:,::-1]];dg=np.maximum(np.bincount(E[:,0],minlength=len(P)),1);av=lambda q:np.stack([np.bincount(E[:,0],q[E[:,1],i],len(P)) for i in range(q.shape[1])],1)/dg[:,None]
wt=(old>0).astype(float)[:,None];o0=old.copy()
for i in range(3):
    m=av(wt)[:,0]>0;m&=(vel|shirt);wt=np.maximum(wt,m[:,None]*(1-.25*(i+1)))
    for c,g_ in((1,vel),(2,shirt)):old[(old==0)&g_&m&(i<2)]=c
PB=P1.copy()
for _ in range(40):P1+=(av(P1)-P1)*.6*wt
m=P1-PB;l=np.linalg.norm(m,axis=1);fr=l>.0025;P1[fr]=PB[fr]+m[fr]/l[fr,None]*.0025
# a free square of the picture for their plain metal
raw=np.asarray(Image.open('b_basecolor.png').convert('RGB')).max(2)>=4;D=nd.distance_transform_cdt(np.pad(~raw[::4,::4],1),'chessboard')[1:-1,1:-1];i=np.unravel_index(np.argmax(D),D.shape);print('free square',np.array(i)*4,'half',D.max()*4)
off=np.concatenate([np.repeat(np.array(s[2][:1]),1) for s in S])
np.savez('gear2.npz',V=V,F=F,U=U,part=np.array([(a,b) for a,b,_ in S]),src=np.array([s[:30] for *_,s in S]),P=P1,old=old,sq=np.array([i[0]*4,i[1]*4,D.max()*4]));print('verts',len(V),'faces',len(F),'moved max mm',np.abs(P1-P).max()*1e3)
