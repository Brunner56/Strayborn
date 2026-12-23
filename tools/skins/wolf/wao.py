import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='/tmp/w/lowuv.blend');low=bpy.data.objects['low'];S=bpy.context.scene
for o in list(bpy.data.objects):
    if o is not low:bpy.data.objects.remove(o)
lm=bpy.data.materials.new('low');lm.use_nodes=True;low.data.materials.clear();low.data.materials.append(lm);nt=lm.node_tree
im=bpy.data.images.new('ao',2048,2048,alpha=False);im.colorspace_settings.name='Non-Color';tn=nt.nodes.new('ShaderNodeTexImage');tn.image=im
ao=nt.nodes.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.06;ao.samples=12;em=nt.nodes.new('ShaderNodeEmission');nt.links.new(ao.outputs['AO'],em.inputs[0]);nt.links.new(em.outputs[0],nt.nodes['Material Output'].inputs[0]);nt.nodes.active=tn
S.render.engine='CYCLES';S.cycles.samples=4;S.render.bake.margin=4;bpy.ops.object.select_all(action='DESELECT');low.select_set(True);bpy.context.view_layer.objects.active=low
bpy.ops.object.bake(type='EMIT');im.filepath_raw='/tmp/w/b_ao.png';im.file_format='PNG';im.save()
