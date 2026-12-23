import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='/tmp/w/lowuv.blend');low=bpy.data.objects['low'];S=bpy.context.scene
P=np.load('heat2b.npz')['P'];low.data.vertices.foreach_set('co',P.ravel())
lm=bpy.data.materials.new('low');lm.use_nodes=True;low.data.materials.clear();low.data.materials.append(lm);nt=lm.node_tree
im=bpy.data.images.new('p',4096,4096,alpha=False,float_buffer=True);im.colorspace_settings.name='Non-Color';tn=nt.nodes.new('ShaderNodeTexImage');tn.image=im
g=nt.nodes.new('ShaderNodeNewGeometry');a=nt.nodes.new('ShaderNodeVectorMath');a.inputs[1].default_value=(1,1,1);em=nt.nodes.new('ShaderNodeEmission');nt.links.new(g.outputs['Position'],a.inputs[0]);nt.links.new(a.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],nt.nodes['Material Output'].inputs[0]);nt.nodes.active=tn
S.render.engine='CYCLES';S.cycles.samples=1;S.render.bake.margin=8;bpy.ops.object.select_all(action='DESELECT');low.select_set(True);bpy.context.view_layer.objects.active=low
bpy.ops.object.bake(type='EMIT');b=np.empty(4096*4096*4,'f4');im.pixels.foreach_get(b);b=b.reshape(4096,4096,4)[::-1,:,:3]-1;np.save('pos.npy',b.astype('f2'))
