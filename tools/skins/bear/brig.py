# skeleton refit + bone heat on a voxel proxy of the tail-less body
import bpy,bmesh,numpy as np,time
t=time.time();z=np.load('body.npz')
J={'hips': (0.0, -0.0422, 0.7784, 0.0, -0.0422, 0.8951), 'spine': (0.0, -0.0422, 0.9243, 0.0, -0.047, 1.0897), 'chest': (0.0, -0.047, 1.0897, 0.0, -0.0324, 1.4011), 'neck': (0.0, -0.0324, 1.4011, 0.0, -0.0519, 1.4984), 'head': (0.0, -0.0519, 1.4984, 0.0, -0.0616, 1.5762), 'jaw': (0.0, -0.1395, 1.5324, 0.0, -0.2368, 1.5178), 'ear.L': (0.1119, -0.1103, 1.7124, 0.1411, -0.1103, 1.7708), 'ear.R': (-0.1119, -0.1103, 1.7124, -0.1411, -0.1103, 1.7708), 'shoulder.L': (0.0486, -0.0324, 1.4011, 0.2286, -0.0178, 1.3816), 'upper_arm.L': (0.2286, -0.0178, 1.3816, 0.3259, 0.0016, 1.1384), 'forearm.L': (0.3259, 0.0016, 1.1384, 0.3892, -0.0714, 0.9195), 'hand.L': (0.3892, -0.0714, 0.9195, 0.397, -0.12, 0.7395), 'thigh.L': (0.0973, -0.0422, 0.7784, 0.1946, -0.0227, 0.4573), 'shin.L': (0.1946, -0.0227, 0.4573, 0.2092, 0.0065, 0.1168), 'foot.L': (0.2092, 0.0065, 0.1168, 0.253, -0.2173, 0.0), 'shoulder.R': (-0.0486, -0.0324, 1.4011, -0.2286, -0.0178, 1.3816), 'upper_arm.R': (-0.2286, -0.0178, 1.3816, -0.3259, 0.0016, 1.1384), 'forearm.R': (-0.3259, 0.0016, 1.1384, -0.3892, -0.0714, 0.9195), 'hand.R': (-0.3892, -0.0714, 0.9195, -0.397, -0.12, 0.7395), 'thigh.R': (-0.0973, -0.0422, 0.7784, -0.1946, -0.0227, 0.4573), 'shin.R': (-0.1946, -0.0227, 0.4573, -0.2092, 0.0065, 0.1168), 'foot.R': (-0.2092, 0.0065, 0.1168, -0.253, -0.2173, 0.0)}
T=[[0.0, 0.0746, 0.8757], [0.0, 0.1086, 0.8173], [0.0, 0.1232, 0.7589], [0.0, 0.1232, 0.7005], [0.0, 0.1135, 0.6422]]
for i in range(4):J[f'tail.{i}']=(*T[i],*T[i+1])
open('joints.txt','w').write(repr({n:J[n][:3] for n in J}))
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='/tmp/w/oldwolf.glb');rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];rig.name='BearSkinRig'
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
