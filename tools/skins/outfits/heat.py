# heat.py dir : bone heat for the whole generated body (head and hands still on) against the game skin's own skeleton
import sys;sys.path.insert(0,'/tmp/sk')
import bpy,bmesh,numpy as np,time
from cfg import CFG
D=sys.argv[1];c=CFG[D];t0=time.time();z=np.load(D+'/cut.npz');P=z['full'];I=z['fullI'];X=np.stack([P[:,0],-P[:,2],P[:,1]],1)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f'/home/user/Strayborn/src/models/{c["animal"]}_punk/body.glb');rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for o in list(bpy.data.objects):
  if o is not rig:bpy.data.objects.remove(o,do_unlink=True)
rig.matrix_world.identity()
print({b.name:[round(v,2) for v in b.head_local] for b in rig.data.bones if b.name in('hips','hand.L','head')})
# the importer guesses bone tails: point every bone at the joint after it
CH={'hips':'spine','spine':'chest','chest':'neck','neck':'head','thigh':'shin','shin':'foot','shoulder':'upper_arm','upper_arm':'forearm','forearm':'hand'}
bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT');E=rig.data.edit_bones
for b in E:b.use_connect=False
for b in E:
  k,_,s=b.name.partition('.')
  if k in CH and not k=='tail':b.tail=E[CH[k]+('.'+s if s else '')].head
  elif k=='head':b.tail=(b.head[0],b.head[1],b.head[2]+.12)
  elif k=='hand':a=E['forearm.'+s].head;b.tail=[b.head[i]+(b.head[i]-a[i])*1.0 for i in range(3)]
  elif k=='foot':b.tail=(b.head[0]*1.25,b.head[1]-.2,.02)
bpy.ops.object.mode_set(mode='OBJECT')
me=bpy.data.meshes.new('px');me.from_pydata(X.tolist(),[],I.tolist());px=bpy.data.objects.new('proxy',me);bpy.context.collection.objects.link(px);m=px.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=.011;bpy.context.view_layer.objects.active=px;bpy.ops.object.modifier_apply(modifier='r')
bm=bmesh.new();bm.from_mesh(px.data);seen=set();best=[]
for v in bm.verts:
  if v in seen:continue
  st=[v];seen.add(v);q=[]
  while st:
    w=st.pop();q.append(w)
    for e in w.link_edges:
      o=e.other_vert(w)
      if o not in seen:seen.add(o);st.append(o)
  if len(q)>len(best):best=q
b=set(best);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in b],context='VERTS');bm.to_mesh(px.data);bm.free()
px.scale=(10,)*3;rig.scale=(10,)*3;bpy.ops.object.select_all(action='DESELECT');px.select_set(True);rig.select_set(True);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
for b in rig.data.bones:b.use_deform=not(b.name=='jaw' or b.name[:3]=='ear' or b.name[:4]=='tail')
bpy.context.view_layer.objects.active=rig;bpy.ops.object.parent_set(type='ARMATURE_AUTO')
G=[g.name for g in px.vertex_groups];W=np.zeros((len(px.data.vertices),len(G)),'f4')
for v in px.data.vertices:
  for g in v.groups:W[v.index,g.group]=g.weight
Q=np.empty(len(W)*3,'f4');px.data.vertices.foreach_get('co',Q);Q=Q.reshape(-1,3)/10;np.savez(D+'/heat.npz',W=W,G=np.array(G),Q=np.stack([Q[:,0],Q[:,2],-Q[:,1]],1));print(D,'unweighted',(W.sum(1)<.01).sum(),'of',len(W),round(time.time()-t0))
