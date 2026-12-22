import bpy,numpy as np
z=dict(np.load('heat.npz'));P=z['P'].astype(float);w=dict(np.load('wts.npz'));F=w['F'];tl=w['tl'];C=np.load('lo_c.npy')/255.
bpy.ops.wm.open_mainfile(filepath='low.blend');me=bpy.data.meshes['low'];I=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',I);I=I.reshape(-1,3)
T=np.array([(0,-.05,.90),(0,-.02,.86),(-.06,.10,.75),(-.15,.18,.61),(-.215,.215,.49),(-.325,.228,.285)])
# smooth spine through the joints
NR=145;s=np.linspace(0,1,NR);kn=np.r_[0,np.cumsum(np.linalg.norm(np.diff(T,axis=0),axis=1))];kn/=kn[-1]
from scipy.interpolate import PchipInterpolator
sp=PchipInterpolator(kn,T);X=sp(s);d=np.gradient(X,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True)
a=np.cross(d,[1.,0,0]);a/=np.linalg.norm(a,axis=1,keepdims=True);b=np.cross(d,a);NA=44
v=np.nonzero(tl>.6)[0];Q=P[v];D=np.linalg.norm(Q[:,None]-X[None],axis=2);r=D.argmin(1);e=Q-X[r];x=(e*a[r]).sum(1);y=(e*b[r]).sum(1);th=np.floor((np.arctan2(y,x)/(2*np.pi)%1)*NA).astype(int)%NA;rad=np.hypot(x,y)
R=np.full((NR,NA),np.nan);K=np.full((NR,NA,3),np.nan)
for i in range(NR):
    for j in range(NA):
        m=(np.abs(r-i)<=3)&(np.minimum((th-j)%NA,(j-th)%NA)<=1)
        if m.sum()>8:
            q=np.percentile(rad[m],62);R[i,j]=q;o=m&(rad>q*.8);K[i,j]=(C[v][o]**2.2).mean(0)
from scipy import ndimage as nd
bad=np.isnan(R);ix=nd.distance_transform_edt(np.c_[bad,bad,bad],return_distances=False,return_indices=True)[:,:,NA:2*NA];R=np.c_[R,R,R][ix[0],ix[1]];K=np.concatenate([K,K,K],1)[ix[0],ix[1]]
R=nd.gaussian_filter(R,(6.6,2.2),mode=('nearest','wrap'));K=nd.gaussian_filter(K,(3,1.1,0),mode=('nearest','wrap','nearest'))
cap=np.clip(1-((s-.46)/.54).clip(0,1)**1.7,0,1)**.95;R*=(.04+.96*cap)[:,None];R*=np.minimum(1,.82+s*3)[:,None]
print('radius',R.mean(1)[::6].round(3))
g=np.arange(NA)+.5;ang=g/NA*2*np.pi;V=X[:,None]+(a[:,None]*np.cos(ang)[None,:,None]+b[:,None]*np.sin(ang)[None,:,None])*R[...,None]
k_=.02;ym=-.052;V[...,1]=ym+k_*np.logaddexp(0,(V[...,1]-ym)/k_)-.0*k_
V=np.concatenate([V.reshape(-1,3),X[[-1]]+d[-1]*.01,X[[0]]]);KC=np.concatenate([K.reshape(-1,3),K[-1].mean(0)[None],K[0].mean(0)[None]])
f=[]
for i in range(NR-1):
    for j in range(NA):p=i*NA+j;q=i*NA+(j+1)%NA;f+=[(p,q,p+NA),(q,q+NA,p+NA)]
for j in range(NA):f+=[((NR-1)*NA+j,(NR-1)*NA+(j+1)%NA,NR*NA),((j+1)%NA,j,NR*NA+1)]
f=np.array(f);c=V[f].mean(1);n=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]);
if (n[:3000]*(c[:3000]-X[(np.arange(3000)//(2*NA))])).sum()<0:f=f[:,::-1]
# drop the sculpted tail, and the thread the generator left hanging in front of the scarf
drop=tl>.45
bx=(P[:,0]>-.064)&(P[:,0]<-.028)&(P[:,2]>1.335)&(P[:,2]<1.42)&(P[:,1]<-.12)&(P[:,1]>-.265)
if bx.any():
    from scipy.spatial import cKDTree
    q=np.nonzero(bx)[0];t=cKDTree(P[q][:,[0,2]]);
    fr=np.array([np.percentile(P[q][k,1],35) for k in t.query_ball_point(P[q][:,[0,2]],.012)]);thr=q[P[q,1]<fr-.0065];print('thread verts',len(thr));P[thr,1]=fr[np.isin(q,thr)]+.003
# the belt and seat behind the tail came out torn: cut the shreds away, a clean panel takes their place below
cl=C[:,0]*0+C.max(1)-C.min(1);cx=np.abs(P[:,0]-.003);cx=np.where(P[:,0]>.003,cx/1.20,cx/1.30);orange=(C[:,0]-C[:,1]>.2)&(C[:,1]-C[:,2]>.09)&(C[:,0]>.35)&(C[:,0]-C[:,2]>.22)
drop|=(cx<.103)&(P[:,1]>-.066-22*np.clip(np.abs(P[:,0])-.1,0,1)**2-.01*(np.abs(P[:,0])>.1))&(P[:,2]>np.where(np.abs(P[:,0])>.105,.874,.80))&(P[:,2]<.974)
drop|=(P[:,0]>-.235)&(P[:,0]<.15)&(P[:,1]>-.115)&(P[:,2]>.56)&(P[:,2]<.94)&orange
# the hip chains stay whole up to the belt
gold=(C.max(1)>.36)&(C[:,0]-C[:,1]<.2)&(C[:,0]-C[:,2]<.4)&(np.abs(P[:,0])>.07)&(P[:,2]<.90)&(P[:,2]>.70)&(tl<.45);cht=gold.copy()
for _ in range(2):
    k_=cht[I].any(1);cht[I[k_].ravel()]=True
red=(C[:,0]-C[:,1]>.10)&(C[:,1]-C[:,2]<.07)&(C[:,0]>1.7*C[:,1]);cht&=(tl<.45)&~orange&~red;drop|=red&(P[:,1]>-.105)&(P[:,2]>.83)&(P[:,2]<.974)&(P[:,0]>-.136)&(P[:,0]<.124);drop&=~cht
# belt and what hangs on it at the back ride on the hips, not the thighs
hb=(np.clip((P[:,2]-.855-.03*np.clip((-.08-P[:,1])/.06,0,1))/.035,0,1)*(np.abs(P[:,0])<.22)*np.clip((.995-P[:,2])/.03,0,1))[:,None]*(1-np.clip(tl*3,0,1))[:,None];hv=np.zeros(F.shape[1]);hv[list(w['names']).index('hips')]=1;F=F*(1-hb)+hv*hb
keep=~drop[I].any(1);I2=I[keep]
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
_,lb=connected_components(coo_matrix((np.ones(2*len(I2)),(np.r_[I2[:,0],I2[:,1]],np.r_[I2[:,1],I2[:,2]])),shape=(len(P),len(P))),directed=False);nf_=np.bincount(lb[I2[:,0]],minlength=lb.max()+1);c3=P[I2].mean(1);scr=(nf_[lb[I2[:,0]]]<260)&(np.abs(c3[:,0])<.2)&(c3[:,1]>-.15)&(c3[:,2]>.80)&(c3[:,2]<1.0);print('scraps line',scr.sum());I2=I2[~scr];used=np.unique(I2);mp=np.full(len(P),-1);mp[used]=np.arange(len(used));n0=len(used)
names=list(w['names']);ti=[names.index(f'tail.{i}') for i in range(4)];FT=np.zeros((len(V),F.shape[1]),'f4')
u=np.r_[np.repeat(np.interp(s,kn[1:],np.arange(5)),NA),4,0];i=np.floor((u-.5).clip(0)).astype(int).clip(0,3);fr=np.clip(u-.5-i,0,1);k=np.arange(len(V));FT[k,np.array(ti)[i]]+=1-fr;FT[k,np.array(ti)[np.minimum(3,i+1)]]+=fr
ro=np.clip(1-u/.45,0,1);ro=ro*ro*(3-2*ro)*.5;FT*=(1-ro)[:,None];FT[:,names.index('hips')]+=ro
# seat panel: trousers, a belt over them with a row of studs, and a loop each side to cover where it meets the real belt
import panel;VP,fp=panel.mesh();np_=len(VP);SV,SF=panel.studs();ci,_,ri=panel.paint();ci=nd.gaussian_filter(ci,(4,4,0));KP=np.concatenate([panel.at(ci,VP[:,0],VP[:,2]),np.tile([.17,.165,.16],(len(SV),1))]);RP=np.concatenate([np.tile([255,150,0],(np_,1)),np.tile([255,82,235],(len(SV),1))]);fp=np.concatenate([fp,SF+np_]);VP=np.concatenate([VP,SV])
from scipy.spatial import cKDTree as KD
bo=used[(P[used,1]>-.14)&(P[used,2]>.8)&(P[used,2]<1.0)];dd,jj=KD(P[bo]).query(VP,60);ww=1/(dd+.012)**2;FP=(F[bo][jj]*ww[...,None]).sum(1)
for q in ti:FP[:,q]=0
hb=np.clip((VP[:,2]-.845)/.035,0,1)[:,None];hv=np.zeros(FP.shape[1]);hv[names.index('hips')]=1;FP=FP/FP.sum(1,keepdims=True)*(1-hb)+hv*hb
m_=len(SV)//len(panel.ST)   # each stud moves as one piece
for k in range(len(panel.ST)):FP[np_+k*m_:np_+(k+1)*m_]=FP[np_+(k+1)*m_-1]
FP/=FP.sum(1,keepdims=True);nt=len(V);V=np.concatenate([V,VP]);f=np.concatenate([f,fp+nt]);KC=np.concatenate([KC,KP]);FT=np.concatenate([FT,FP]);RC=np.concatenate([np.tile([255,210,0],(nt,1)),RP])
P2=np.concatenate([P[used],V]);I3=np.concatenate([mp[I2],f+n0]);print('verts',len(P2),'faces',len(I3),'tail faces',len(f))
z['P']=P2.astype('f4');z.pop('P0',None);np.savez('heat2.npz',**z)
w['F']=np.concatenate([F[used],FT]);w['tl']=np.r_[tl[used],np.ones(nt),np.zeros(len(VP))];np.savez('wts2.npz',**w)
np.savez('tailc.npz',n0=n0,p0=n0+nt,p1=n0+nt+np_,col=KC,rm=RC,vc=np.concatenate([C[used],KC**(1/2.2)])*255)

import bmesh
me=bpy.data.meshes.new('low');me.from_pydata(P2.tolist(),[],I3.tolist())
bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();be=[e for e in bm.edges if e.is_boundary and all(v.index<n0 and v.co.y>-.13 and .3<v.co.z<.80 and abs(v.co.x)<.25 for v in e.verts)]
nf=len(bm.faces);res=bmesh.ops.holes_fill(bm,edges=be,sides=0);bmesh.ops.triangulate(bm,faces=res['faces']);print('verts patched faces',len(bm.faces)-nf,'edges',len(be));bm.to_mesh(me);bm.free();me.uv_layers.new(name='UVMap');me.shade_smooth();o=bpy.data.objects['low'];o.data=me
for m in list(bpy.data.meshes):
    if m.users==0:bpy.data.meshes.remove(m)
me.name='low';bpy.ops.wm.save_as_mainfile(filepath='low2.blend')
