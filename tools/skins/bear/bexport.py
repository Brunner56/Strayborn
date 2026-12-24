import bpy,numpy as np,sys
from PIL import Image
OUT=sys.argv[1]
bc,rm,nm=[Image.open(f'c_{n}.png').convert('RGB') for n in('basecolor','rm','normal')]
import os
if os.path.exists('f_basecolor.png'):bc=Image.open('f_basecolor.png').convert('RGB')
if os.path.exists('f_rm.png'):rm=Image.open('f_rm.png').convert('RGB')
if os.path.exists('f_normal.png'):nm=Image.open('f_normal.png').convert('RGB')
if 0:
    ao=Image.open('b_ao.png').convert('L').resize((4096,4096),3);r=list(rm.split());r[0]=ao;rm=Image.merge('RGB',r)
for n,i,q in(('basecolor',bc,91),('rm',rm,88),('normal',nm,90)):i.save(f'x_{n}.jpg',quality=q,subsampling=0)
bpy.ops.wm.open_mainfile(filepath='/tmp/w/lowuv.blend');low=bpy.data.objects['low'];P=np.load('heat2.npz')['P'];
# the thinned mesh has small creased slivers on smooth leather that go black under a raking stage light: ease the corners of every face that leans away from its surroundings
T_=np.empty(len(low.data.polygons)*3,int);low.data.polygons.foreach_get('vertices',T_);T_=T_.reshape(-1,3);P=P.astype(float);P0=P.copy();kv=np.load('kindv.npy');soft=np.isin(np.round(kv),[0,3,5,7])
E=np.unique(np.sort(np.vstack([T_[:,[0,1]],T_[:,[1,2]],T_[:,[2,0]]]),1),axis=0);E=np.vstack([E,E[:,::-1]]);deg=np.maximum(np.bincount(E[:,0],minlength=len(P)),1)
avg=lambda Q:np.stack([np.bincount(E[:,0],Q[E[:,1],k],len(P)) for k in range(3)],1)/deg[:,None]
def lean():
    f=np.cross(P[T_[:,1]]-P[T_[:,0]],P[T_[:,2]]-P[T_[:,0]]);u=f/(np.linalg.norm(f,axis=1)[:,None]+1e-15);N=np.zeros_like(P)
    for k in range(3):np.add.at(N,T_[:,k],f)
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-15;N=avg(N);N/=np.linalg.norm(N,axis=1)[:,None]+1e-15;return (u[:,None]*N[T_]).sum(2).min(1)
# the yoke and collar are squeezed whenever an arm comes up, which turns any small bump over: iron them (their creases stay in the normal map)
sx=lambda v:np.clip(v,0,1)**2*(3-2*np.clip(v,0,1));X,Y,Z=P0.T;yoke=sx((Z-1.23)/.05)*sx((1.52-Z)/.03)*sx((.262-abs(X))/.02)*sx((abs(X)-.045)/.03)*soft
for _ in range(5):P+=(avg(P)-P)*(.55*yoke)[:,None]
m=P-P0;l=np.linalg.norm(m,axis=1);far=l>.003;P[far]=P0[far]+m[far]/l[far,None]*.003
print('yoke moved mm',np.percentile(np.linalg.norm(P-P0,axis=1)[yoke>.8]*1e3,[50,95,100]).round(1));P0=P.copy()
for it in range(14):
    c=lean();bad=np.zeros(len(P),bool);bad[T_[c<.72].ravel()]=1;bad&=soft
    if it in(0,13):print('leaning faces',(c<.72).sum(),'corners',bad.sum())
    A=avg(P);d=(A-P)*.6;P[bad]+=d[bad];m=P-P0;l=np.linalg.norm(m,axis=1);far=l>.0022;P[far]=P0[far]+m[far]/l[far,None]*.0022
# the fold where the sleeve goes into the vest opens and closes with the arm: press the sculpted crumbs out of both its lips (6 mm at most), or they stand up as black spikes
sm_=np.load('seam.npy').astype(float);reg=soft*sx((Z-1.24)/.06)*sx((1.53-Z)/.03)*sx((abs(X)-.13)/.03)*sx((.33-abs(X))/.03)
from scipy.spatial import cKDTree
# ... but not the shirt collar, whose crisp edge lies loose on the vest
reg*=sx((cKDTree(P[(np.round(kv)==0)&(sm_>.05)&(abs(X)<.21)&(Z>1.36)]).query(P)[0]-.008)/.02);w_=np.maximum(sx((.022-abs(sm_))/.010)*soft*sx((Z-1.24)/.06),.6*reg);w_=np.maximum(w_,(sm_<0)*soft*sx((.37-abs(X))/.03)*sx((Z-1.20)/.05));P0=P.copy()
for _ in range(40):P+=(avg(P)-P)*(.6*w_)[:,None];m=P-P0;l=np.linalg.norm(m,axis=1);far=l>.006;P[far]=P0[far]+m[far]/l[far,None]*.006
low.data.vertices.foreach_set('co',P.ravel())
with bpy.data.libraries.load('/tmp/w/rig.blend') as (a,b):b.objects=['BearSkinRig']
rig=b.objects[0];bpy.context.scene.collection.objects.link(rig)
low.name='skin';low.data.name='skin';low.data.shade_smooth();low.data.update()
for a in list(low.data.color_attributes):low.data.color_attributes.remove(a)
z=np.load('wts2.npz');F=z['F'].astype(float)
# the leather of the vest hangs on the ribs: most of what the upper arm pulled there goes to the shoulder bone (faded out over the mesh, so nothing tears at the armhole)
nm_=[str(q) for q in z['names']];v_=np.isin(np.round(kv),[3,7]).astype(float)*sx((Z-1.12)/.06)*sx((1.52-Z)/.03)*(abs(X)<.27)
for _ in range(9):v_=.5*v_+.5*np.stack([np.bincount(E[:,0],v_[E[:,1]],len(P))/deg],1)[:,0]
for q in'LR':
    u,s_=nm_.index('upper_arm.'+q),nm_.index('shoulder.'+q);m=F[:,u]*.65*v_;F[:,u]-=m;F[:,s_]+=m
for _ in range(30):F+=(np.stack([np.bincount(E[:,0],F[E[:,1],k],len(P)) for k in range(F.shape[1])],1)/deg[:,None]-F)*(.7*reg)[:,None]
low.vertex_groups.clear()
for i,nmn in enumerate(z['names']):
    g=low.vertex_groups.new(name=str(nmn));q=(F[:,i]*255).round().astype(int);o=np.argsort(q);u,s=np.unique(q[o],return_index=True)
    for v,ix in zip(u,np.split(o,s[1:])):
        if v:g.add(ix.tolist(),v/255,'REPLACE')
for m in list(low.modifiers):low.modifiers.remove(m)
low.parent=rig;m=low.modifiers.new('a','ARMATURE');m.object=rig
kv=np.load('kindv.npy').astype('f4');at=low.data.attributes.new('_KIND','FLOAT','POINT');at.data.foreach_set('value',kv)
at=low.data.attributes.new('_SEAM','FLOAT','POINT');at.data.foreach_set('value',np.load('seam.npy').astype('f4'))
mt=bpy.data.materials.new('bear');mt.use_nodes=True;nt=mt.node_tree;bs=nt.nodes['Principled BSDF']
def tx(n,cs):
    im=bpy.data.images.load(f'/tmp/w/x_{n}.jpg');im.colorspace_settings.name=cs;x=nt.nodes.new('ShaderNodeTexImage');x.image=im;return x
b=tx('basecolor','sRGB');nt.links.new(b.outputs[0],bs.inputs['Base Color']);r=tx('rm','Non-Color');sp=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(r.outputs[0],sp.inputs[0]);nt.links.new(sp.outputs[1],bs.inputs['Roughness']);nt.links.new(sp.outputs[2],bs.inputs['Metallic'])
n=tx('normal','Non-Color');k=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(n.outputs[0],k.inputs['Color']);nt.links.new(k.outputs[0],bs.inputs['Normal'])
low.data.materials.clear();low.data.materials.append(mt)
bpy.ops.object.select_all(action='DESELECT');low.select_set(True);rig.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',use_selection=True,export_image_format='AUTO',export_animations=False,export_skins=True,export_yup=True,export_attributes=True,export_all_influences=False)
