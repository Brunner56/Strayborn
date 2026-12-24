# the sculpt fuses each sleeve to the jacket's side as far down as the elbow, so a raised arm drags a web of jacket with it.
# Slit the join along its crease up to the armpit and line both sides of the slit.   body0.npz -> body.npz (side: 1 sleeve, -1 jacket, 0 neither; lin: the new lining's vertices)
import bpy,numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc,dijkstra
from scipy.spatial import Delaunay,cKDTree
from matplotlib.path import Path
b=np.load('body0.npz');P=b['P'].astype(float);I=b['I'].astype(int);C=b['C'].astype(float);rim=b['rim'].copy();top=1.268;n0=len(P)
# crease lines: |x|,y,z at front and back
CR={1: [(0.15, 0.0206, 1.222), (0.1456, 0.0608, 1.222), (0.1512, 0.0124, 1.2285), (0.1458, 0.0672, 1.2285), (0.1523, 0.0072, 1.235), (0.1464, 0.0731, 1.235), (0.1534, 0.0038, 1.2415), (0.1474, 0.0795, 1.2415), (0.1547, 0.0003, 1.248), (0.1481, 0.0849, 1.248), (0.1562, -0.0028, 1.2545), (0.1499, 0.0893, 1.2545), (0.1576, -0.0053, 1.261), (0.1525, 0.0922, 1.261), (0.159, -0.0073, 1.2675), (0.156, 0.0948, 1.2675)], -1: [(0.1489, 0.0142, 1.222), (0.1423, 0.0594, 1.222), (0.1487, 0.0113, 1.2285), (0.1432, 0.0659, 1.2285), (0.1474, 0.0108, 1.235), (0.144, 0.0715, 1.235), (0.1484, 0.0044, 1.2415), (0.1448, 0.0769, 1.2415), (0.1512, 0.0001, 1.248), (0.1451, 0.0841, 1.248), (0.1527, -0.0026, 1.2545), (0.1479, 0.0891, 1.2545), (0.1552, -0.0052, 1.261), (0.1501, 0.0922, 1.261), (0.1567, -0.008, 1.2675), (0.1547, 0.0957, 1.2675)]}
box_=lambda P,q:(P[:,2]>1.19)&(P[:,2]<top+.01)&(P[:,0]*q>.10)&(P[:,0]*q<.20)
def ring(cy):   # a thin bridge left between the two: cut it round and close both stumps
  global P,C,rim,I,sd
  n=len(cy);dup={v:len(P)+i for i,v in enumerate(cy)};P=np.r_[P,P[cy]];C=np.r_[C,C[cy]];rim=np.r_[rim,np.ones(n,rim.dtype)];sd=np.r_[sd,np.zeros(n)]
  he=[]
  for f in np.where(np.isin(I,cy).any(1))[0]:
    if sd[I[f]][np.abs(sd[I[f]]).argmax()]<0:I[f]=[dup.get(v,v) for v in I[f]]
  T=set(map(tuple,np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]).tolist()))
  for ids in(list(cy),[dup[v] for v in cy]):
    c=len(P);P=np.r_[P,P[ids].mean(0)[None]];C=np.r_[C,C[ids].mean(0)[None]];rim=np.r_[rim,[1]];sd=np.r_[sd,[0]]
    for a,d in zip(ids,ids[1:]+ids[:1]):
      if (a,d) in T:I=np.r_[I,[[d,a,c]]]
      elif (d,a) in T:I=np.r_[I,[[a,d,c]]]
def chk(I,w):
  E_=np.sort(np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]),1);u,c=np.unique(E_,axis=0,return_counts=True);d=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);_,c2=np.unique(d,axis=0,return_counts=True);print(w,'open',(c==1).sum(),'nonman',(c>2).sum(),'flip',(c2>1).sum());return u[c>2]
chk(I,'start')
LIN=[];EDGE=[]
for q,cr in CR.items():
  cr=np.array(cr);k=np.linalg.lstsq(np.c_[np.ones(len(cr)),cr[:,1:]],cr[:,0],rcond=None)[0]
  sd=P[:,0]*q-(k[0]+P[:,1:]@k[1:]);sd/=np.sqrt(1+k[1]**2+k[2]**2);nrm=np.array([q,-k[1],-k[2]])/np.sqrt(1+k[1]**2+k[2]**2)
  box=(np.abs(sd)<.05)&(P[:,2]>1.195)&(P[:,2]<top+.02)&(P[:,0]*q>.095)&(P[:,1]>-.0145)&(P[:,1]<.108)
  # the seam between arm and vest: the cheapest cut through the surface (short, along folds, where black fur meets white cloth)
  from scipy.sparse.csgraph import maximum_flow,breadth_first_order
  T=P[I];zc=(T[:,:,2].max(1)<top)&(T[:,:,2].min(1)>1.10)&(T[:,:,0]*q>.05).all(1)&(T[:,:,0]*q<.33).all(1);F=np.where(zc)[0];nF=len(F);J=I[F];ce=T[F].mean(1);fn=np.cross(T[F,1]-T[F,0],T[F,2]-T[F,0]);fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-12;cf=C[J].mean((1,2))
  H=np.concatenate([J[:,[0,1]],J[:,[1,2]],J[:,[2,0]]]);fi=np.tile(np.arange(nF),3);K=np.sort(H,1);K=K[:,0]*10**7+K[:,1];o=np.argsort(K);K=K[o];fi=fi[o];H=H[o];m=np.where(K[1:]==K[:-1])[0];f1,f2=fi[m],fi[m+1];ln=np.linalg.norm(P[H[m,0]]-P[H[m,1]],axis=1)
  cv=((ce[f2]-ce[f1])*fn[f1]).sum(1)/(np.linalg.norm(ce[f2]-ce[f1],axis=1)+1e-9);wt=ln*np.where(cv>.12,.25,1)*np.where(np.abs(cf[f1]-cf[f2])>40,.5,1)+1e-6
  sf_=(ce[:,0]-0)@np.zeros(1) if False else ce[:,0]*q-(k[0]+ce[:,1:]@k[1:])
  xc=np.interp(ce[:,2],[1.10,1.19,1.25],[.24,.21,.195]);src=(np.hypot(ce[:,0]*q-xc,ce[:,1]-.045)<.075)&(ce[:,0]*q>np.interp(ce[:,2],[1.1,1.2],[.185,.168]));snk=(ce[:,0]*q<.135)|((ce[:,1]<-.04)&(ce[:,0]*q<.16))
  big_=10**6;w_=(wt*2e6).astype('i4')+1;S_,T_=nF,nF+1;r_=np.r_[f1,f2,np.full(src.sum(),S_),np.where(snk)[0]];c_=np.r_[f2,f1,np.where(src)[0],np.full(snk.sum(),T_)];v_=np.r_[w_,w_,np.full(src.sum(),big_),np.full(snk.sum(),big_)].astype('i4')
  G_=coo_matrix((v_,(r_,c_)),shape=(nF+2,)*2).tocsr();fl=maximum_flow(G_,S_,T_);rs=G_-fl.flow;rs.data[rs.data<0]=0;rs.eliminate_zeros();rch=breadth_first_order(rs,S_,return_predecessors=False);arm=np.zeros(nF+2,bool);arm[rch]=True;arm=arm[:nF]
  cutm=arm[f1]!=arm[f2];ce_=H[m][cutm];print('side',q,'flow',fl.flow_value,'cut edges',cutm.sum(),'length',ln[cutm].sum().round(3));cv_=np.unique(ce_)
  ad={}
  for a_,b_ in ce_.tolist():ad.setdefault(a_,[]).append(b_);ad.setdefault(b_,[]).append(a_)
  en=[v for v,l in ad.items() if len(l)==1];print('ends',P[en].round(4).tolist(),'branch',sum(len(l)>2 for l in ad.values()))
  # vertices on the seam: open rim ends stay joined
  # a cut end below the top or a pinch would leave the two joined: report
  A_=min(en,key=lambda v:P[v,1]);B_=max(en,key=lambda v:P[v,1]);side_f=np.zeros(len(I));side_f[F]=np.where(arm,1,-1);path=np.array(cv_)
  onp=[int(v) for v in cv_ if v not in(A_,B_)]
  dup={v:len(P)+i for i,v in enumerate(onp)};P=np.r_[P,P[onp]];C=np.r_[C,C[onp]];rim=np.r_[rim,rim[onp]];mp_=np.arange(len(P));mp_[onp]=[dup[v] for v in onp];neg=side_f<0;I[neg]=mp_[I[neg]]
  # triangles above the top line that touch the seam's last points keep the arm's copy
  sd=P[:,0]*q-(k[0]+P[:,1:]@k[1:]);sd/=np.sqrt(1+k[1]**2+k[2]**2);fsd=side_f
  h=np.array([0,1.,0]);v3=np.cross(nrm,h);v3/=np.linalg.norm(v3);h=np.cross(v3,nrm);uv=lambda p:np.stack([p@h,p@v3],-1)
  H=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);K=H[:,0]*10**7+H[:,1];K2=H[:,1]*10**7+H[:,0];hs=np.tile(fsd,3);op=~np.isin(K,K2);nb=(np.abs(P[H[:,0]]-P[path].mean(0))<.09).all(1);op&=nb
  # loops of open edges, walked face-fan by face-fan so that pinched points do not mix them
  nx={}
  for (u_,w_),ss in zip(H[op].tolist(),hs[op]):nx.setdefault(u_,[]).append(w_)
  used=set();loops=[]
  for u0 in [A_]+list(nx):
    for w0 in list(nx.get(u0,[])):
      if (u0,w0) in used:continue
      r=[u0];used.add((u0,w0));c_=w0
      while c_!=u0:
        # simple loop: when the walk crosses itself, split the small loop off
        if c_ in r:
          i=r.index(c_);loops.append(r[i:]);r=r[:i]
        r.append(c_);n_=[w for w in nx.get(c_,[]) if (c_,w) not in used]
        if not n_:print('dead end',P[c_]);r=None;break
        w_=min(n_,key=lambda w:abs(len(nx.get(w,[]))-1));used.add((c_,w_));c_=w_
      if r and len(r)>2:loops.append(r)
  print('loops',[(len(l),P[l].mean(0).round(3).tolist(),A_ in l,B_ in l) for l in loops])
  big=[l for l in loops if A_ in l and B_ in l];assert len(big)==1
  l=big[0];i=l.index(A_);l=l[i:]+l[:i];j=l.index(B_);h1=l[:j+1];h2=[A_]+l[j:][::-1]
  for l in loops:
    if l is not big[0] and not(A_ in l and B_ in l):
      c_=len(P);P=np.r_[P,P[l].mean(0)[None]];C=np.r_[C,C[l].mean(0)[None]];rim=np.r_[rim,[0]];sd=np.r_[sd,[0]];LIN.append(c_)
      I=np.r_[I,[(b_,a_,c_) for a_,b_ in zip(l,l[1:]+l[:1])]]
  Hs={}
  for (u_,w_),ss in zip(H[op].tolist(),hs[op]):Hs[(u_,w_)]=ss
  s1=np.sum([Hs.get((a_,b_),0)+Hs.get((b_,a_),0) for a_,b_ in zip(h1,h1[1:])]);s2=np.sum([Hs.get((a_,b_),0)+Hs.get((b_,a_),0) for a_,b_ in zip(h2,h2[1:])]);print('halves',len(h1),s1.round(4),len(h2),s2.round(4));assert s1*s2<0
  for sg,hf in((np.sign(s1),h1),(np.sign(s2),h2)):
    print('off plane mm',(np.abs(sd[hf]).max()*1e3).round(2))
    pq=uv(P[hf]);L=np.linalg.norm(pq[0]-pq[-1]);nc=max(3,int(L/.004));ch=pq[-1]+(pq[0]-pq[-1])*np.linspace(0,1,nc+1)[1:-1,None]
    if sg==np.sign(s1):chid=np.arange(len(P),len(P)+nc-1);t_=np.linspace(0,1,nc+1)[1:-1,None];P=np.r_[P,P[B_]+(P[A_]-P[B_])*t_];C=np.r_[C,np.tile(np.median(C[hf],0),(nc-1,1))];rim=np.r_[rim,np.zeros(nc-1,rim.dtype)];sd=np.r_[sd,np.zeros(nc-1)];LIN+=chid.tolist()
    poly=np.r_[pq,ch];bid=np.r_[hf,chid]
    g=np.stack(np.meshgrid(np.arange(poly[:,0].min(),poly[:,0].max(),.004),np.arange(poly[:,1].min(),poly[:,1].max(),.004)),-1).reshape(-1,2);g[:,0]+=.002*(np.round((g[:,1]-g[:,1].min())/.004)%2);g=g[Path(poly).contains_points(g)&(cKDTree(poly).query(g)[0]>.0026)]
    np_=len(poly);R_=delaunay_2d_cdt([Vector(p) for p in np.r_[poly,g]],[(i,(i+1)%np_) for i in range(np_)],[],1,1e-10);Q=np.array([list(v) for v in R_[0]]);print('sheet',sg,np_,len(g),len(Q))
    tr=np.array([list(f) for f in R_[2]]);dep=np.minimum(cKDTree(pq).query(g)[0],.03);d4,i4=cKDTree(poly).query(g,8);off_=np.r_[P[hf]@nrm-0,P[chid]@nrm];wd=1/(d4+1e-4)**2;ho=(off_[i4]*wd).sum(1)/wd.sum(1);p3=g[:,:1]*h+g[:,1:]*v3+ho[:,None]*nrm+nrm*sg*(.0012*np.minimum(dep/.006,1))[:,None];base=len(P)
    P=np.r_[P,p3];C=np.r_[C,np.tile(np.median(C[hf],0),(len(g),1))];rim=np.r_[rim,np.zeros(len(g),rim.dtype)];sd=np.r_[sd,np.zeros(len(g))];LIN+=list(range(base,base+len(g)))
    allid=np.r_[bid,np.arange(base,base+len(g))];mp=np.array([allid[o[0]] for o in R_[3]]);t=mp[tr];ar=np.cross(P[t[:,1]]-P[t[:,0]],P[t[:,2]]-P[t[:,0]])@nrm*sg;t[ar>0]=t[ar>0][:,::-1];t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])];I=np.r_[I,t]
  EDGE+=[P[A_],P[B_]]
  chk(I,'side done')
E_=np.sort(np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]),1)
chk(I,'end')
# which side each vertex is on, below the armpit
side=np.zeros(len(P),'i1');lowv=(P[:,2]<top-.018)&(P[:,2]>1.12)&(np.abs(P[:,0])>.0);e=E_[lowv[E_].all(1)];k,l=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(P),)*2),False)
for c in np.unique(l[lowv]):
  m=(l==c)&lowv
  if m.sum()<30:continue
  side[m]=1 if np.abs(P[m][:,0]).min()>.128 else -1
  if m.sum()>300:print('part',m.sum(),'x',P[m][:,0].min().round(3),P[m][:,0].max().round(3),'side',side[m][0])
b2={k:b[k] for k in b.files};b2.update(P=P.astype('f4'),I=I.astype(b['I'].dtype),C=C.astype(b['C'].dtype),rim=rim,side=side,lin=np.array(LIN),pit=np.array(EDGE));np.savez('body.npz',**b2);print(n0,'->',len(P),len(I))
