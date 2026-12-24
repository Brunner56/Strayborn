# free the sleeves: a thin curved blade that follows the crease between sleeve and jacket is subtracted from the sculpt, up to the armpit.
# body0.npz -> body.npz (side: 1 sleeve, -1 jacket, 0 neither; lin: the new lining's points; pit: ends of the armpit edge)
import bpy,numpy as np
from scipy.interpolate import RBFInterpolator
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import connected_components as cc
from scipy.spatial import cKDTree
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from matplotlib.path import Path
b=np.load('body0.npz');P=b['P'].astype(float);I=b['I'].astype(int);top=1.33;TH=.0011
CR=eval(open('cr.txt').read());bpy.ops.wm.read_factory_settings(use_empty=True)
def ob(n,P,I):
    m=bpy.data.meshes.new(n);m.from_pydata(P.tolist(),[],np.asarray(I).tolist());o=bpy.data.objects.new(n,m);bpy.context.scene.collection.objects.link(o);return o
body=ob('b',P,I);SF={};EDGE=[]
for q,L in CR.items():
    L=np.array([l for l in L if l[2]<top+.013]);f=L[L[:,1]<.042];k=L[L[:,1]>=.042];f=f[np.argsort(f[:,2])];k=k[np.argsort(k[:,2])]
    L=np.r_[L,[[.221,.005,1.165],[.2205,.005,1.185],[.2105,.074,1.175],[.219,.045,1.15],[.216,.075,1.15]] if q>0 else [[.2135,.0,1.18],[.2135,.015,1.18],[.2094,.0,1.20],[.2060,-.004,1.21],[.2075,.045,1.18],[.2065,.045,1.2],[.2085,.05,1.15]]]
    sf=RBFInterpolator(L[:,1:],L[:,0],kernel='thin_plate_spline',smoothing=2e-6);SF[q]=sf
    zz=np.arange(1.205,top+1e-6,.004);o=.006
    F=np.c_[np.interp(zz,f[:,2],f[:,1])-o,zz];K=np.c_[np.interp(zz,k[:,2],k[:,1])+o,zz]
    if q<0:F[:,0]-=np.clip((1.235-zz)/.02,0,1)*.010
    for A_ in(F,K):
        for _ in range(4):A_[1:-1,0]=(A_[:-2,0]+A_[2:,0]+2*A_[1:-1,0])/4
    m0,m1=F[0,0],K[0,0];bot=[(m0-.006,1.19),(m0+.002,1.165),(m0+.02,1.145),(m1-.0,1.145),(m1+.016,1.165),(m1+.016,1.19)]
    ny=int((K[-1,0]-F[-1,0])/.004);tp=np.c_[np.linspace(K[-1,0],F[-1,0],ny)[1:-1],np.full(ny-2,top)];tp[:,1]+=.006*np.sin(np.linspace(0,np.pi,ny)[1:-1])
    poly=np.r_[F[::-1],bot,K,tp];seg=[]
    for a,c in zip(poly,np.roll(poly,-1,0)):
        m=max(1,int(np.linalg.norm(c-a)/.004));seg+=[a+(c-a)*t for t in np.arange(m)/m]
    poly=np.array(seg);g=np.stack(np.meshgrid(np.arange(-.12,.17,.004),np.arange(1.15,1.345,.004)),-1).reshape(-1,2);g=g[Path(poly).contains_points(g)&(cKDTree(poly).query(g)[0]>.0025)];n=len(poly)
    R=delaunay_2d_cdt([Vector(p) for p in np.r_[poly,g]],[(i,(i+1)%n) for i in range(n)],[],1,1e-9);U=np.array([list(v) for v in R[0]]);T=np.array([list(t) for t in R[2]]);assert len(U)==n+len(g)
    a=(U[T[:,1]]-U[T[:,0]]);c=(U[T[:,2]]-U[T[:,0]]);T[a[:,0]*c[:,1]-a[:,1]*c[:,0]<0]=T[a[:,0]*c[:,1]-a[:,1]*c[:,0]<0][:,::-1]
    x=sf(U);N=len(U);w=TH*np.ones(N);V=np.r_[np.c_[x+w,U],np.c_[x-w,U]]   # +x face: normal +x = y cross z, so T as it stands
    rim=[(i,(i+1)%n) for i in range(n)];s=np.array([[a_+N,c_+N,c_] for a_,c_ in rim]+[[a_+N,c_,a_] for a_,c_ in rim]);sg=sum((poly[i,0]*poly[(i+1)%n,1]-poly[(i+1)%n,0]*poly[i,1]) for i in range(n))
    if sg<0:s=s[:,::-1]
    J=np.r_[T,T[:,::-1]+N,s];V[:,0]*=q
    if q<0:J=J[:,::-1]
    o_=ob('k%d'%q,V,J);vol=np.einsum('ij,ij->i',V[J[:,0]],np.cross(V[J[:,1]],V[J[:,2]])).sum()/6;print('blade',q,len(V),'volume',vol)
    md=body.modifiers.new('c%d'%q,'BOOLEAN');md.operation='DIFFERENCE';md.solver='EXACT';md.object=o_
    EDGE+=[(q*float(sf([p])[0]),*p) for p in(F[-1],K[-1])]
e=body.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();e.calc_loop_triangles();Q=np.empty(len(e.vertices)*3,'f4');e.vertices.foreach_get('co',Q);Q=Q.reshape(-1,3);J=np.empty(len(e.loop_triangles)*3,'i4');e.loop_triangles.foreach_get('vertices',J);J=J.reshape(-1,3)
n=len(Q);d,k=cKDTree(P).query(Q);C=b['C'].astype(float)[k];rim=b['rim'][k];new=d>1e-5
lin=np.zeros(n,bool);
for q,sf in SF.items():
    s=np.nonzero(new&(Q[:,0]*q>.17)&(Q[:,0]*q<.26)&(Q[:,1]>-.13)&(Q[:,1]<.17)&(Q[:,2]>1.14)&(Q[:,2]<top+.02))[0];lin[s]=np.abs(np.abs(Q[s,0]*q-sf(Q[s,1:]))-TH)<2e-4
E=np.concatenate([J[:,[0,1]],J[:,[1,2]],J[:,[2,0]]]);u,c=np.unique(np.sort(E,1),axis=0,return_counts=True);op=Q[u[c==1]].mean(1);print('verts',len(P),'->',n,'faces',len(J),'lining',lin.sum(),'open',(c==1).sum(),'nonman',(c>2).sum(),op[:10].round(3).tolist())
_,l=cc(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)),False);bc=np.bincount(l);print('pieces',np.sort(bc)[::-1][:12]);keep=bc[l]>60
side=np.zeros(n,'i1');low=(Q[:,2]<top-.012)&(Q[:,2]>.6);ee=E[low[E].all(1)];_,l=cc(coo_matrix((np.ones(len(ee)),(ee[:,0],ee[:,1])),shape=(n,n)),False)
for c in np.unique(l[low]):
    m=(l==c)&low
    if m.sum()<30:continue
    side[m]=1 if np.abs(Q[m,0]).min()>.15 and np.ptp(Q[m,2])>.2 else -1
    if m.sum()>300:print('part',m.sum(),Q[m].min(0).round(3),Q[m].max(0).round(3),'side',side[m][0])
mp=np.cumsum(keep)-1;J=mp[J[keep[J].all(1)]];np.savez('body.npz',P=Q[keep],I=J.astype('i4'),n0=keep.sum(),C=C[keep],rim=rim[keep],side=side[keep],lin=mp[np.nonzero(lin&keep)[0]],pit=np.array(EDGE));print('saved',keep.sum(),len(J))
