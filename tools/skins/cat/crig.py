# skeleton refit + bone heat on a voxel proxy of the tail-less body
import bpy,bmesh,numpy as np,time
t=time.time();z=np.load('body.npz')
X_=np.load('tailx.npy');SP=np.concatenate([[(.005,.075,.965)],X_[::6],X_[-1:]])
from scipy.interpolate import CubicSpline
kn=np.r_[0,np.cumsum(np.linalg.norm(np.diff(SP,axis=0),axis=1))];kn/=kn[-1];cs=CubicSpline(kn,SP);tk=[.08,.31,.54,.77,1.];T=[tuple(cs(q)) for q in tk]
np.savez('spine.npz',X=cs(np.linspace(0,1,161)),tk=np.array(tk),T=np.array(T))
J={'hips':(0,-.012,.880,0,-.012,.975),'spine':(0,-.012,.995,0,-.008,1.135),'chest':(0,-.008,1.135,0,.012,1.395),'neck':(0,.012,1.395,0,.005,1.480),'head':(0,.005,1.480,0,-.010,1.620),'jaw':(0,-.065,1.500,0,-.165,1.478),
 'ear.L':(.085,-.045,1.640,.130,-.068,1.705),'ear.R':(-.085,-.045,1.640,-.125,-.068,1.705)}
for q,s_ in(('L',1),('R',-1)):
    J['shoulder.'+q]=(s_*.035,.015,1.385,s_*.163,.040,1.345);J['upper_arm.'+q]=(s_*.163,.040,1.345,s_*.243,.045,1.105);J['forearm.'+q]=(s_*.243,.045,1.105,s_*.315,.002,.890);J['hand.'+q]=(s_*.315,.002,.890,s_*.316,-.030,.750)
    J['thigh.'+q]=(s_*.090,-.015,.868,s_*.140,-.022,.520);J['shin.'+q]=(s_*.140,-.022,.520,s_*.178,-.020,.120);J['foot.'+q]=(s_*.178,-.020,.120,s_*.225,-.220,.02)
for i in range(4):J[f'tail.{i}']=(*T[i],*T[i+1])
open('joints.txt','w').write(repr({n:tuple(float(v) for v in J[n][:3]) for n in J}))
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='/tmp/w/oldwolf.glb');rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];rig.name='CatSkinRig'
for o in list(bpy.data.objects):
    if o is not rig:bpy.data.objects.remove(o)
bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
assert set(b.name for b in rig.data.edit_bones)==set(J),set(b.name for b in rig.data.edit_bones)^set(J)
for b in rig.data.edit_bones:b.use_connect=False
for b in rig.data.edit_bones:b.head=J[b.name][:3];b.tail=J[b.name][3:]
bpy.ops.object.mode_set(mode='OBJECT')
me=bpy.data.meshes.new('px');me.from_pydata(z['P'].tolist(),[],z['I'].tolist());px=bpy.data.objects.new('proxy',me);bpy.context.collection.objects.link(px)
m=px.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=.007;bpy.context.view_layer.objects.active=px;bpy.ops.object.modifier_apply(modifier='r')
bm=bmesh.new();bm.from_mesh(px.data);seen=set();best=[];cc=[]
for v in bm.verts:
    if v in seen:continue
    st=[v];seen.add(v);c=[]
    while st:
        w=st.pop();c.append(w)
        for e in w.link_edges:
            q=e.other_vert(w)
            if q not in seen:seen.add(q);st.append(q)
    cc.append(len(c))
    if len(c)>len(best):best=c
print('comps',sorted(cc)[-6:]);b=set(best);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in b],context='VERTS');bm.to_mesh(px.data);bm.free()
px.scale=(10,)*3;rig.scale=(10,)*3;bpy.ops.object.select_all(action='DESELECT');px.select_set(True);rig.select_set(True);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
for b in rig.data.bones:b.use_deform=not(b.name=='jaw' or b.name[:3]=='ear' or b.name[:4]=='tail')
bpy.context.view_layer.objects.active=rig;bpy.ops.object.parent_set(type='ARMATURE_AUTO')
G=[g.name for g in px.vertex_groups];W=np.zeros((len(px.data.vertices),len(G)),'f4')
for v in px.data.vertices:
    for g in v.groups:W[v.index,g.group]=g.weight
Q=np.empty(len(W)*3,'f4');px.data.vertices.foreach_get('co',Q);np.savez('heat.npz',W=W,G=np.array(G),Q=Q.reshape(-1,3)/10);print(G,'unweighted',(W.sum(1)<.01).sum(),'verts',len(W),time.time()-t)
bpy.data.objects.remove(px);bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);rig.scale=(.1,)*3;bpy.context.view_layer.objects.active=rig;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
for b in rig.data.bones:b.use_deform=True
bpy.ops.wm.save_as_mainfile(filepath='/tmp/w/rig.blend')
