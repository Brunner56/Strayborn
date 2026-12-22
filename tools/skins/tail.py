import bpy,numpy as np
z=dict(np.load('heat.npz'));P=z['P'].astype(float);w=dict(np.load('wts.npz'));F=w['F'];tl=w['tl'];C=np.load('lo_c.npy')/255.
bpy.ops.wm.open_mainfile(filepath='low.blend');me=bpy.data.meshes['low'];I=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',I);I=I.reshape(-1,3)
T=np.array([(0,-.05,.90),(0,-.02,.86),(-.06,.10,.75),(-.15,.18,.61),(-.215,.215,.49),(-.30,.225,.335)])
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
cap=np.sqrt(np.clip(1-((s-.80)/.2).clip(0,1)**2,0,1));R*=(.12+.88*cap)[:,None];R*=np.minimum(1,.82+s*3)[:,None]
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
cl=C[:,0]*0+C.max(1)-C.min(1);cx=np.abs(P[:,0]-.003);cx=np.where(P[:,0]>.003,cx/1.18,cx);orange=(C[:,1]-C[:,2]>.09)&(C[:,0]>.35)&(C[:,0]-C[:,2]>.22)
drop|=(cx<.088)&(P[:,1]>-.066)&(P[:,2]>.80)&(P[:,2]<.974)
drop|=(P[:,0]>-.235)&(P[:,0]<.15)&(P[:,1]>-.115)&(P[:,2]>.56)&(P[:,2]<.94)&orange
keep=~drop[I].any(1);I2=I[keep];used=np.unique(I2);mp=np.full(len(P),-1);mp[used]=np.arange(len(used));n0=len(used)
names=list(w['names']);ti=[names.index(f'tail.{i}') for i in range(4)];FT=np.zeros((len(V),F.shape[1]),'f4')
u=np.r_[np.repeat(np.interp(s,kn[1:],np.arange(5)),NA),4,0];i=np.floor((u-.5).clip(0)).astype(int).clip(0,3);fr=np.clip(u-.5-i,0,1);k=np.arange(len(V));FT[k,np.array(ti)[i]]+=1-fr;FT[k,np.array(ti)[np.minimum(3,i+1)]]+=fr
ro=np.clip(1-u/.45,0,1);ro=ro*ro*(3-2*ro)*.5;FT*=(1-ro)[:,None];FT[:,names.index('hips')]+=ro
# seat panel: trousers, a belt over them with a row of studs, and a loop each side to cover where it meets the real belt
gx=np.arange(-.113,.1341,.002);gz=np.arange(.990,.8339,-.002);X_,Z_=np.meshgrid(gx,gz);u_=np.where(X_>.003,(X_-.003)/1.18,.003-X_);S_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
box=lambda x,a,b,e:S_(a-e,a+e,x)*S_(b+e,b-e,x)
Y_=-.047-100*u_**4-.026*S_(.90,.834,Z_)+.008*S_(.06,.1,u_)*(X_>0)-.012*S_(.978,.99,Z_)-.06*S_(.1005,.109,u_)
zc=.918-.10*(X_-.003);be_=box(Z_-zc,-.0195,.0195,.0018)*S_(.108,.100,u_);lp=box(u_,.083,.101,.002)*box(Z_-zc,-.032,.045,.002)
Y_+=be_*(.0125-.0025*((Z_-zc)/.0195)**2)+lp*np.where(be_>.5,.005,.0165)
sx=((X_-.003)/.026+.5)%1-.5;sd=np.hypot(sx*.026,Z_-zc)/.0066;st_=np.sqrt(np.clip(1-sd**2,0,1))*(u_<.075);Y_+=st_*.004
no=nd.gaussian_filter(np.random.default_rng(3).normal(size=X_.shape),2.5);no/=no.std()
be2=np.maximum(be_,lp);edge=np.abs(nd.gaussian_filter(be2,1.2)-.5)<.33
KP=np.array([.024,.0165,.0145])*(1-be2[...,None])+np.array([.0125,.0108,.0105])*be2[...,None];KP=KP*(1+.10*no[...,None]);KP=np.where(edge[...,None],KP*2.4,KP);KP=np.where((sd<1)[...,None]&(u_<.075)[...,None],np.array([.23,.222,.215])*(.55+.45*st_[...,None]),KP);ring=(sd>=1)&(sd<1.4)&(u_<.075);KP=np.where(ring[...,None],KP*.45,KP)
RP=np.stack([0*X_+255,np.where(st_>0,95,np.where(be2>.5,118,190)),np.where(st_>0,225,0)],-1).reshape(-1,3)
VP=np.stack([X_,Y_,Z_],-1).reshape(-1,3);h_,w_=X_.shape;a_=(np.arange(h_-1)[:,None]*w_+np.arange(w_-1)).ravel();fp=np.concatenate([np.c_[a_,a_+1,a_+w_],np.c_[a_+1,a_+w_+1,a_+w_]]);
g_=np.cross(VP[fp[0,1]]-VP[fp[0,0]],VP[fp[0,2]]-VP[fp[0,0]]);fp=fp if g_[1]>0 else fp[:,::-1]
from scipy.spatial import cKDTree as KD
bo=used[(P[used,1]>-.14)&(P[used,2]>.8)&(P[used,2]<1.0)];dd,jj=KD(P[bo]).query(VP,60);ww=1/(dd+.012)**2;FP=(F[bo][jj]*ww[...,None]).sum(1)
for q in ti:FP[:,q]=0
FP/=FP.sum(1,keepdims=True);nt=len(V);V=np.concatenate([V,VP]);f=np.concatenate([f,fp+nt]);KC=np.concatenate([KC,KP.reshape(-1,3)]);FT=np.concatenate([FT,FP]);RC=np.concatenate([np.tile([255,210,0],(nt,1)),RP])
P2=np.concatenate([P[used],V]);I3=np.concatenate([mp[I2],f+n0]);print('verts',len(P2),'faces',len(I3),'tail faces',len(f))
z['P']=P2.astype('f4');z.pop('P0',None);np.savez('heat2.npz',**z)
w['F']=np.concatenate([F[used],FT]);w['tl']=np.r_[tl[used],np.ones(nt),np.zeros(len(VP))];np.savez('wts2.npz',**w)
np.savez('tailc.npz',n0=n0,col=KC,rm=RC,vc=np.concatenate([C[used],KC**(1/2.2)])*255)

import bmesh
me=bpy.data.meshes.new('low');me.from_pydata(P2.tolist(),[],I3.tolist())
bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();be=[e for e in bm.edges if e.is_boundary and all(v.index<n0 and v.co.y>-.13 and .3<v.co.z<.80 and abs(v.co.x)<.25 for v in e.verts)]
nf=len(bm.faces);res=bmesh.ops.holes_fill(bm,edges=be,sides=0);bmesh.ops.triangulate(bm,faces=res['faces']);print('verts patched faces',len(bm.faces)-nf,'edges',len(be));bm.to_mesh(me);bm.free();me.uv_layers.new(name='UVMap');me.shade_smooth();o=bpy.data.objects['low'];o.data=me
for m in list(bpy.data.meshes):
    if m.users==0:bpy.data.meshes.remove(m)
me.name='low';bpy.ops.wm.save_as_mainfile(filepath='low2.blend')
