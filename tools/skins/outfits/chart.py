import sys;DR=sys.argv[1]
import bpy,numpy as np,time
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import connected_components
t0=time.time();MIN=28
z=np.load(DR+'/heat2.npz');P=z['P'];n=len(P);bpy.ops.wm.open_mainfile(filepath='/tmp/sk/'+DR+'/low2.blend');bpy.context.view_layer.objects.active=bpy.data.objects['low'];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.object.mode_set(mode='OBJECT');me=bpy.data.meshes['low'];assert len(me.vertices)==n;I=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',I);I=I.reshape(-1,3);T=len(I);print(T)
E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);E2=np.concatenate([E,E[:,::-1]])
A=coo_matrix((np.ones(len(E2)),(E2[:,0],E2[:,1])),shape=(n,n)).tocsr();A.data[:]=1;A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
S=P.copy().astype(float)
for _ in range(5):S=S*.4+(A@S)*.6
N=np.cross(S[I[:,1]]-S[I[:,0]],S[I[:,2]]-S[I[:,0]]);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
# face adjacency
key=np.sort(E,1);k=key[:,0].astype('i8')*n+key[:,1];f=np.tile(np.arange(T),3);o=np.argsort(k,kind='stable');k=k[o];f=f[o];m=k[1:]==k[:-1];a,b=f[:-1][m],f[1:][m];ek=k[:-1][m]
F=coo_matrix((np.ones(2*len(a)),(np.r_[a,b],np.r_[b,a])),shape=(T,T)).tocsr()
D=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]],float)
sc=N@D.T;sc[:,4:]-=.12;L=sc.argmax(1)
for _ in range(14):
    H=np.eye(6)[L];L=(sc*.9+(F@H)*.45).argmax(1)
def comps(L):
    s=L[a]==L[b];return connected_components(coo_matrix((np.ones(s.sum()),(a[s],b[s])),shape=(T,T)),directed=False)[1]
C=comps(L)
for _ in range(12): # fold small charts into the neighbour they share most border with
    cnt=np.bincount(C);small=cnt[C]<MIN
    s=(C[a]!=C[b]);x=np.r_[C[a[s]],C[b[s]]];y=np.r_[C[b[s]],C[a[s]]]
    ok=cnt[x]<MIN;x,y=x[ok],y[ok]
    if not len(x):break
    B=coo_matrix((np.ones(len(x))*1.0+cnt[y]*1e-7,(x,y)),shape=(len(cnt),len(cnt))).tocsr();best=np.asarray(B.argmax(1)).ravel();has=np.asarray(B.sum(1)).ravel()>0
    mp=np.arange(len(cnt));q=has&(cnt<MIN)&((cnt[best]>cnt)|((cnt[best]==cnt)&(best<mp)));mp[q]=best[q];C=np.unique(mp[C],return_inverse=True)[1]
ob=bpy.data.objects['low']
print('charts',C.max()+1,'t',time.time()-t0)
me=bpy.data.meshes['low'];ob=bpy.data.objects['low']


wt=np.load(DR+'/wts2.npz');hd=wt['F'][:,list(wt['names']).index('head')];nfv=(wt['tl']<.5)&((hd<.6))
Nr=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]).astype(float);Nu=Nr/np.maximum(np.linalg.norm(Nr,axis=1,keepdims=True),1e-14)
def axes(C):
    nc=C.max()+1;ax=np.stack([np.bincount(C,(N*np.linalg.norm(Nr,axis=1,keepdims=True))[:,i],nc) for i in range(3)],1);return ax/np.maximum(np.linalg.norm(ax,axis=1,keepdims=True),1e-14)
aw=(Nu*axes(C)[C]).sum(1)<.1
aw&=nfv[I].all(1)
ax=axes(C)
# grow by one ring so slivers join up, then give each patch its own chart
g_=(np.asarray(F@aw.astype(float)).ravel()>=2);aw|=g_
L2=np.where(aw,C.max()+1+(Nu@D.T).argmax(1),C);C2=comps(L2);cnt=np.bincount(C2)
tiny=aw&(cnt[C2]<5);C=np.unique(np.where(tiny,-1-C,C2),return_inverse=True)[1]
# tiny leftovers go back to the chart they came from
rep={}
C0=np.where(tiny,-1,C2);k0=np.zeros(C2.max()+1,int)
back=np.arange(T)[tiny]
for _ in range(6):
    if not len(back):break
    r_=F[back];lab=np.array([next((C0[j] for j in r_.indices[r_.indptr[q]:r_.indptr[q+1]] if C0[j]>=0),-1) for q in range(len(back))]);C0[back]=lab;back=back[lab<0]
C0[C0<0]=C0.max()+1;C=np.unique(C0,return_inverse=True)[1];print('charts after split',C.max()+1,'away faces',aw.sum())
nc=C.max()+1
ax=np.stack([np.bincount(C,(Nr*0+Nu*np.linalg.norm(Nr,axis=1,keepdims=True))[:,i],nc) for i in range(3)],1);q0=np.linalg.norm(ax,axis=1,keepdims=True);ax=np.where(q0>1e-12,ax/np.maximum(q0,1e-12),[[0,0,1.]])
up=np.where(np.abs(ax[:,2:])<.9,[[0,0,1.]],[[0,1.,0]]);X=np.cross(up,ax);X/=np.linalg.norm(X,axis=1,keepdims=True);Y=np.cross(ax,X)
# layers that fold over each other inside one flat chart would share texels: peel the lower one off into charts of its own
def samples():
    e=np.sqrt(np.linalg.norm(Nr,axis=1));k=np.clip(np.ceil(e/.0009),2,60).astype(int);F_,W_=[],[]
    for q in np.unique(k):
        i,j=np.meshgrid(np.arange(q),np.arange(q),indexing='ij');m=i+j<q;w=np.stack([(i[m]+1/3)/q,(j[m]+1/3)/q],1);w=np.c_[1-w.sum(1),w];f_=np.nonzero(k==q)[0];F_.append(np.repeat(f_,len(w)));W_.append(np.tile(w,(len(f_),1)))
    F_=np.concatenate(F_);return F_,(P[I[F_]]*np.concatenate(W_)[...,None]).sum(1)
sf,sp=samples();ns=np.bincount(sf,minlength=T)
for it in range(8):
    c=C[sf];u_=np.floor((sp*X[c]).sum(1)/.001).astype('i8')+4000;v_=np.floor((sp*Y[c]).sum(1)/.001).astype('i8')+4000;z_=(sp*ax[c]).sum(1);ky=(c.astype('i8')*8192+u_)*8192+v_;o=np.lexsort((-z_,ky));kk=ky[o];st_=np.r_[True,kk[1:]!=kk[:-1]];top=z_[o][np.maximum.accumulate(np.where(st_,np.arange(len(o)),0))];un=np.zeros(len(o));un[o]=top-z_[o]>.003
    U=np.bincount(sf,un,T)/ns>.04;print('peel',it,U.sum(),'charts',nc)
    if U.sum()<30:break
    C=comps(np.where(U,C+nc,C));nc=C.max()+1
    ax=np.stack([np.bincount(C,Nr[:,i],nc) for i in range(3)],1);q0=np.linalg.norm(ax,axis=1,keepdims=True);ax=np.where(q0>1e-12,ax/np.maximum(q0,1e-12),[[0,0,1.]])
    up=np.where(np.abs(ax[:,2:])<.9,[[0,0,1.]],[[0,1.,0]]);X=np.cross(up,ax);X/=np.linalg.norm(X,axis=1,keepdims=True);Y=np.cross(ax,X)
wt=np.load(DR+'/wts2.npz');dens=np.where(wt['tl']>.5,.3,1.0);hd=wt['F'][:,list(wt['names']).index('head')]
dens=np.where((hd>.6)&(P[:,1]>-.19),.5,dens);dens=np.where((hd>.6)&(P[:,1]<=-.19),1.25,dens)
fd=np.bincount(C,dens[I].mean(1),nc)/np.bincount(C)
V=P[I];uv=np.stack([(V*X[C][:,None]).sum(2),(V*Y[C][:,None]).sum(2)],2)*fd[C][:,None,None]*.5
uv[...,0]+=C[:,None]*1.7 # keep charts apart so they read as separate islands


cosb=(Nr*ax[C]).sum(1)/np.maximum(np.linalg.norm(Nr,axis=1),1e-14);w_=np.linalg.norm(Nr,axis=1);print('area share facing away/steep',w_[cosb<=0].sum()/w_.sum(),w_[cosb<.3].sum()/w_.sum());nf=(wt['tl'][I].mean(1)<.5)&(hd[I].mean(1)<.5);print('nonfur away',w_[(cosb<=0)&nf].sum()/w_[nf].sum())
me.uv_layers[0].data.foreach_set('uv',uv.astype('f4').ravel());me.update()
bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=.0009,shape_method='CONCAVE');print('packed',time.time()-t0)
bpy.ops.object.mode_set(mode='OBJECT')
uv=np.empty(len(me.loops)*2,'f4');me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,3,2)
p=uv[:,1]-uv[:,0];q=uv[:,2]-uv[:,0];ar=(p[:,0]*q[:,1]-p[:,1]*q[:,0])/2;
I2=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',I2);I=I2.reshape(-1,3);print('faces',len(I),T);w3=np.linalg.norm(np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]),axis=1)/2;
r=np.abs(ar)/np.maximum(w3,1e-14);print('uv use',np.abs(ar).sum(),'flipped area',np.abs(ar[ar<0]).sum(),'density pct 1/10/50/90',np.percentile(np.sqrt(r)*4096/1000,[1,10,50,90]),'px/mm',uv.min(),uv.max())
np.savez(DR+'/uvc.npz',uv=uv,I=I,P=P,C=C)
bpy.ops.wm.save_as_mainfile(filepath='/tmp/sk/'+DR+'/lowuv.blend')
from PIL import Image,ImageDraw
im=Image.new('RGB',(1500,1500));d=ImageDraw.Draw(im);cl=np.random.default_rng(1).integers(60,255,(C.max()+1,3))
for t,c in zip((uv*[1500,-1500]+[0,1500]),C):d.polygon([tuple(v) for v in t],fill=tuple(cl[c].tolist()))
im.save(DR+'/uvc.png')
