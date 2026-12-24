# small parts the sculpt got soft: clean metal buttons are modelled, the lumps they replace pressed flat, and the shirt's embossed print ironed out.  -> gear.npz
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
P=np.load('heat2.npz')['P'].astype(float);k=np.load('kind.npz');I=np.load('body.npz')['I'];jack=k['jack'];front=k['front']&~k['belt'];n=len(P);nrm=lambda v:v/np.linalg.norm(v)
E=np.r_[I[:,:2],I[:,1:],I[:,[2,0]]];E=np.unique(np.sort(E,1),axis=0);E=np.r_[E,E[:,::-1]];dg=np.maximum(np.bincount(E[:,0],minlength=n),1);av=lambda q:np.stack([np.bincount(E[:,0],q[E[:,1],i],n) for i in range(q.shape[1])],1)/dg[:,None]
V=[];F=[];U=[];S=[];nv=0;P1=P.copy();old=np.zeros(n,'u1');st=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def add(v,f,src):
    global nv
    c=v-v.mean(0);t=np.linalg.svd(c,full_matrices=False)[2];q=c@t[:2].T;q=(q-q.min(0))/max(np.ptp(q,axis=0).max(),1e-9);V.append(v);F.append(f+nv);U.append(q);S.append((nv,nv+len(v),src));nv+=len(v)
def revolve(pr,o,X,Y,Z,ns=32):
    a=np.arange(ns)/ns*2*np.pi;v=np.concatenate([o+np.outer(np.cos(a)*r,X)+np.outer(np.sin(a)*r,Y)+z*Z for r,z in pr]);m=len(pr);i,j=np.meshgrid(np.arange(m-1),np.arange(ns),indexing='ij');i=i.ravel();j=j.ravel();q=lambda a,b:a*ns+b%ns
    return v,np.r_[np.c_[q(i,j),q(i,j+1),q(i+1,j)],np.c_[q(i,j+1),q(i+1,j+1),q(i+1,j)]]
N=np.zeros_like(P);fn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]])
for q in range(3):np.add.at(N,I[:,q],fn)
for _ in range(14):N=N*.4+av(N)*.6
N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
BT=[(-.090,1.3445,.0098),(-.110,1.1865,.0098),(-.1245,1.082,.0098),(-.1245,1.0015,.0098),(-.197,1.350,.0086),(.189,1.350,.0086)]
CC=[]
for x,z,r in BT:
    m=jack&(P[:,1]<-.03);d2=np.hypot(P[:,0]-x,P[:,2]-z);g=m&(d2>.0125)&(d2<.027)&(N[:,1]<-.55);R=P[g];R=R[R[:,1]<np.quantile(R[:,1],.1)+.022];q=R.mean(0)
    for _ in range(4):
        nn=np.linalg.svd(R-q)[2][2];nn=nn if nn[1]<0 else -nn;e=np.abs((R-q)@nn);R=R[e<=np.quantile(e,.85)];q=R.mean(0)
    o=np.array([x,q[1]-((x-q[0])*nn[0]+(z-q[2])*nn[2])/nn[1],z]);dl=P-o;h=dl@nn;lt=np.linalg.norm(dl-np.outer(h,nn),axis=1);w=st((r+.0065-lt)/.004)*m*(np.abs(h)<.016)
    P1-=np.outer((h+.0008)*w,nn);old[w>.35]=1;X=nrm(np.cross(nn,[0,0,1.]));Y=np.cross(nn,X);CC.append(o)
    pr=[(r,-.003),(r,.0014),(r*.985,.0021),(r*.94,.0026),(r*.87,.0026),(r*.80,.0021),(r*.74,.0017),(r*.68,.0018),(r*.55,.0026),(r*.38,.0032),(r*.18,.0035),(r*.02,.0036)]
    v,f=revolve(pr,o,X,Y,nn);add(v,f,np.nonzero(jack)[0][cKDTree(P[jack]).query(o,30)[1]]);print('button',o.round(3),'n',nn.round(2),'pressed',(w>.35).sum(),'lump mm',(h[w>.9].max()*1e3).round(1))
# the print stood out of the shirt like rope: every point above a smooth sheet through the shirt round it goes back down on it
fi=np.nonzero(front&(P[:,2]>1.06)&(P[:,2]<1.45)&(P[:,1]<-.02))[0];T=cKDTree(P[fi]);tri=np.linalg.norm(np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]),axis=1);ar=np.bincount(I.ravel(),np.repeat(tri,3),n)+1e-12
mv=[]
for it in range(3):
    Pw=P1.copy();T=cKDTree(Pw[fi])
    for v in fi:
        j=fi[T.query_ball_point(Pw[v],.026)];j=j[N[j]@N[v]>.2];D=Pw[j]-Pw[v];nn=N[v];a=nrm(np.cross(nn,[0,0,1.]));c=np.cross(nn,a);u,t,h=D@a/.026,D@c/.026,D@nn;B=np.stack([np.ones_like(u),u,t,u*u,u*t,t*t],1);g=ar[j]*np.exp(-(u*u+t*t)*2);m=g.copy()
        if len(j)<12:continue
        for _ in range(7):
            kk=np.linalg.lstsq(B*np.sqrt(m)[:,None],h*np.sqrt(m),rcond=None)[0];e=h-B@kk;m=g/(1+(np.maximum(e,0)/.0004)**2+(np.minimum(e,0)/.0015)**2)
        P1[v]=Pw[v]+nn*np.clip(kk[0],-.006,.0015);mv.append(kk[0])
sh=np.zeros(n);sh[fi]=1
for _ in range(10):P1+=(av(P1)-P1)*(.5*sh)[:,None]
print('print ironed mm',np.percentile(np.abs(mv),[50,90,99,100]).round(4)*1e3)
wt=(old>0).astype(float)
for i in range(3):wt=np.maximum(wt,(av(wt[:,None])[:,0]>0)*jack*(1-.25*(i+1)))
PB=P1.copy()
for _ in range(30):P1+=(av(P1)-P1)*(.6*wt)[:,None]
m=P1-PB;l=np.linalg.norm(m,axis=1);fr=l>.002;P1[fr]=PB[fr]+m[fr]/l[fr,None]*.002
raw=np.asarray(Image.open('b_basecolor.png').convert('RGB')).max(2)>=4;D=nd.distance_transform_cdt(np.pad(~raw[::4,::4],1),'chessboard')[1:-1,1:-1];i=np.unravel_index(np.argmax(D),D.shape);print('free square',np.array(i)*4,'half',D.max()*4)
np.savez('gear.npz',V=np.concatenate(V),F=np.concatenate(F),U=np.concatenate(U),part=np.array([(a,b) for a,b,_ in S]),src=np.array([s for *_,s in S]),P=P1,old=old,sq=np.array([i[0]*4,i[1]*4,D.max()*4]),bt=np.array(CC))
