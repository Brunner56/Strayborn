import bpy,numpy as np,time
from mathutils import Vector
from mathutils.kdtree import KDTree
t=time.time()
bpy.ops.wm.open_mainfile(filepath='/tmp/w/low.blend')
low=bpy.data.objects['low'];me=low.data;n=len(me.vertices);P=np.empty(n*3,'f4');me.vertices.foreach_get('co',P);P=P.reshape(-1,3);P[:,0]-=.02;me.vertices.foreach_set('co',P.ravel());me.update()
before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath='/home/user/Strayborn/src/models/fox_punk/body.glb')
rig=bpy.data.objects['FoxSkinRig'];bpy.data.objects.remove(bpy.data.objects['skin'])
for o in list(bpy.data.objects):
    if o not in(low,rig):bpy.data.objects.remove(o)
bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
T=[(0,-.02,.86),(-.06,.10,.75),(-.15,.18,.61),(-.215,.215,.49),(-.285,.22,.36)]
eb=rig.data.edit_bones
for i in range(4):b=eb[f'tail.{i}'];b.head=T[i];b.tail=T[i+1]
bpy.ops.object.mode_set(mode='OBJECT')
# proxy: voxel remesh
pm=low.data.copy();px=bpy.data.objects.new('proxy',pm);bpy.context.collection.objects.link(px)
m=px.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=float(__import__('sys').argv[1])
bpy.context.view_layer.objects.active=px;bpy.ops.object.modifier_apply(modifier='r')

import bmesh
bm=bmesh.new();bm.from_mesh(px.data);seen=set();best=[]
bm.verts.ensure_lookup_table()
for v in bm.verts:
    if v in seen:continue
    st=[v];seen.add(v);c=[]
    while st:
        w=st.pop();c.append(w)
        for e in w.link_edges:
            q=e.other_vert(w)
            if q not in seen:seen.add(q);st.append(q)
    print('comp',len(c))
    if len(c)>len(best):best=c
b=set(best);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in b],context='VERTS');bm.to_mesh(px.data);bm.free()
px.scale=(10,)*3;rig.scale=(10,)*3
bpy.ops.object.select_all(action='DESELECT');px.select_set(True);rig.select_set(True);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
print('proxy',len(px.data.vertices),time.time()-t)
bpy.ops.object.select_all(action='DESELECT');px.select_set(True);rig.select_set(True);bpy.context.view_layer.objects.active=rig
for b in rig.data.bones:b.use_deform=not(b.name=='jaw' or b.name.startswith('ear') or b.name.startswith('tail'))
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
G=[g.name for g in px.vertex_groups];W=np.zeros((len(px.data.vertices),len(G)),'f4')
for v in px.data.vertices:
    for g in v.groups:W[v.index,g.group]=g.weight
s=W.sum(1);print(G,'unweighted',(s<.01).sum(),time.time()-t)
Q=np.empty(len(W)*3,'f4');px.data.vertices.foreach_get('co',Q);Q=Q.reshape(-1,3)/10
np.savez('heat.npz',W=W,G=np.array(G),Q=Q,P=P)
rig.select_set(True);rig.scale=(.1,)*3;bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig;px.parent=None;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
for b in rig.data.bones:b.use_deform=True
bpy.data.objects.remove(px)
bpy.ops.wm.save_as_mainfile(filepath='/tmp/w/rig.blend')
