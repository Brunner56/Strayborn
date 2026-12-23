# skeleton refit + bone heat on a voxel proxy of the tail-less body
import bpy,bmesh,numpy as np,time
t=time.time();z=np.load('body.npz')
SP=np.array([(0,-.062,.935),(0,-.015,.90),(0,.06,.80),(-.018,.125,.665),(-.045,.175,.51),(-.07,.20,.33)])
from scipy.interpolate import CubicSpline
kn=np.r_[0,np.cumsum(np.linalg.norm(np.diff(SP,axis=0),axis=1))];kn/=kn[-1];cs=CubicSpline(kn,SP);tk=[.08,.31,.54,.77,1.];T=[tuple(cs(q)) for q in tk]
np.savez('spine.npz',X=cs(np.linspace(0,1,161)),tk=np.array(tk),T=np.array(T))
J={'hips':(0,-.15,.85,0,-.15,.955),'spine':(0,-.15,.985,0,-.155,1.15),'chest':(0,-.155,1.15,-.01,-.13,1.42),'neck':(-.01,-.13,1.42,-.025,-.12,1.54),'head':(-.025,-.12,1.54,-.025,-.122,1.59),
'ear.L':(.055,-.17,1.74,.065,-.18,1.79),'ear.R':(-.115,-.17,1.74,-.125,-.18,1.79),'jaw':(-.035,-.14,1.565,-.04,-.19,1.56),
'shoulder.L':(.03,-.13,1.42,.17,-.085,1.41),'upper_arm.L':(.17,-.085,1.41,.262,-.075,1.175),'forearm.L':(.262,-.075,1.175,.32,-.165,1.02),'hand.L':(.32,-.165,1.02,.335,-.20,.87),
'shoulder.R':(-.05,-.13,1.42,-.20,-.085,1.41),'upper_arm.R':(-.20,-.085,1.41,-.297,-.075,1.175),'forearm.R':(-.297,-.075,1.175,-.355,-.16,1.02),'hand.R':(-.355,-.16,1.02,-.37,-.195,.87),
'thigh.L':(.105,-.165,.83,.175,-.155,.50),'shin.L':(.175,-.155,.50,.215,-.115,.12),'foot.L':(.215,-.115,.12,.29,-.34,.0),
'thigh.R':(-.095,-.165,.83,-.165,-.14,.50),'shin.R':(-.165,-.14,.50,-.21,-.085,.12),'foot.R':(-.21,-.085,.12,-.275,-.32,.0)}
for i in range(4):J[f'tail.{i}']=(*T[i],*T[i+1])
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='/tmp/w/oldwolf.glb');rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];rig.name='WolfSkinRig'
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
