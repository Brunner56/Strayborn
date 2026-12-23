# vv.py npz out W cols cams : vertex-colour render
import bpy,sys,numpy as np
z=np.load(sys.argv[1]);P,I,C=z['P'],z['I'],z['C']
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('m');me.from_pydata(P.tolist(),[],I.tolist());me.shade_smooth();o=bpy.data.objects.new('m',me);bpy.context.scene.collection.objects.link(o)
a=me.color_attributes.new('Col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[(C[:len(P)]/255.)**2.2,np.ones(len(P))].astype('f4').ravel())
mt=bpy.data.materials.new('m');mt.use_nodes=True;nt=mt.node_tree;x=nt.nodes.new('ShaderNodeVertexColor');x.layer_name='Col';nt.links.new(x.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']);nt.nodes['Principled BSDF'].inputs['Roughness'].default_value=.6;me.materials.append(mt)
import os;f='/tmp/w/_vv%d.blend'%os.getpid();bpy.ops.wm.save_as_mainfile(filepath=f)
os.system(f'v/bin/python rend.py {f} {" ".join(repr(a) for a in sys.argv[2:])} >/dev/null 2>&1');os.remove(f)
