import bpy,numpy as np,time,math
from mathutils import Matrix
t=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
P=np.fromfile('lo_p.f32','f4').reshape(-1,3);I=np.fromfile('lo_i.u32','u4').reshape(-1,3)
u,inv=np.unique(I,return_inverse=True);P=P[u];I=inv.reshape(-1,3)
# gltf y-up -> blender: (x,-z,y); then turn to face -Y and scale to 1.7 m
B=np.stack([P[:,0],-P[:,2],P[:,1]],1);S=1.7/(B[:,2].max()-B[:,2].min());B=np.stack([B[:,1],-B[:,0],B[:,2]],1)*S
B[:,2]-=B[:,2].min();np.save('S.npy',np.array([S]))
print('bounds',B.min(0),B.max(0),len(B),len(I))
me=bpy.data.meshes.new('low');me.from_pydata(B.tolist(),[],I.tolist());me.validate();o=bpy.data.objects.new('low',me);bpy.context.collection.objects.link(o)
me.shade_smooth()
bpy.context.view_layer.objects.active=o;o.select_set(True)
import bmesh
bm=bmesh.new();bm.from_mesh(me);nm=sum(1 for e in bm.edges if not e.is_manifold);seen=set();c=[]
for v in bm.verts:
    if v in seen:continue
    st=[v];seen.add(v);n=0
    while st:
        w=st.pop();n+=1
        for e in w.link_edges:
            q=e.other_vert(w)
            if q not in seen:seen.add(q);st.append(q)
    c.append(n)
print('nonmanifold',nm,'components',len(c),sorted(c)[-12:]);bm.free()
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.0008,area_weight=.3)
bpy.ops.object.mode_set(mode='OBJECT')
uv=np.empty(len(me.loops)*2,'f4');me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,3,2)
a=uv[:,1]-uv[:,0];b=uv[:,2]-uv[:,0];print('uv use',abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]).sum()/2,time.time()-t)
bpy.ops.wm.save_as_mainfile(filepath='/tmp/w/low.blend')
