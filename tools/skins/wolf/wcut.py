# cut the sculpted tail off the body (it is one mesh with the trousers) and close the seat behind it
import bpy,bmesh,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
z=np.load('low.npz');P,I,C=z['P'],z['I'],z['C'].astype(float);n=len(P)
SP=np.array([(0,-.05,.93),(0,.02,.86),(0,.10,.76),(-.03,.16,.60),(-.07,.23,.46),(-.10,.26,.34)])
best=np.full(n,9.)
for a,b in zip(SP[:-1],SP[1:]):
    v=b-a;t=np.clip((P-a)@v/(v@v),0,1);best=np.minimum(best,np.linalg.norm(P-a-t[:,None]*v,axis=1))
sat=(C.max(1)-C.min(1))/np.maximum(C.max(1),1)
wall=np.interp(P[:,2],[.80,.85,.90,1.0],[-.062,-.052,-.030,-.026])   # back of the trousers, just clear of it
cand=(P[:,1]>wall)&(best<.24)&(P[:,2]<1.0)&(P[:,2]>.25)&~((P[:,2]<.36)&(np.abs(P[:,0])>.13)&(P[:,1]<.04))
E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);m=cand[E].all(1);A=coo_matrix((np.ones(m.sum()),(E[m,0],E[m,1])),shape=(n,n))
_,L=connected_components(A,directed=False);main=np.bincount(L[cand&(P[:,1]>.05)]).argmax();tail=L==main
gold=(C[:,0]-C[:,2]>22)&(sat>.3)
# loose tufts floating round it: whole pieces that are grey and near
_,G=connected_components(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)),directed=False)
cnt=np.bincount(G);near=np.bincount(G,(best<.27)&(P[:,1]>-.09)&(P[:,2]<1.02))/cnt;gd=np.bincount(G,gold)/cnt;loose=(near>.9)&(gd<.3)&(cnt<20000);print('pieces',len(cnt),'big',np.sort(cnt)[-12:],'loose',loose.sum(),cnt[loose].sum())
tail|=loose[G]
# fur stubs and creases left round the cut: take the seat back to clean cloth, then patch it in one piece
lum=C@[.3,.59,.11];brown=C[:,0]-C[:,2]>14
nb=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr();nrm=z['N']
box=(P[:,0]>-.12)&(P[:,0]<.14)&(P[:,1]>-.115)&(P[:,2]>.70)&(P[:,2]<.995)
stub=box&~brown&(lum>44)&(sat<.22)&(P[:,1]>-.10)&(best<.15)
u=(P[:,0]-.004)/.088;v=(P[:,2]-.905)/.083;stub|=box&(np.abs(u)**2.5+np.abs(v)**2.5<1)&(nrm[:,1]>0)&~(brown&(P[:,2]>.945))
g=tail|stub
for _ in range(2):g|=(nb@g.astype(float)>0)&box&~(brown&(P[:,2]>.945))
tail2=tail;tail=g
print('tail',tail.sum(),'gold in tail',(gold&tail).sum())
np.savez('tailsrc.npz',P=P[tail2],C=C[tail2])
keep=~tail[I].any(1)
# drop scraps the cut set loose
E3=np.concatenate([I[keep][:,[0,1]],I[keep][:,[1,2]]]);_,g=connected_components(coo_matrix((np.ones(len(E3)),(E3[:,0],E3[:,1])),shape=(n,n)),directed=False);c3=np.bincount(g);keep&=(c3[g]>400)[I].all(1);print('kept pieces',np.sort(c3)[-4:])
I2=I[keep];used=np.unique(I2);mp=np.full(n,-1);mp[used]=np.arange(len(used));P2=P[used];I2=mp[I2]
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('low');me.from_pydata(P2.tolist(),[],I2.tolist());bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table()
B=[e for e in bm.edges if e.is_boundary];bz=np.array([[*((e.verts[0].co+e.verts[1].co)/2)] for e in B]);print('boundary',len(B),bz.min(0),bz.max(0))
nf=len(bm.faces);nv=len(bm.verts)
r=bmesh.ops.holes_fill(bm,edges=B,sides=0);t=bmesh.ops.triangulate(bm,faces=r['faces'])
fs=[f for f in bm.faces if f.index>=nf or f in set(t['faces'])]
# even out the patch
for _ in range(4):
    es=[e for e in {e for f in fs if f.is_valid for e in f.edges} if e.calc_length()>.009 and not any(len(f.verts)!=3 for f in e.link_faces)]
    if not es:break
    s=bmesh.ops.subdivide_edges(bm,edges=es,cuts=1);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]);vs={v for v in bm.verts if v.index>=nv or v.index<0};fs=list({f for v in vs for f in v.link_faces}|{f for f in fs if f.is_valid})
bm.verts.index_update();new=[v for v in bm.verts if v.index>=nv];bmesh.ops.beautify_fill(bm,faces=[f for f in fs if f.is_valid],edges=list({e for f in fs if f.is_valid for e in f.edges if not e.is_boundary and any(v.index>=nv for v in e.verts)}))
for _ in range(30):bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if v.index>=nv],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
bm.to_mesh(me);print('patch verts',len(me.vertices)-nv,'still open',sum(e.is_boundary for e in bm.edges));bm.free()
N=len(me.vertices);Q=np.empty(N*3,'f4');me.vertices.foreach_get('co',Q);Q=Q.reshape(-1,3);J=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',J)
np.savez('body.npz',P=Q,I=J.reshape(-1,3),n0=nv,C=np.concatenate([C[used],np.tile([26,26,27],(N-nv,1))]))
