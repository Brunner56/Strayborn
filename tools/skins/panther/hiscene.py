# the full source model as a blend, for renders and baking
import bpy,numpy as np,time
from wcfg import to
z=np.load('raw.npz');P,U,I=z['P'],z['U'],z['I'];np.save('raw_y.npy',np.array([P[:,1].min(),P[:,1].max()]));V=to(P)
bpy.ops.wm.read_factory_settings(use_empty=True)
q=np.round(V*2e5).astype('i8')+(1<<20);k=q[:,0]*(1<<42)+q[:,1]*(1<<21)+q[:,2];_,f,inv=np.unique(k,return_index=True,return_inverse=True);J=inv.ravel()[I]
g=(J[:,0]!=J[:,1])&(J[:,1]!=J[:,2])&(J[:,0]!=J[:,2]);J=J[g];I=I[g];V=V[f];print('weld',len(V),len(J))
K=np.load('links.npz');lu=np.random.default_rng(1).random((len(K['V']),2))*2e-3   # the added chain links, coloured from a patch of the sculpt's own chain
from scipy.spatial import cKDTree
j=cKDTree(V).query([.223,-.072,.602])[1];u0=U[np.nonzero(inv.ravel()==j)[0][0]];J=np.r_[J,K['F']+len(V)];I=np.r_[I,K['F']+len(U)];U=np.r_[U,u0+lu];V=np.r_[V,K['V']]
me=bpy.data.meshes.new('hi');me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype('f4').ravel());me.loops.add(J.size);me.loops.foreach_set('vertex_index',J.astype('i4').ravel());me.polygons.add(len(J));me.polygons.foreach_set('loop_start',np.arange(0,J.size,3,dtype='i4'))
uv=me.uv_layers.new(name='UVMap');d=U[I].reshape(-1,2).astype('f4').copy();d[:,1]=1-d[:,1];uv.data.foreach_set('uv',d.ravel());me.update(calc_edges=True);me.shade_smooth()
o=bpy.data.objects.new('hi',me);bpy.context.scene.collection.objects.link(o)
mt=bpy.data.materials.new('hi');mt.use_nodes=True;nt=mt.node_tree;bs=nt.nodes['Principled BSDF']
def tx(n):
    im=bpy.data.images.load(f'/tmp/w/hi_{n}.png');im.colorspace_settings.name='sRGB' if n=='basecolor' else 'Non-Color';x=nt.nodes.new('ShaderNodeTexImage');x.image=im;x.name=n;return x
nt.links.new(tx('basecolor').outputs[0],bs.inputs['Base Color']);r=tx('rm');s=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(r.outputs[0],s.inputs[0]);nt.links.new(s.outputs[1],bs.inputs['Roughness']);nt.links.new(s.outputs[2],bs.inputs['Metallic'])
nm=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(tx('normal').outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],bs.inputs['Normal']);me.materials.append(mt)
bpy.ops.wm.save_as_mainfile(filepath='/tmp/w/hi.blend')
