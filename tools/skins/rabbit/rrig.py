# skeleton refit + bone heat on a voxel proxy of the tail-less body
import bpy,bmesh,numpy as np,time
t=time.time();z=np.load('body.npz')
J={'hips':(0,-.015,.870,0,-.015,.960),'spine':(0,-.015,.985,0,-.010,1.120),'chest':(0,-.010,1.120,0,.010,1.385),'neck':(0,.010,1.385,0,.005,1.470),'head':(0,.005,1.470,0,-.010,1.620),'jaw':(0,-.075,1.475,0,-.170,1.455),
 'ear.L':(.055,.005,1.640,.085,0,1.750),'ear.R':(-.055,.005,1.640,-.085,0,1.750)}
for q,s in(('L',1),('R',-1)):
    J['shoulder.'+q]=(s*.03,.010,1.375,s*.155,.025,1.338);J['upper_arm.'+q]=(s*.155,.025,1.338,s*.216,.036,1.105);J['forearm.'+q]=(s*.216,.036,1.105,s*.311,-.019,.905);J['hand.'+q]=(s*.311,-.019,.905,s*.332,-.045,.750)
J['thigh.L']=(.088,-.015,.862,.130,-.018,.520);J['shin.L']=(.130,-.018,.520,.178,-.020,.125);J['foot.L']=(.178,-.020,.125,.225,-.200,.02)
J['thigh.R']=(-.090,-.020,.862,-.135,-.034,.520);J['shin.R']=(-.135,-.034,.520,-.176,-.024,.125);J['foot.R']=(-.176,-.024,.125,-.220,-.200,.02)
# pom-pom: the joints lie on the game's own tail line, so the ball rides its first segment without being stretched
T=[[0,.110+.19*i,.8725-.1355*i] for i in range(5)]
for i in range(4):J[f'tail.{i}']=(*T[i],*T[i+1])
open('joints.txt','w').write(repr({n:J[n][:3] for n in J}))
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='/tmp/w/oldwolf.glb');rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];rig.name='RabbitSkinRig'
for o in list(bpy.data.objects):
    if o is not rig:bpy.data.objects.remove(o)
bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
assert set(b.name for b in rig.data.edit_bones)==set(J),set(b.name for b in rig.data.edit_bones)^set(J)
for b in rig.data.edit_bones:b.use_connect=False
for b in rig.data.edit_bones:b.head=J[b.name][:3];b.tail=J[b.name][3:]
bpy.ops.object.mode_set(mode='OBJECT')
me=bpy.data.meshes.new('px');me.from_pydata(z['P'].tolist(),[],z['I'].tolist());px=bpy.data.objects.new('proxy',me);bpy.context.collection.objects.link(px)
m=px.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=.008;bpy.context.view_layer.objects.active=px;bpy.ops.object.modifier_apply(modifier='r')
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
