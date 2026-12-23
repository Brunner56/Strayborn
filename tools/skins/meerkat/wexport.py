import bpy,numpy as np,sys
from PIL import Image
OUT=sys.argv[1]
bc,rm,nm=[Image.open(f'c_{n}.png').convert('RGB') for n in('basecolor','rm','normal')]
import os
if os.path.exists('f_basecolor.png'):bc=Image.open('f_basecolor.png').convert('RGB')
if os.path.exists('f_rm.png'):rm=Image.open('f_rm.png').convert('RGB')
elif 0:
    ao=Image.open('b_ao.png').convert('L').resize((4096,4096),3);r=list(rm.split());r[0]=ao;rm=Image.merge('RGB',r)
for n,i,q in(('basecolor',bc,91),('rm',rm,88),('normal',nm,90)):i.save(f'x_{n}.jpg',quality=q,subsampling=0)
bpy.ops.wm.open_mainfile(filepath='/tmp/w/lowuv.blend');low=bpy.data.objects['low'];P=np.load('heat2.npz')['P'];low.data.vertices.foreach_set('co',P.ravel())
with bpy.data.libraries.load('/tmp/w/rig.blend') as (a,b):b.objects=['MeerSkinRig']
rig=b.objects[0];bpy.context.scene.collection.objects.link(rig)
low.name='skin';low.data.name='skin';low.data.shade_smooth();low.data.update()
for a in list(low.data.color_attributes):low.data.color_attributes.remove(a)
z=np.load('wts2.npz');F=z['F'];low.vertex_groups.clear()
for i,nmn in enumerate(z['names']):
    g=low.vertex_groups.new(name=str(nmn));q=(F[:,i]*255).round().astype(int);o=np.argsort(q);u,s=np.unique(q[o],return_index=True)
    for v,ix in zip(u,np.split(o,s[1:])):
        if v:g.add(ix.tolist(),v/255,'REPLACE')
for m in list(low.modifiers):low.modifiers.remove(m)
low.parent=rig;m=low.modifiers.new('a','ARMATURE');m.object=rig
mt=bpy.data.materials.new('meerkat');mt.use_nodes=True;nt=mt.node_tree;bs=nt.nodes['Principled BSDF']
def tx(n,cs):
    im=bpy.data.images.load(f'/tmp/w/x_{n}.jpg');im.colorspace_settings.name=cs;x=nt.nodes.new('ShaderNodeTexImage');x.image=im;return x
b=tx('basecolor','sRGB');nt.links.new(b.outputs[0],bs.inputs['Base Color']);r=tx('rm','Non-Color');sp=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(r.outputs[0],sp.inputs[0]);nt.links.new(sp.outputs[1],bs.inputs['Roughness']);nt.links.new(sp.outputs[2],bs.inputs['Metallic'])
n=tx('normal','Non-Color');k=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(n.outputs[0],k.inputs['Color']);nt.links.new(k.outputs[0],bs.inputs['Normal'])
low.data.materials.clear();low.data.materials.append(mt)
bpy.ops.object.select_all(action='DESELECT');low.select_set(True);rig.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',use_selection=True,export_image_format='AUTO',export_animations=False,export_skins=True,export_yup=True,export_all_influences=False)
