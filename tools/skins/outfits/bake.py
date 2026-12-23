# bake.py dir : colour, roughness/metal and normals of the full sculpt onto the game mesh, texel by texel from the closest point; then the GLB
import sys;sys.path.insert(0,'/tmp/sk')
import numpy as np,json,struct,io,time,os
from numba import njit,prange
from scipy.spatial import cKDTree
from scipy import ndimage as nd
from PIL import Image
from cfg import CFG
Image.MAX_IMAGE_PIXELS=None
D=sys.argv[1];c=CFG[D];t0=time.time();S=4096;log=lambda *a:print(D,*a,round(time.time()-t0),flush=True)
b=np.load(D+'/bind.npz');P=b['P'].astype('f8');I=b['I'];K=b['K'];C=b['C'];nb=int(b['nb']);u=np.load(D+'/uvc.npz');UV=u['uv'].astype('f8');T=u['I'].astype('i8');_k=lambda a:np.sort(a,1)@np.array([1,1<<20,1<<40]);m_=~np.isin(_k(T),_k(b['cut'].astype('i8')));UV=UV[m_] if UV.ndim==3 else UV.reshape(-1,3,2)[m_];T=T[m_];cu=np.load(D+'/cut.npz');s=cu['s']
g=np.load(D+'/game.npz');HP=np.load(D+'/fit.npy').astype('f8');HN=g['N'].astype('f8');HU=g['U'].astype('f8');HI=g['I'].astype('i8')
near=cKDTree(P).query(HP,workers=-1,distance_upper_bound=.02)[0]<.02;kf=near[HI].all(1);HI=HI[kf];log('source faces',len(HI))
# smooth normals of the game mesh
fn=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);LN=np.zeros_like(P)
for i in range(3):np.add.at(LN,T[:,i],fn)
LN/=np.maximum(np.linalg.norm(LN,axis=1,keepdims=True),1e-15)
@njit(cache=True)
def raster(UV,S,tid,bar):
  for t in range(len(UV)):
    x0,y0=UV[t,0,0]*S,(1-UV[t,0,1])*S;x1,y1=UV[t,1,0]*S,(1-UV[t,1,1])*S;x2,y2=UV[t,2,0]*S,(1-UV[t,2,1])*S;d=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
    if abs(d)<1e-9:continue
    m=.75*max(abs(x1-x0)+abs(y1-y0),abs(x2-x0)+abs(y2-y0),abs(x2-x1)+abs(y2-y1))/abs(d)
    for Y in range(max(0,int(min(y0,y1,y2)-1.5)),min(S,int(max(y0,y1,y2)+2.5))):
      for X in range(max(0,int(min(x0,x1,x2)-1.5)),min(S,int(max(x0,x1,x2)+2.5))):
        px,py=X+.5,Y+.5;b1=((px-x0)*(y2-y0)-(x2-x0)*(py-y0))/d;b2=((x1-x0)*(py-y0)-(px-x0)*(y1-y0))/d;b0=1-b1-b2;mn=min(b0,b1,b2)
        if mn<-m:continue
        if tid[Y,X]>=0 and (mn<0 and bar[Y,X,3]>=mn or bar[Y,X,3]>=0 and mn<0):continue
        tid[Y,X]=t;bar[Y,X,0]=b0;bar[Y,X,1]=b1;bar[Y,X,2]=b2;bar[Y,X,3]=mn
tid=np.full((S,S),-1,'i4');bar=np.zeros((S,S,4),'f4');raster(UV,S,tid,bar);ys,xs=np.nonzero(tid>=0);t=tid[ys,xs];w=np.clip(bar[ys,xs,:3],0,1).astype('f8');w/=w.sum(1,keepdims=True);log('texels',len(t),'fill',round(len(t)/S/S,3))
p=np.einsum('ij,ijk->ik',w,P[T[t]]);n=np.einsum('ij,ijk->ik',w,LN[T[t]]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
used=np.unique(HI);tr=cKDTree(HP[used]);kn=tr.query(p,k=3,workers=-1)[1];kn=used[kn].astype('i8');log('nearest')
# faces round each source vertex, found through its position: the file splits vertices along its texture seams
q=np.round(HP*1e5).astype('i8')+(1<<20);key=(q[:,0]<<42)+(q[:,1]<<21)+q[:,2];_,wid=np.unique(key,return_inverse=True);wid=wid.ravel();WF=wid[HI];nw=wid.max()+1;cnt=np.bincount(WF.ravel(),minlength=nw);st=np.r_[0,np.cumsum(cnt)];od=np.argsort(WF.ravel(),kind='stable')//3
@njit(parallel=True,cache=True)
def close(p,n,kn,wid,st,od,HP,HI,HN):
  m=len(p);F=np.full(m,-1,np.int64);B=np.zeros((m,3))
  for i in prange(m):
    best=1e9
    for pas in range(2):
      for j in range(3):
        v=wid[kn[i,j]]
        for z in range(st[v],st[v+1]):
          f=od[z];a=HP[HI[f,0]];b=HP[HI[f,1]];c=HP[HI[f,2]];e0=b-a;e1=c-a;d=p[i]-a
          if pas==0:
            no=HN[HI[f,0]]
            if no[0]*n[i,0]+no[1]*n[i,1]+no[2]*n[i,2]<.15:continue
          d00=(e0*e0).sum();d01=(e0*e1).sum();d11=(e1*e1).sum();d20=(d*e0).sum();d21=(d*e1).sum();q=d00*d11-d01*d01
          if q<1e-24:continue
          v1=(d11*d20-d01*d21)/q;w1=(d00*d21-d01*d20)/q;u1=1-v1-w1
          if u1<0 or v1<0 or w1<0:
            u1=max(u1,0.);v1=max(v1,0.);w1=max(w1,0.);k=u1+v1+w1;u1/=k;v1/=k;w1/=k
          r=a*u1+b*v1+c*w1-p[i];dd=(r*r).sum()
          if dd<best:best=dd;F[i]=f;B[i,0]=u1;B[i,1]=v1;B[i,2]=w1
      if F[i]>=0:break
  return F,B
F,B=close(p,n,kn,wid,st,od,HP,HI,HN);log('closest',(F<0).sum());ok=F>=0;F[~ok]=0
col=np.asarray(Image.open(D+'/color.png'));orm=np.asarray(Image.open(D+'/orm.png'));nm=np.asarray(Image.open(D+'/nm.png'))
@njit(parallel=True,cache=True)
def samp(im,u):
  m=len(u);o=np.zeros((m,3),np.float32);S=im.shape[0]
  for i in prange(m):
    x=u[i,0]*S-.5;y=u[i,1]*S-.5;X=int(np.floor(x));Y=int(np.floor(y));fx=x-X;fy=y-Y
    for dy in range(2):
      for dx in range(2):
        w=(fx if dx else 1-fx)*(fy if dy else 1-fy);yy=min(max(Y+dy,0),S-1);xx=min(max(X+dx,0),S-1)
        for k in range(3):o[i,k]+=w*im[yy,xx,k]
  return o
hu=np.einsum('ij,ijk->ik',B,HU[HI[F]]);cs=samp(col,hu);os_=samp(orm,hu);ns=samp(nm,hu)/127.5-1;log('sampled')
# sculpt normal in space: its own smooth normal plus the generator's normal map (glTF convention, v runs down)
hn=np.einsum('ij,ijk->ik',B,HN[HI[F]]);hn/=np.maximum(np.linalg.norm(hn,axis=1,keepdims=True),1e-9)
def tang(P0,P1,P2,U0,U1,U2,N,flip):
  e1,e2=P1-P0,P2-P0;d1,d2=U1-U0,U2-U0;v1,v2=(-d1[:,1],-d2[:,1]) if flip else (d1[:,1],d2[:,1]);r=d1[:,0]*v2-d2[:,0]*v1;r=np.where(np.abs(r)<1e-18,1e-18,r)[:,None];t=(e1*v2[:,None]-e2*v1[:,None])/r;t-=N*(t*N).sum(1,keepdims=True);t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-12);b=np.cross(N,t)*np.sign(r);return t,b
a=HI[F];tt,bb=tang(HP[a[:,0]],HP[a[:,1]],HP[a[:,2]],HU[a[:,0]],HU[a[:,1]],HU[a[:,2]],hn,True);on=tt*ns[:,:1]+bb*ns[:,1:2]+hn*ns[:,2:];on/=np.maximum(np.linalg.norm(on,axis=1,keepdims=True),1e-9)
q=T[t];tt,bb=tang(P[q[:,0]],P[q[:,1]],P[q[:,2]],UV[t,0],UV[t,1],UV[t,2],n,False);tn=np.stack([(on*tt).sum(1),(on*bb).sum(1),(on*n).sum(1)],1);bad=(tn[:,2]<.1)|~ok;tn[bad]=[0,0,1];tn/=np.linalg.norm(tn,axis=1,keepdims=True);log('normals, bad',bad.mean().round(4))
lidt=(T>=nb).any(1)[t];vc=np.einsum('ij,ijk->ik',w,C[T[t]])*255;cs[lidt]=vc[lidt];tn[lidt]=[0,0,1];os_[lidt]=[255,230,0]
kw=np.stack([np.einsum('ij,ij->i',w,(K[T[t]]==k).astype('f8')) for k in range(6)],1)
if os.path.exists('/tmp/sk/grade_'+c['set']+'.py'):exec(open('/tmp/sk/grade_'+c['set']+'.py').read())
metal=np.clip(kw[:,4]*1.6-.3,0,1);os_[:,2]=metal*235;os_[:,1]=np.where(metal>.5,np.clip(os_[:,1]*.6,60,120),os_[:,1])
def full(v,fillv):
  o=np.zeros((S,S,3),'u1');o[ys,xs]=np.clip(v+.5,0,255).astype('u1');return o
mask=tid<0;ix=nd.distance_transform_edt(mask,return_distances=False,return_indices=True).astype('i4');O=[]
for v in(cs,os_,(tn*.5+.5)*255):o=full(v,0);O.append(o[ix[0],ix[1]])
for nme,o,q_ in(('basecolor',O[0],92),('rm',O[1],88),('normal',O[2],91)):Image.fromarray(o).save(f'{D}/x_{nme}.jpg',quality=q_,subsampling=0)
log('maps')
# ---- vertices: split where the charts split
key=np.concatenate([T.reshape(-1,1),np.round(UV.reshape(-1,2)*(1<<22)).astype('i8')],1);_,f_,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();v=T.reshape(-1)[f_];uv=UV.reshape(-1,2)[f_].copy();uv[:,1]=1-uv[:,1];idx=inv.reshape(-1,3)
W=np.load(D+'/wts2.npz')['F'][v];o=np.argsort(-W,1)[:,:4];wq=np.round(np.take_along_axis(W,o,1)*255).astype(int);wq[:,0]+=255-wq.sum(1);o=np.where(wq>0,o,0)
base=open(f'/home/user/Strayborn/src/models/{c["animal"]}_punk/body.glb','rb').read();jl=struct.unpack('<I',base[12:16])[0];J=json.loads(base[20:20+jl]);bo=28+jl
bufs=[];views=[];accs=[];off=0
def view(by,tg=None):
  global off
  pad=(-len(by))%4;bufs.append(by+b'\0'*pad);v_=dict(buffer=0,byteOffset=off,byteLength=len(by));off+=len(by)+pad
  if tg:v_['target']=tg
  views.append(v_);return len(views)-1
def acc(a,ct,ty,tg=None,norm=False,mm=False):
  d_=dict(bufferView=view(a.tobytes(),tg),componentType=ct,count=len(a),type=ty)
  if norm:d_['normalized']=True
  if mm:d_['min']=a.min(0).tolist();d_['max']=a.max(0).tolist()
  accs.append(d_);return len(accs)-1
sk=J['skins'][0];ia=J['accessors'][sk['inverseBindMatrices']];iv=J['bufferViews'][ia['bufferView']];ibm=np.frombuffer(base,'f4',ia['count']*16,bo+iv.get('byteOffset',0)+ia.get('byteOffset',0)).reshape(-1,16)
at=dict(POSITION=acc(P[v].astype('f4'),5126,'VEC3',34962,mm=True),NORMAL=acc(LN[v].astype('f4'),5126,'VEC3',34962),TEXCOORD_0=acc(uv.astype('f4'),5126,'VEC2',34962),JOINTS_0=acc(o.astype('u1'),5121,'VEC4',34962),WEIGHTS_0=acc(wq.astype('u1'),5121,'VEC4',34962,norm=True),_KIND=acc(np.repeat(K[v].astype('u1')[:,None],4,1),5121,'VEC4',34962))
ii=acc(idx.astype('u4').ravel(),5125,'SCALAR',34963);sk['inverseBindMatrices']=acc(ibm,5126,'MAT4')
mi=[i for i,x in enumerate(J['nodes']) if 'mesh' in x][0];J['meshes']=[dict(name=c['set'],primitives=[dict(attributes=at,indices=ii,material=0)])]
J['images']=[dict(bufferView=view(open(f'{D}/x_{k}.jpg','rb').read()),mimeType='image/jpeg',name=k) for k in('basecolor','rm','normal')];J['textures']=[dict(source=i) for i in range(3)];J.pop('samplers',None)
J['materials']=[dict(name=c['set'],pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=1)),normalTexture=dict(index=2))]
J['accessors']=accs;J['bufferViews']=views;J['buffers']=[dict(byteLength=off)];js=json.dumps(J,separators=(',',':')).encode();js+=b' '*((-len(js))%4);bn=b''.join(bufs)
out=f'/home/user/Strayborn/src/models/{c["set"]}';os.makedirs(out,exist_ok=True);open(out+'/body.glb','wb').write(struct.pack('<4sII',b'glTF',2,28+len(js)+len(bn))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(bn),b'BIN\0')+bn);log('glb',round((28+len(js)+len(bn))/1e6,1),'MB, verts',len(v))
