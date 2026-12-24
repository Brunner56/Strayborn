# skeleton refit + bone heat on a voxel proxy of the tail-less body
import bpy,bmesh,numpy as np,time
t=time.time();z=np.load('body.npz')
X_=np.load('tailx.npy');SP=np.concatenate([[(.012,.085,1.0)],X_[::6],X_[-1:]])
from scipy.interpolate import CubicSpline
kn=np.r_[0,np.cumsum(np.linalg.norm(np.diff(SP,axis=0),axis=1))];kn/=kn[-1];cs=CubicSpline(kn,SP);tk=[.08,.31,.54,.77,1.];T=[tuple(cs(q)) for q in tk]
np.savez('spine.npz',X=cs(np.linspace(0,1,161)),tk=np.array(tk),T=np.array(T))
J={'hips': (0, -0.035, 0.9, 0, -0.035, 1.01), 'spine': (0, -0.035, 1.03, 0, -0.028, 1.185), 'chest': (0, -0.028, 1.185, 0, 0.005, 1.5), 'neck': (0, 0.005, 1.5, 0, -0.015, 1.605), 'head': (0, -0.015, 1.605, 0, -0.025, 1.68), 'ear.L': (0.085, -0.07, 1.79, 0.11, -0.07, 1.835), 'ear.R': (-0.085, -0.07, 1.79, -0.11, -0.07, 1.835), 'jaw': (0, -0.09, 1.625, 0, -0.2, 1.61), 'shoulder.L': (0.05, 0.01, 1.495, 0.198, 0.045, 1.475), 'upper_arm.L': (0.198, 0.045, 1.475, 0.285, 0.055, 1.215), 'forearm.L': (0.285, 0.055, 1.215, 0.342, -0.01, 0.975), 'hand.L': (0.342, -0.01, 0.975, 0.335, -0.045, 0.8), 'thigh.L': (0.1, -0.035, 0.9, 0.157, -0.035, 0.525), 'shin.L': (0.157, -0.035, 0.525, 0.172, 0.005, 0.14), 'foot.L': (0.172, 0.005, 0.14, 0.225, -0.24, 0.0), 'shoulder.R': (-0.05, 0.01, 1.495, -0.198, 0.02, 1.475), 'upper_arm.R': (-0.198, 0.02, 1.475, -0.285, 0.015, 1.215), 'forearm.R': (-0.285, 0.015, 1.215, -0.342, -0.073, 0.975), 'hand.R': (-0.342, -0.073, 0.975, -0.335, -0.108, 0.8), 'thigh.R': (-0.1, -0.035, 0.9, -0.157, -0.035, 0.525), 'shin.R': (-0.157, -0.035, 0.525, -0.172, 0.005, 0.14), 'foot.R': (-0.172, 0.005, 0.14, -0.225, -0.24, 0.0)}
for i in range(4):J[f'tail.{i}']=(*T[i],*T[i+1])
open('joints.txt','w').write(repr({n:tuple(float(v) for v in J[n][:3]) for n in J}))
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='/tmp/w/oldwolf.glb');rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];rig.name='PantherSkinRig'
for o in list(bpy.data.objects):
    if o is not rig:bpy.data.objects.remove(o)
bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
assert set(b.name for b in rig.data.edit_bones)==set(J),set(b.name for b in rig.data.edit_bones)^set(J)
for b in rig.data.edit_bones:b.use_connect=False
for b in rig.data.edit_bones:b.head=J[b.name][:3];b.tail=J[b.name][3:]
bpy.ops.object.mode_set(mode='OBJECT')
me=bpy.data.meshes.new('px');me.from_pydata(z['P'].tolist(),[],z['I'].tolist());px=bpy.data.objects.new('proxy',me);bpy.context.collection.objects.link(px)
m=px.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=.010;bpy.context.view_layer.objects.active=px;bpy.ops.object.modifier_apply(modifier='r')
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
