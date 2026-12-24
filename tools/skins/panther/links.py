# the sculpt left both hip chains hanging in mid-air behind the thigh: carry them on, link by link, up to the jacket's hem.  body.npz -> body.npz, links.npz (also added to the bake source)
import numpy as np,os,shutil
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
if not os.path.exists('body1.npz') or os.path.getmtime('body1.npz')<os.path.getmtime('ppit.py'):shutil.copy('body.npz','body1.npz')
b=dict(np.load('body1.npz'));P,I=b['P'].astype(float),b['I'];n0=len(P);f=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);N=np.zeros_like(P)
for i in range(3):np.add.at(N,I[:,i],f)
N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
PATH=[np.array([(.211,.105,.728),(.202,.114,.755),(.192,.122,.80),(.186,.126,.85),(.182,.124,.90),(.178,.119,.95),(.176,.112,.99)]),np.array([(-.230,-.001,.762),(-.232,.004,.79),(-.229,.007,.825),(-.222,.008,.858)])]
legs=(P[:,2]>.6)&(P[:,2]<.97)&(np.abs(P[:,0])<.23)&(np.abs(P[:,0])>.03);tl=cKDTree(P[legs]);NL=N[legs];PL=P[legs]
LV=[];LF=[];lid=[];PIT=.0245
def link(o,t,out,q,nu,nv,LV,LF):
    t=t/np.linalg.norm(t);y=out-t*(out@t);y/=np.linalg.norm(y);x=np.cross(y,t);a=np.radians(45+90*(q%2));x,y=x*np.cos(a)+y*np.sin(a),-x*np.sin(a)+y*np.cos(a)
    A=np.arange(nu)/nu*2*np.pi;cx,cy=np.cos(A),np.sin(A);mid=o+t*(.0138*np.sign(cx)*np.abs(cx)**.8)[:,None]+x*(.0092*np.sign(cy)*np.abs(cy)**.8)[:,None]
    tn=np.roll(mid,-1,0)-np.roll(mid,1,0);tn/=np.linalg.norm(tn,axis=1,keepdims=True);n1=np.cross(tn,y);B=np.arange(nv)/nv*2*np.pi;v=mid[:,None]+(n1[:,None]*np.cos(B)[None,:,None]+y[None,None]*np.sin(B)[None,:,None])*.0045
    a_,b_=np.meshgrid(np.arange(nu),np.arange(nv),indexing='ij');ix=lambda a,b:(a%nu)*nv+(b%nv);f1=np.concatenate([np.c_[ix(a_,b_).ravel(),ix(a_+1,b_).ravel(),ix(a_,b_+1).ravel()],np.c_[ix(a_+1,b_).ravel(),ix(a_+1,b_+1).ravel(),ix(a_,b_+1).ravel()]])
    v=v.reshape(-1,3);ce=np.repeat(mid,nv,0);nn=np.cross(v[f1[:,1]]-v[f1[:,0]],v[f1[:,2]]-v[f1[:,0]]);f1=f1 if (nn*(v[f1].mean(1)-ce[f1].mean(1))).sum()>0 else f1[:,::-1];LF.append(f1+sum(map(len,LV)));LV.append(v)
HV=[];HF=[];k=0
for CP in PATH:
    # lie on the cloth: 9 mm off the surface
    CP=CP.copy()
    for i in range(1,len(CP)):
        d,j=tl.query(CP[i],12);o=PL[j].mean(0);m=NL[j].mean(0);m/=np.linalg.norm(m);h=(CP[i]-o)@m;print(CP[i].round(3),'off cloth',h.round(4));CP[i]+=m*(.0105-h)
    kn=np.r_[0,np.cumsum(np.linalg.norm(np.diff(CP,axis=0),axis=1))];cs=CubicSpline(kn,CP)
    for q in range(int(kn[-1]/PIT)+1):
        o=cs(q*PIT);j=tl.query(o,12)[1];out=NL[j].mean(0);link(o,cs(q*PIT,1),out,q,28,10,LV,LF);link(o,cs(q*PIT,1),out,q,28,10,HV,HF);lid+=[k]*280;k+=1
LV=np.concatenate(LV);LF=np.concatenate(LF);m=len(LV);b['P']=np.r_[P,LV].astype('f4');b['I']=np.r_[I,LF+n0].astype(I.dtype);b['C']=np.r_[b['C'],np.tile([128,127,124],(m,1))].astype(b['C'].dtype);b['rim']=np.r_[b['rim'],np.zeros(m)];b['side']=np.r_[b['side'],np.zeros(m,b['side'].dtype)]
np.savez('body.npz',**b);np.savez('links.npz',V=LV,F=LF,lid=np.array(lid),n0=n0);print('links',k,'verts',m)
