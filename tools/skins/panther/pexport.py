import bpy,numpy as np,sys
from PIL import Image
OUT=sys.argv[1]
bpy.ops.wm.open_mainfile(filepath='/tmp/w/lowuv.blend');low=bpy.data.objects['low'];P=np.load('gear2.npz')['P'];
# the thinned mesh has small creased slivers on smooth leather that go black under a raking stage light: ease the corners of every face that leans away from its surroundings
T_=np.empty(len(low.data.polygons)*3,int);low.data.polygons.foreach_get('vertices',T_);T_=T_.reshape(-1,3);P=P.astype(float);P0=P.copy();kv=np.load('kindv.npy');soft=np.isin(np.round(kv),[0,3,10,11])&(np.arange(len(kv))<int(np.load('links.npz')['n0']))
E=np.unique(np.sort(np.vstack([T_[:,[0,1]],T_[:,[1,2]],T_[:,[2,0]]]),1),axis=0);E=np.vstack([E,E[:,::-1]]);deg=np.maximum(np.bincount(E[:,0],minlength=len(P)),1)
avg=lambda Q:np.stack([np.bincount(E[:,0],Q[E[:,1],k],len(P)) for k in range(3)],1)/deg[:,None]
def lean():
    f=np.cross(P[T_[:,1]]-P[T_[:,0]],P[T_[:,2]]-P[T_[:,0]]);u=f/(np.linalg.norm(f,axis=1)[:,None]+1e-15);N=np.zeros_like(P)
    for k in range(3):np.add.at(N,T_[:,k],f)
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-15;N=avg(N);N/=np.linalg.norm(N,axis=1)[:,None]+1e-15;return (u[:,None]*N[T_]).sum(2).min(1)
P0=P.copy();X,Y,Z=P0.T;sx=lambda v:np.clip(v,0,1)**2*(3-2*np.clip(v,0,1))
P0=P.copy()
# press the crumbs out of the padded shoulders (4 mm at most; seams and braid stay in the normal map), or they stand up as black nicks when an arm lifts
yk=np.isin(kv,[10,11])*sx((Z-1.42)/.05)*sx((1.66-Z)/.03)*sx((abs(X)-.09)/.04)
for _ in range(16):P+=(avg(P)-P)*(.55*yk)[:,None]
m=P-P0;l=np.linalg.norm(m,axis=1);far=l>.004;P[far]=P0[far]+m[far]/l[far,None]*.004;P0=P.copy()
for it in range(14):
    c=lean();bad=np.zeros(len(P),bool);bad[T_[c<.72].ravel()]=1;bad&=soft
    if it in(0,13):print('leaning faces',(c<.72).sum(),'corners',bad.sum())
    A=avg(P);d=(A-P)*.6;P[bad]+=d[bad];m=P-P0;l=np.linalg.norm(m,axis=1);far=l>.0022;P[far]=P0[far]+m[far]/l[far,None]*.0022
# the ends of the armpit cuts crumple into small facets when the arm lifts: iron the cloth there (5 mm at most), and further down its weights too
pit=np.load('body.npz')['pit'];pm=sx((.080-np.linalg.norm(P[:,None]-pit[None],axis=2).min(1))/.045)*np.isin(kv,[10,11]);P0=P.copy()
bk=sx((.045-abs(X))/.025)*sx((Z-1.33)/.03)*sx((1.46-Z)/.03)*(Y>.05)*np.isin(kv,[10,11])  # a fold beside the back seam that starts with a step
for _ in range(40):P+=(avg(P)-P)*(.6*np.maximum(pm,bk))[:,None]
m=P-P0;l=np.linalg.norm(m,axis=1);far=l>.005;P[far]=P0[far]+m[far]/l[far,None]*.005
# no cloth over a button's rim: beside it the velvet may rise only gently
gb=np.load('gear2.npz')
for a_,b_ in gb['part'][:15]:
    V_=gb['V'][a_:b_].astype(float);c_=V_.mean(0);n_=np.linalg.eigh(np.cov((V_-c_).T))[1][:,0];h_=(V_-c_)@n_;r_=np.linalg.norm(V_-c_-h_[:,None]*n_,axis=1);R_=r_.max()
    if h_[r_<R_*.2].mean()<h_[r_>R_*.8].mean():n_=-n_
    d_=P-c_;h_=d_@n_;r_=np.linalg.norm(d_-h_[:,None]*n_,axis=1);iron=sx((R_*2.7-r_)/(R_*.9))*(abs(h_)<.012)*np.isin(kv,[10,11])  # creases left by the old lump
    if a_ in(gb['part'][2][0],gb['part'][8][0]):
        for _ in range(30):P+=(avg(P)-P)*(.6*iron)[:,None]
    d_=P-c_;h_=d_@n_;r_=np.linalg.norm(d_-h_[:,None]*n_,axis=1);near=(r_<R_*2.7)&(abs(h_)<.02)&(kv!=4);over=np.where(near,np.maximum(h_-(-.0018+np.maximum(r_-R_*1.25,0)*.33),0),0);P-=over[:,None]*n_;kv[near&(kv<3)&(r_<R_*1.4)&(h_>-.006)]=10
    if over.max()>.0005:print('button',c_.round(3),'cloth pressed mm',(over.max()*1e3).round(1),(over>0).sum())
low.data.vertices.foreach_set('co',P.ravel())
with bpy.data.libraries.load('/tmp/w/rig.blend') as (a,b):b.objects=['PantherSkinRig']
rig=b.objects[0];bpy.context.scene.collection.objects.link(rig)
low.name='skin';low.data.name='skin';low.data.shade_smooth();low.data.update()
for a in list(low.data.color_attributes):low.data.color_attributes.remove(a)
z=np.load('wts2.npz');F=z['F'].astype(float)
# a lifted arm folds the padded shoulder into pleats: share its turn over more cloth there, and leave a third of it with the shoulder bone
nm_=[str(q) for q in z['names']];v_=np.isin(kv,[10,11,4]).astype(float)*sx((Z-1.36)/.08)*sx((1.66-Z)/.03)*sx((abs(X)-.07)/.05)*sx((.29-abs(X))/.05)
for q in'LR':
    u,s_=nm_.index('upper_arm.'+q),nm_.index('shoulder.'+q);m=F[:,u]*.34*v_*sx((Z-1.42)/.06);F[:,u]-=m;F[:,s_]+=m
for _ in range(60):F+=(np.stack([np.bincount(E[:,0],F[E[:,1],k],len(P)) for k in range(F.shape[1])],1)/deg[:,None]-F)*(.7*v_)[:,None]
pm=np.maximum(pm,np.isin(kv,[10,11])*sx((Z-1.10)/.10)*sx((1.52-Z)/.06)*np.maximum(sx((abs(X)-.05)/.04),sx((Y-.05)/.03))*sx((.27-abs(X))/.04))  # the jacket's side below the arm: patchy weights there stand up as crumbs
for _ in range(160):F+=(np.stack([np.bincount(E[:,0],F[E[:,1],k],len(P)) for k in range(F.shape[1])],1)/deg[:,None]-F)*(.7*pm)[:,None]
o_=np.argsort(-F,1);r_=np.take_along_axis(F,o_,1);r_=np.maximum(r_-r_[:,4:5]*pm[:,None],0);r_[:,4:]=0;r_/=r_.sum(1,keepdims=True);F[:]=0;np.put_along_axis(F,o_,r_,1)
low.vertex_groups.clear()
for i,nmn in enumerate(z['names']):
    g=low.vertex_groups.new(name=str(nmn));q=(F[:,i]*255).round().astype(int);o=np.argsort(q);u,s=np.unique(q[o],return_index=True)
    for v,ix in zip(u,np.split(o,s[1:])):
        if v:g.add(ix.tolist(),v/255,'REPLACE')
# the modelled buttons, chain and fang: stiff pieces, each carried by the mean of the cloth behind it
G2=np.load('gear2.npz');V2,F2=G2['V'].copy(),G2['F'];V2[slice(*G2['part'][2])]+=np.array([-.75,-.66,.05])*.0018;V2[slice(*G2['part'][8])]+=np.array([.65,-.73,.22])*.001;g2=bpy.data.meshes.new('g2');g2.from_pydata(V2.tolist(),[],F2.tolist());g2.validate();uvn=low.data.uv_layers.active.name;ul=g2.uv_layers.new(name=uvn);a_,b_,c_=G2['sq'];lv=np.empty(len(g2.loops),int);g2.loops.foreach_get('vertex_index',lv);q=G2['U'][lv]*(c_-14)*1.6-(c_-14)*.8;ul.data.foreach_set('uv',np.c_[(b_+q[:,0])/4096,1-(a_+q[:,1])/4096].astype('f4').ravel());g2.shade_smooth()
go=bpy.data.objects.new('g2',g2);bpy.context.scene.collection.objects.link(go)
for i,nmn in enumerate(z['names']):
    g=go.vertex_groups.new(name=str(nmn))
    for (a,b),sr in zip(G2['part'],G2['src']):
        w_=float(F[sr,i].mean())
        if w_>.004:g.add(list(range(int(a),int(b))),w_,'REPLACE')
at=go.data.attributes.new('_KIND','FLOAT','POINT');at.data.foreach_set('value',np.full(len(V2),4,'f4'))
for m in list(low.modifiers):low.modifiers.remove(m)
low.parent=rig;m=low.modifiers.new('a','ARMATURE');m.object=rig
kv=kv.astype('f4');at=low.data.attributes.new('_KIND','FLOAT','POINT');at.data.foreach_set('value',kv)
bpy.ops.object.select_all(action='DESELECT');go.select_set(True);low.select_set(True);bpy.context.view_layer.objects.active=low;bpy.ops.object.join()
# the two linings of an armpit face each other when the arm hangs, but open into one web when it lifts: turn their normals down towards the fold,
# or light and dark meet there in a row of teeth
me=low.data;N_=np.empty(len(me.vertices)*3);me.vertices.foreach_get('normal',N_);N_=N_.reshape(-1,3);lin=np.load('body.npz')['lin'];t_=np.zeros(len(P))
for q in(0,2):
    a_,b_=pit[q],pit[q+1];u_=np.clip(((P-a_)@(b_-a_))/((b_-a_)@(b_-a_)),0,1);cd=np.linalg.norm(P-(a_+u_[:,None]*(b_-a_)),axis=1);near=np.zeros(len(P));near[lin]=1
    near=np.maximum(near,sx((.016-cd)/.012)*np.isin(kv,[10,11]));t_=np.maximum(t_,near*sx((.055-cd)/.050))
for _ in range(6):t_+=(np.bincount(E[:,0],t_[E[:,1]],len(P))/deg-t_)*.5*np.isin(kv,[10,11])
n0_=len(P);N_[:n0_]=N_[:n0_]*(1-t_[:,None])+np.array([0,0,-1.])*t_[:,None];N_/=np.linalg.norm(N_,axis=1)[:,None]+1e-12;me.normals_split_custom_set_from_vertices(N_.tolist())
mt=bpy.data.materials.new('panther');mt.use_nodes=True;nt=mt.node_tree;bs=nt.nodes['Principled BSDF']
def tx(n,cs):
    im=bpy.data.images.load(f'/tmp/w/x_{n}.jpg');im.colorspace_settings.name=cs;x=nt.nodes.new('ShaderNodeTexImage');x.image=im;return x
b=tx('basecolor','sRGB');nt.links.new(b.outputs[0],bs.inputs['Base Color']);r=tx('rm','Non-Color');sp=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(r.outputs[0],sp.inputs[0]);nt.links.new(sp.outputs[1],bs.inputs['Roughness']);nt.links.new(sp.outputs[2],bs.inputs['Metallic'])
n=tx('normal','Non-Color');k=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(n.outputs[0],k.inputs['Color']);nt.links.new(k.outputs[0],bs.inputs['Normal'])
low.data.materials.clear();low.data.materials.append(mt)
bpy.ops.object.select_all(action='DESELECT');low.select_set(True);rig.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',use_selection=True,export_image_format='AUTO',export_animations=False,export_skins=True,export_yup=True,export_attributes=True,export_all_influences=False)
