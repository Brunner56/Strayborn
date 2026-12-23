import bpy,numpy as np,time,sys
t0=time.time();log=lambda *a:print(*a,round(time.time()-t0),flush=True)
bpy.ops.wm.open_mainfile(filepath='/tmp/w/lowuv.blend');low=bpy.data.objects['low'];S=bpy.context.scene
P=np.load('heat2.npz')['P'];low.data.vertices.foreach_set('co',P.ravel());low.data.update();low.data.shade_smooth()
z=np.load('hi.npz');HP,U,I=z['P'],z['U'],z['I']
q=np.round(HP*2e5).astype('i8');k=q[:,0]*(1<<42)+q[:,1]*(1<<21)+q[:,2];_,f,inv=np.unique(k,return_index=True,return_inverse=True);J=inv.ravel()[I]
g=(J[:,0]!=J[:,1])&(J[:,1]!=J[:,2])&(J[:,0]!=J[:,2]);J=J[g];I=I[g];V=HP[f];log('weld',len(V),len(J))
me=bpy.data.meshes.new('hi');me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype('f4').ravel());me.loops.add(J.size);me.loops.foreach_set('vertex_index',J.astype('i4').ravel());me.polygons.add(len(J));me.polygons.foreach_set('loop_start',np.arange(0,J.size,3,dtype='i4'));
uv=me.uv_layers.new(name='UVMap');uvd=U[I].reshape(-1,2).astype('f4').copy();uvd[:,1]=1-uvd[:,1];uv.data.foreach_set('uv',uvd.ravel());me.update(calc_edges=True);me.shade_smooth()
hi=bpy.data.objects.new('hi',me);S.collection.objects.link(hi);log('hi mesh')
mt=bpy.data.materials.new('hi');mt.use_nodes=True;nt=mt.node_tree;bs=nt.nodes['Principled BSDF'];out=nt.nodes['Material Output'];em=nt.nodes.new('ShaderNodeEmission')
T={}
for n in('basecolor','rm','normal'):
    im=bpy.data.images.load(f'/tmp/w/hi_{n}.png');im.colorspace_settings.name='sRGB' if n=='basecolor' else 'Non-Color';x=nt.nodes.new('ShaderNodeTexImage');x.image=im;x.interpolation='Linear';T[n]=x
nm=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(T['normal'].outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],bs.inputs['Normal'])
me.materials.append(mt)
lm=bpy.data.materials.new('low');lm.use_nodes=True;low.data.materials.clear();low.data.materials.append(lm);tn=lm.node_tree.nodes.new('ShaderNodeTexImage');lm.node_tree.nodes.active=tn
S.render.engine='CYCLES';S.cycles.device='CPU';b=S.render.bake
b.use_selected_to_active=True;b.cage_extrusion=.0035;b.max_ray_distance=.008;b.margin=6;b.margin_type='EXTEND'
bpy.ops.object.select_all(action='DESELECT');hi.select_set(True);low.select_set(True);bpy.context.view_layer.objects.active=low
def bake(name,kind,size,spp,cs):
    im=bpy.data.images.new('b_'+name,size,size,alpha=False,float_buffer=False);im.colorspace_settings.name=cs;tn.image=im;S.cycles.samples=spp
    bpy.ops.object.bake(type=kind);im.filepath_raw=f'/tmp/w/b_{name}.png';im.file_format='PNG';im.save();log('baked',name)
for n,cs in(('basecolor','sRGB'),('rm','Non-Color')):
    nt.links.new(T[n].outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],out.inputs[0]);bake(n,'EMIT',4096,2,cs)
nt.links.new(bs.outputs[0],out.inputs[0]);bake('normal','NORMAL',4096,2,'Non-Color')
W=S.world or bpy.data.worlds.new('w');S.world=W;W.light_settings.distance=.06
bake('ao','AO',2048,12,'Non-Color')
