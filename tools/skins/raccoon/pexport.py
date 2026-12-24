import bpy,numpy as np,sys
from PIL import Image
OUT=sys.argv[1]
bpy.ops.wm.open_mainfile(filepath='/tmp/w/lowuv.blend');low=bpy.data.objects['low'];P=np.load('gear.npz')['P'];
# the thinned mesh has small creased slivers on smooth leather that go black under a raking stage light: ease the corners of every face that leans away from its surroundings
T_=np.empty(len(low.data.polygons)*3,int);low.data.polygons.foreach_get('vertices',T_);T_=T_.reshape(-1,3);P=P.astype(float);P0=P.copy();kv=np.load('kindv.npy');
# the chest pockets are leather inside the outline pfin.py paints, striped cotton outside it, or a jacket colour leaves slivers round them
from matplotlib.path import Path
q_=np.nonzero(np.load('kind.npz')['jack']&np.isin(np.round(kv),[3,14])&(P[:,1]<-.055)&(P[:,2]>1.2)&(P[:,2]<1.43)&(abs(P[:,0])>.10)&(abs(P[:,0])<.275))[0];kv[q_]=14
for pg in([(-.126,1.397),(-.262,1.394),(-.262,1.340),(-.224,1.335),(-.222,1.258),(-.187,1.232),(-.138,1.275),(-.136,1.350)],[(.112,1.395),(.262,1.394),(.262,1.338),(.224,1.335),(.224,1.255),(.181,1.230),(.134,1.258),(.127,1.345)]):kv[q_[Path(pg).contains_points(P[q_][:,[0,2]])]]=3
soft=np.isin(np.round(kv),[0,3,14])
E=np.unique(np.sort(np.vstack([T_[:,[0,1]],T_[:,[1,2]],T_[:,[2,0]]]),1),axis=0);E=np.vstack([E,E[:,::-1]]);deg=np.maximum(np.bincount(E[:,0],minlength=len(P)),1)
from scipy.sparse import coo_matrix,diags
SA=(diags(1/deg)@coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(len(P),)*2)).tocsr();avg=lambda Q:SA@Q
def lean():
    f=np.cross(P[T_[:,1]]-P[T_[:,0]],P[T_[:,2]]-P[T_[:,0]]);u=f/(np.linalg.norm(f,axis=1)[:,None]+1e-15);N=np.zeros_like(P)
    for k in range(3):np.add.at(N,T_[:,k],f)
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-15;N=avg(N);N/=np.linalg.norm(N,axis=1)[:,None]+1e-15;return (u[:,None]*N[T_]).sum(2).min(1)
P0=P.copy();X,Y,Z=P0.T;sx=lambda v:np.clip(v,0,1)**2*(3-2*np.clip(v,0,1))
P0=P.copy()
# press the crumbs out of the padded shoulders (4 mm at most; seams and braid stay in the normal map), or they stand up as black nicks when an arm lifts
yk=np.isin(kv,[14,3])*sx((Z-1.38)/.05)*sx((1.60-Z)/.03)*sx((abs(X)-.09)/.04)
for _ in range(16):P+=(avg(P)-P)*(.55*yk)[:,None]
m=P-P0;l=np.linalg.norm(m,axis=1);far=l>.004;P[far]=P0[far]+m[far]/l[far,None]*.004;P0=P.copy()
for it in range(14):
    c=lean();bad=np.zeros(len(P),bool);bad[T_[c<.72].ravel()]=1;bad&=soft
    if it in(0,13):print('leaning faces',(c<.72).sum(),'corners',bad.sum())
    A=avg(P);d=(A-P)*.6;P[bad]+=d[bad];m=P-P0;l=np.linalg.norm(m,axis=1);far=l>.0022;P[far]=P0[far]+m[far]/l[far,None]*.0022
# the ends of the armpit cuts crumple into small facets when the arm lifts: iron the cloth there (5 mm at most), and further down its weights too
pit=np.load('body.npz')['pit'];pm=sx((.080-np.linalg.norm(P[:,None]-pit[None],axis=2).min(1))/.045)*np.isin(kv,[14,3]);P0=P.copy()
bk=sx((.045-abs(X))/.025)*sx((Z-1.33)/.03)*sx((1.46-Z)/.03)*0*(Y>.05)*np.isin(kv,[14,3])  # a fold beside the back seam that starts with a step
for _ in range(40):P+=(avg(P)-P)*(.6*np.maximum(pm,bk))[:,None]
m=P-P0;l=np.linalg.norm(m,axis=1);far=l>.005;P[far]=P0[far]+m[far]/l[far,None]*.005
# no cloth over a button's rim
gb=np.load('gear.npz')
for (a_,b_),c_ in zip(gb['part'],gb['bt']):
    V_=gb['V'][a_:b_].astype(float);n_=np.linalg.eigh(np.cov((V_-V_.mean(0)).T))[1][:,0];n_=n_ if n_[1]<0 else -n_;r_=np.linalg.norm(V_-c_-((V_-c_)@n_)[:,None]*n_,axis=1);R_=r_.max()
    d_=P-c_;h_=d_@n_;r_=np.linalg.norm(d_-h_[:,None]*n_,axis=1);near=(r_<R_*2.7)&(abs(h_)<.014);over=np.where(near,np.maximum(h_-(-.0004+np.maximum(r_-R_*1.2,0)*.30),0),0);P-=over[:,None]*n_
    if over.max()>.0005:print('button',c_.round(3),'cloth pressed mm',(over.max()*1e3).round(1),(over>0).sum())
low.data.vertices.foreach_set('co',P.ravel())
np.save('fin.npy',P)
with bpy.data.libraries.load('/tmp/w/rig.blend') as (a,b):b.objects=['RaccoonSkinRig']
rig=b.objects[0];bpy.context.scene.collection.objects.link(rig)
low.name='skin';low.data.name='skin';low.data.shade_smooth();low.data.update()
for a in list(low.data.color_attributes):low.data.color_attributes.remove(a)
z=np.load('wts2.npz');F=z['F'].astype(float)
# a lifted arm folds the padded shoulder into pleats: share its turn over more cloth there, and leave a third of it with the shoulder bone
nm_=[str(q) for q in z['names']];v_=np.isin(kv,[14,3,4]).astype(float)*sx((Z-1.33)/.08)*sx((1.60-Z)/.03)*sx((abs(X)-.07)/.05)*sx((.29-abs(X))/.05)
for q in'LR':
    u,s_=nm_.index('upper_arm.'+q),nm_.index('shoulder.'+q);m=F[:,u]*.34*v_*sx((Z-1.38)/.06);F[:,u]-=m;F[:,s_]+=m
for _ in range(60):F+=(SA@F-F)*(.7*v_)[:,None]
pm=np.maximum(pm,np.isin(kv,[14,3])*sx((Z-1.04)/.10)*sx((1.48-Z)/.06)*np.maximum(sx((abs(X)-.05)/.04),sx((Y-.05)/.03))*sx((.27-abs(X))/.04))  # the jacket's side below the arm: patchy weights there stand up as crumbs
for _ in range(160):F+=(SA@F-F)*(.7*pm)[:,None]
o_=np.argsort(-F,1);r_=np.take_along_axis(F,o_,1);r_=np.maximum(r_-r_[:,4:5]*pm[:,None],0);r_[:,4:]=0;r_/=r_.sum(1,keepdims=True);F[:]=0;np.put_along_axis(F,o_,r_,1)
low.vertex_groups.clear()
for i,nmn in enumerate(z['names']):
    g=low.vertex_groups.new(name=str(nmn));q=(F[:,i]*255).round().astype(int);o=np.argsort(q);u,s=np.unique(q[o],return_index=True)
    for v,ix in zip(u,np.split(o,s[1:])):
        if v:g.add(ix.tolist(),v/255,'REPLACE')
# the modelled buttons, chain and fang: stiff pieces, each carried by the mean of the cloth behind it
G2=np.load('gear.npz');V2,F2=G2['V'].copy(),G2['F'];g2=bpy.data.meshes.new('g2');g2.from_pydata(V2.tolist(),[],F2.tolist());g2.validate();uvn=low.data.uv_layers.active.name;ul=g2.uv_layers.new(name=uvn);a_,b_,c_=G2['sq'];lv=np.empty(len(g2.loops),int);g2.loops.foreach_get('vertex_index',lv);q=G2['U'][lv]*(c_-14)*1.6-(c_-14)*.8;ul.data.foreach_set('uv',np.c_[(b_+q[:,0])/4096,1-(a_+q[:,1])/4096].astype('f4').ravel());g2.shade_smooth()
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
    near=np.maximum(near,sx((.016-cd)/.012)*np.isin(kv,[14,3]));t_=np.maximum(t_,near*sx((.055-cd)/.050))
for _ in range(6):t_+=(np.bincount(E[:,0],t_[E[:,1]],len(P))/deg-t_)*.5*np.isin(kv,[14,3])
# small creased facets on the pockets' outer edges and on the strap's upper lip flash pale under the lamps: shade them as one soft surface
n0_=len(P);kr_=np.round(kv);sf_=(np.isin(kr_,[3,14])&(P[:,2]>1.215)&(P[:,2]<1.41)&(abs(P[:,0])>.195)&(abs(P[:,0])<.28)&(P[:,1]<-.02))|((kr_==3)&(abs(P[:,0])>.25)&(P[:,2]>.958)&(P[:,2]<1.05))
for _ in range(25):A_=avg(N_[:n0_]);A_/=np.linalg.norm(A_,axis=1)[:,None]+1e-12;N_[:n0_][sf_]=A_[sf_]
n0_=len(P);N_[:n0_]=N_[:n0_]*(1-t_[:,None])+np.array([0,0,-1.])*t_[:,None];N_/=np.linalg.norm(N_,axis=1)[:,None]+1e-12;me.normals_split_custom_set_from_vertices(N_.tolist())
mt=bpy.data.materials.new('raccoon');mt.use_nodes=True;nt=mt.node_tree;bs=nt.nodes['Principled BSDF']
def tx(n,cs):
    im=bpy.data.images.load(f'/tmp/w/x_{n}.jpg');im.colorspace_settings.name=cs;x=nt.nodes.new('ShaderNodeTexImage');x.image=im;return x
b=tx('basecolor','sRGB');nt.links.new(b.outputs[0],bs.inputs['Base Color']);r=tx('rm','Non-Color');sp=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(r.outputs[0],sp.inputs[0]);nt.links.new(sp.outputs[1],bs.inputs['Roughness']);nt.links.new(sp.outputs[2],bs.inputs['Metallic'])
n=tx('normal','Non-Color');k=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(n.outputs[0],k.inputs['Color']);nt.links.new(k.outputs[0],bs.inputs['Normal'])
low.data.materials.clear();low.data.materials.append(mt)
bpy.ops.object.select_all(action='DESELECT');low.select_set(True);rig.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',use_selection=True,export_image_format='AUTO',export_animations=False,export_skins=True,export_yup=True,export_attributes=True,export_all_influences=False)
