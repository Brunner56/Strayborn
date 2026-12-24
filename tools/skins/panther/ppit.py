# the sculpt fuses each sleeve to the jacket's side as far down as the elbow, so a raised arm drags a web of jacket with it.
# Slit the join along its crease up to the armpit and line both sides of the slit.   body0.npz -> body.npz (side: 1 sleeve, -1 jacket, 0 neither; lin: the new lining's vertices)
import bpy,numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc,dijkstra
from scipy.spatial import Delaunay,cKDTree
from matplotlib.path import Path
b=np.load('body0.npz');P=b['P'].astype(float);I=b['I'].astype(int);C=b['C'].astype(float);rim=b['rim'].copy();top=1.355;n0=len(P)
# crease lines: |x|,y,z at front and back
CR={1: [(0.1885, 0.0448, 1.287), (0.1895, 0.0453, 1.287), (0.1939, 0.0243, 1.2955), (0.1857, 0.0697, 1.2955), (0.1985, 0.0099, 1.304), (0.1866, 0.0816, 1.304), (0.2015, 0.0002, 1.3125), (0.1868, 0.0913, 1.3125), (0.2057, -0.0072, 1.321), (0.1878, 0.0991, 1.321), (0.2112, -0.013, 1.3295), (0.1888, 0.1052, 1.3295), (0.2161, -0.0185, 1.338), (0.1902, 0.1105, 1.338), (0.2137, -0.022, 1.3465), (0.1919, 0.1145, 1.3465), (0.2081, -0.0244, 1.355), (0.1943, 0.1177, 1.355)], -1: [(0.1947, 0.0422, 1.287), (0.1966, 0.0464, 1.287), (0.1895, 0.0442, 1.2955), (0.1899, 0.0452, 1.2955), (0.1974, -0.0247, 1.304), (0.1897, 0.0519, 1.304), (0.1998, -0.0314, 1.3125), (0.1912, 0.0637, 1.3125), (0.2001, -0.0356, 1.321), (0.1925, 0.0724, 1.321), (0.2007, -0.0393, 1.3295), (0.1932, 0.0778, 1.3295), (0.2028, -0.0425, 1.338), (0.1933, 0.0809, 1.338), (0.2028, -0.0453, 1.3465), (0.1927, 0.0827, 1.3465), (0.2038, -0.0471, 1.355), (0.193, 0.0844, 1.355)]}
box_=lambda P,q:(P[:,2]>1.24)&(P[:,2]<top+.01)&(P[:,0]*q>.14)&(P[:,0]*q<.26)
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
  box=(np.abs(sd)<.05)&(P[:,2]>1.25)&(P[:,2]<top+.02)&(P[:,0]*q>.14)
  s=box&(np.abs(sd)<.0007);P[s]-=nrm*sd[s,None];sd[s]=0
  E={};newP=[];newC=[];newR=[];out=[];I2=[]
  def cut(a,c):
    e=(min(a,c),max(a,c))
    if e not in E:
      t=sd[a]/(sd[a]-sd[c]);E[e]=len(P)+len(newP);newP.append(P[a]*(1-t)+P[c]*t);newC.append(C[a]*(1-t)+C[c]*t);newR.append(rim[a])
    return E[e]
  crosses=lambda a,c:box[a]&box[c]&(sd[a]*sd[c]<0)
  X=np.stack([crosses(I[:,i],I[:,(i+1)%3]) for i in range(3)],1);keep=I[~X.any(1)]
  for t,x in zip(I[X.any(1)],X[X.any(1)]):
    if x.sum()==1:
      i=int(np.argmax(x));a,c,d=t[i],t[(i+1)%3],t[(i+2)%3];m=cut(a,c);I2+=[(a,m,d),(m,c,d)]
    else:
      i=int(np.argmin(x));a,c,d=t[i],t[(i+1)%3],t[(i+2)%3];m1=cut(c,d);m2=cut(d,a);I2+=[(a,c,m1),(a,m1,m2),(m2,m1,d)]
  P=np.r_[P,newP];C=np.r_[C,newC];rim=np.r_[rim,newR];sd=np.r_[sd,np.zeros(len(newP))];on=np.zeros(len(P),bool);on[:len(s)]=s;on[len(s):]=True;I=np.r_[keep,np.array(I2,int)]
  chk(I,'cut')
  # crease edges: on the plane, with the sleeve on one side and the jacket on the other
  he={}
  for f,t in enumerate(I[on[I].sum(1)>=2]):
    for i in range(3):
      a,c,d=t[i],t[(i+1)%3],t[(i+2)%3]
      if on[a] and on[c]:he.setdefault((min(a,c),max(a,c)),[]).append(sd[d])
  ed=[e for e,v in he.items() if len(v)==2 and v[0]*v[1]<0 and max(P[e[0],2],P[e[1],2])<top]
  adj={}
  for a,c in ed:adj.setdefault(a,[]).append(c);adj.setdefault(c,[]).append(a)
  seen=set();cyc=[]
  for v0 in adj:
    if v0 in seen:continue
    st_=[v0];co=[]
    while st_:
      v=st_.pop()
      if v in seen:continue
      seen.add(v);co.append(v);st_+=adj[v]
    if all(len(adj[v])==2 for v in co):
      r=[co[0],adj[co[0]][0]]
      while True:
        nx=[v for v in adj[r[-1]] if v!=r[-2]][0]
        if nx==r[0]:break
        r.append(nx)
      print('ring',len(r),P[r].mean(0).round(3),np.ptp(P[r],0).round(4));cyc.append(r)
  ends=[v for v,l in adj.items() if len(l)==1];best=None
  print('ENDS',[P[e].round(3).tolist() for e in ends])
  ym=np.mean([c[1] for c in CR[q]]);cz=[c for c in CR[q] if c[2]>1.35];pk=lambda c:min(np.where(np.abs(sd)<.006)[0],key=lambda v:np.linalg.norm(P[v]-np.array(c)*[q,1,1]));fr=pk(min(cz,key=lambda c:c[1]));bk=pk(max(cz,key=lambda c:c[1]))
  ee=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);ee=ee[box_(P,q)[ee].all(1)&(np.abs(sd[ee])<.006).all(1)];w=np.linalg.norm(P[ee[:,0]]-P[ee[:,1]],axis=1);onc=set(ed);w=w*np.array([1. if (min(a,c),max(a,c)) in onc else 6. if abs(sd[a])+abs(sd[c])<1e-9 else 40. for a,c in ee])
  G_=coo_matrix((w,(ee[:,0],ee[:,1])),shape=(len(P),)*2).tocsr();G_=G_.maximum(G_.T);d_,pr=dijkstra(G_,indices=bk,return_predecessors=True);path=[fr]
  while path[-1]!=bk:path.append(int(pr[path[-1]]))
  off=np.array(path);print('off plane',(np.abs(sd[off])>1e-9).sum(),'max mm',np.abs(sd[off]).max()*1e3);P[off]-=nrm*sd[off][:,None];sd[off]=0
  for _ in range(3):P[off[1:-1]]=P[off[1:-1]]*.5+(P[off[:-2]]+P[off[2:]])*.25
  print('side',q,'ends',len(ends),'branch',sum(len(l)>2 for l in adj.values()),'path',len(path),'from',P[path[0]].round(3),'low',P[path][:,2].min().round(3),'to',P[path[-1]].round(3))
  # duplicate the path for the jacket's side (ends stay shared)
  mid=path[1:-1];dup={v:len(P)+i for i,v in enumerate(mid)};P=np.r_[P,P[mid]];C=np.r_[C,C[mid]];rim=np.r_[rim,rim[mid]];ps=set(mid)
  sd=np.r_[sd,np.zeros(len(mid))];pe={(min(a,c),max(a,c)) for a,c in zip(path[:-1],path[1:])};fi=np.where(np.isin(I,mid).any(1))[0];own={};lk=[]
  for j,f in enumerate(fi):
    for i in range(3):
      a,c=I[f][i],I[f][(i+1)%3];e=(min(a,c),max(a,c))
      if e in pe:continue
      own.setdefault(e,[]).append(j)
  fs=np.array([sd[I[f]][np.abs(sd[I[f]]).argmax()] for f in fi])
  for l in own.values():lk+=[(a,c) for i,a in enumerate(l) for c in l[i+1:] if len(l)==2 and fs[a]*fs[c]>=0 or fs[a]*fs[c]>0]
  lk=np.array(lk);kk,ll=cc(coo_matrix((np.ones(len(lk)),(lk[:,0],lk[:,1])),shape=(len(fi),)*2),False);sf=np.array([sd[I[fi[ll==i]]].sum() for i in range(kk)]);print('strips',kk,sf.round(3));fs=np.array([sd[I[f]][np.abs(sd[I[f]]).argmax()] for f in fi]);bl=[(P[I[fi[a]]].mean(0).round(4).tolist(),fs[a].round(4),fs[c].round(4)) for a,c in lk if fs[a]*fs[c]<0];print(len(bl),bl[:12]);pp_=P[path];print([(i,p.round(3).tolist()) for i,p in enumerate(pp_) if i%4==0] if q<0 else '')
  for j,f in enumerate(fi):
    if sf[ll[j]]<0:I[f]=[dup.get(v,v) for v in I[f]]
  for r in cyc:
    if np.linalg.norm(P[r].mean(0)-[9,9,9])<.03:ring(r)
  # stray points where the two still touch across the plane
  nr=np.where((np.abs(P[I,0]*q-.197)<.035).all(1)&(P[I,2].max(1)<top+.004))[0];fs=np.take_along_axis(sd[I[nr]],np.abs(sd[I[nr]]).argmax(1)[:,None],1)[:,0];zz=(sd[I[nr]]==0)
  a=set(I[nr[fs>0]][zz[fs>0]].tolist())&set(I[nr[fs<0]][zz[fs<0]].tolist());a=[v for v in a if v not in(path[0],path[-1]) and 1.27<P[v,2]<top-.012];print('stray',len(a),P[a].round(3).tolist()[:12])
  if a:
    d2={v:len(P)+i for i,v in enumerate(a)};P=np.r_[P,P[a]];C=np.r_[C,C[a]];rim=np.r_[rim,rim[a]];sd=np.r_[sd,np.zeros(len(a))]
    for f in nr[fs<0]:I[f]=[d2.get(v,v) for v in I[f]]
  chk(I,'slit')
  EDGE+=[P[path[0]],P[path[-1]]]
  # lining: one flat sheet seen from both sides, meeting along the armpit edge
  h=np.array([0,1.,0]);v3=np.cross(nrm,h);v3/=np.linalg.norm(v3);h=np.cross(v3,nrm);uv=lambda p:np.stack([p@h,p@v3],-1);pp=uv(P[path])
  L=np.linalg.norm(pp[0]-pp[-1]);nc=max(3,int(L/.004));ch=pp[-1]+(pp[0]-pp[-1])*np.linspace(0,1,nc+1)[1:-1,None];poly=np.r_[pp,ch]
  g=np.stack(np.meshgrid(np.arange(poly[:,0].min(),poly[:,0].max(),.004),np.arange(poly[:,1].min(),poly[:,1].max(),.004)),-1).reshape(-1,2);g[:,0]+=.002*(np.round((g[:,1]-g[:,1].min())/.004)%2)
  g=g[Path(poly).contains_points(g)&(cKDTree(poly).query(g)[0]>.0026)];np_=len(poly);R_=delaunay_2d_cdt([Vector(p) for p in np.r_[poly,g]],[(i,(i+1)%np_) for i in range(np_)],[],1,1e-9);Q=np.array([list(v) for v in R_[0]]);assert len(Q)==np_+len(g),(len(Q),np_+len(g));mp=np.array([o[0] for o in R_[3]]);tr=mp[np.array([list(f) for f in R_[2]])];Q=np.r_[poly,g]
  ar=(Q[tr[:,1],0]-Q[tr[:,0],0])*(Q[tr[:,2],1]-Q[tr[:,0],1])-(Q[tr[:,1],1]-Q[tr[:,0],1])*(Q[tr[:,2],0]-Q[tr[:,0],0]);tr[ar<0]=tr[ar<0][:,::-1]
  c0=(P[path[0]]@nrm);W3=lambda u:u[:,:1]*h+u[:,1:]*v3+c0*nrm
  lea=np.median(C[path],0)
  npth=len(path)
  for sg in(1,-1):
    ex=np.r_[ch,g] if sg>0 else g
    base=len(P);p3=W3(ex);dep=np.minimum(cKDTree(poly[:npth]).query(ex)[0],.03);p3+=nrm*sg*(.0012*np.minimum(dep/.006,1))[:,None]*(1 if sg<0 else np.r_[np.zeros(len(ch)),np.ones(len(g))])[...,None] if sg>0 else nrm*sg*(.0012*np.minimum(dep/.006,1))[:,None]
    P=np.r_[P,p3];C=np.r_[C,np.tile(lea,(len(ex),1))];rim=np.r_[rim,np.zeros(len(ex),rim.dtype)];LIN+=list(range(base,base+len(ex)));sd=np.r_[sd,np.zeros(len(ex))]
    if sg>0:chid=np.arange(base,base+len(ch));gid=np.arange(base+len(ch),base+len(ex));ids=np.r_[path,chid,gid]
    else:ids=np.r_[[dup.get(v,v) for v in path],chid,np.arange(base,base+len(g))]
    t=ids[tr];n3=np.cross(P[t[0,1]]-P[t[0,0]],P[t[0,2]]-P[t[0,0]])@nrm
    if n3*sg>0:t=t[:,::-1]   # the sleeve's lining faces the body, the jacket's faces the sleeve
    I=np.r_[I,t]
E_=np.sort(np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]),1);u,c=np.unique(E_,axis=0,return_counts=True);print('open edges',(c==1).sum(),'non-manifold',(c>2).sum())
o=I[:,[0,1]],I[:,[1,2]],I[:,[2,0]];d=np.concatenate(o);_,c2=np.unique(d,axis=0,return_counts=True);print('flipped pairs',(c2>1).sum())
chk(I,'end')
# which side each vertex is on, below the armpit
side=np.zeros(len(P),'i1');lowv=(P[:,2]<top-.018)&(P[:,2]>.93)&(np.abs(P[:,0])>.0);e=E_[lowv[E_].all(1)];k,l=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(P),)*2),False)
for c in np.unique(l[lowv]):
  m=(l==c)&lowv
  if m.sum()<30:continue
  side[m]=1 if np.abs(P[m][:,0]).min()>.15 else -1
  if m.sum()>300:print('part',m.sum(),'x',P[m][:,0].min().round(3),P[m][:,0].max().round(3),'side',side[m][0])
b2={k:b[k] for k in b.files};b2.update(P=P.astype('f4'),I=I.astype(b['I'].dtype),C=C.astype(b['C'].dtype),rim=rim,side=side,lin=np.array(LIN),pit=np.array(EDGE));np.savez('body.npz',**b2);print(n0,'->',len(P),len(I))
# close a stray one-triangle hole
b=dict(np.load('body.npz'));I=b['I'];d=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);from collections import Counter
c=Counter(map(tuple,d.tolist()));o=[e for e in c if (e[1],e[0]) not in c and c[e]==1];nx={a:bb for a,bb in o};print('open',o)
for a in list(nx):
    if a in nx and nx.get(nx.get(nx[a]))==a:
        t=[a,nx[a],nx[nx[a]]];I=np.r_[I,[t[::-1]]];[nx.pop(v) for v in t]
b['I']=I;np.savez('body.npz',**b)
