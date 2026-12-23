import bpy,numpy as np,time,sys
t0=time.time();log=lambda *a:print(*a,round(time.time()-t0),flush=True)
bpy.ops.wm.open_mainfile(filepath='/tmp/w/lowuv.blend');low=bpy.data.objects['low'];S=bpy.context.scene
P=np.load('heat2b.npz')['P'];low.data.vertices.foreach_set('co',P.ravel());low.data.update();low.data.shade_smooth()

with bpy.data.libraries.load('/tmp/w/hi.blend') as (a_,b_):b_.meshes=['hi']
me=b_.meshes[0];hi=bpy.data.objects.new('hi',me);S.collection.objects.link(hi);me.materials.clear();log('hi mesh')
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
part=sys.argv[1]
if part=='c':
  for n,cs in(('basecolor','sRGB'),('rm','Non-Color')):
    nt.links.new(T[n].outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],out.inputs[0]);bake(n,'EMIT',4096,2,cs)
if part=='n':
    nt.links.new(bs.outputs[0],out.inputs[0]);bake('normal','NORMAL',4096,2,'Non-Color')
if part=='a':
    hi.hide_render=True;b.use_selected_to_active=False
    W=S.world or bpy.data.worlds.new('w');S.world=W;W.light_settings.distance=.06
    bake('ao','AO',2048,12,'Non-Color')
