"""Measure each skin's head so snap-on gear can be sculpted to fit it.
usage: python3 headfit.py dump.json out.js     (dump.json: see README.md)
Writes HEADFIT: for each skin a signed-distance grid of the bare (groomed) head in a tidy frame:
origin midway between the eyes, +x the character's left, +y up, +z the way the face points.
sh holds the same for each clothed shoulder, left then right: origin at the arm joint, +x outward (so one design fits both sides), +y up, +z forward.
bd: neck and trunk, origin at the neck joint. fa and hd: forearm and hand, origin at the wrist, +y towards the fingers, +x out of the back of the hand, +z the thumb side.
ft: foot and shin, origin at the ankle, +y up, +z towards the toes, +x outward. Sides are mirrored like sh. tl: the bare tail as [x, y, z, radius] from root to tip.
Grids are packed: a byte of -128 is followed by a count and the value that repeats."""
import json,base64,sys,numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import label,gaussian_filter1d
# eyes and nose as in GROOMS (groom.js), model rest pose; ear = joints of the two ears
E={'fox_punk':([[-.0615,1.5205],[.0195,1.5195]],[-.033,1.462,.352],-9.),'wolf_punk':([[-.0896,1.6535],[.001,1.654]],[-.055,1.584,.355],-6.),'meerkat_punk':([[-.061,1.5305],[.0395,1.5305]],[-.0147,1.463,.336],0.),'bear_punk':([[-.0605,1.6475],[.0605,1.6475]],[0,1.572,.415],0.),'rabbit_punk':([[-.0565,1.547],[.048,1.546]],[0,1.492,.204],0.),'panther_punk':([[-.047,1.7195],[.0545,1.7195]],[.006,1.655,.248],0.),'cat_punk':([[-.0395,1.5775],[.0445,1.5740]],[.004,1.528,.170],0.),'raccoon_punk':([[-.0464,1.6338],[.0464,1.6338]],[0,1.567,.315],0.)}
# bigger animals need more room than the usual grids: the box (low corner, high corner) for each part
BOX={'hd0':([-.2,-.16,-.3],[.2,.26,.14]),'sh':([-.12,-.2,-.14],[.16,.12,.14]),'bd':([-.25,-.66,-.24],[.25,.14,.26]),'fa':([-.09,-.20,-.09],[.09,.06,.09]),'hd':([-.115,-.03,-.09],[.055,.215,.09]),'ft':([-.13,0,-.16],[.13,.30,.27])}
BIG={'bear_punk':{'hd0':([-.232,-.24,-.34],[.232,.20,.188]),'hd':([-.125,-.03,-.119],[.055,.215,.09]),'sh':([-.12,-.2,-.16],[.16,.12,.16]),'bd':([-.32,-.68,-.28],[.32,.16,.28]),'fa':([-.108,-.22,-.108],[.108,.06,.108]),'ft':([-.14,0,-.19],[.14,.30,.29])},
 'panther_punk':{'bd':([-.32,-.68,-.28],[.32,.16,.28]),'hd':([-.125,-.03,-.119],[.055,.22,.09]),'ft':([-.13,0,-.16],[.13,.30,.36])},
 'raccoon_punk':{'bd':([-.32,-.68,-.28],[.32,.16,.28]),'hd':([-.125,-.03,-.119],[.055,.22,.09])}}
# where the tail ends, for a tail that curls back up (the furthest point along its last bone is then not the tip)
TIP={'panther_punk':[0,.452,-.458]}
def grid(P,I,O,R,LO,HI,H,front):
  """distance grid around O (R: local -> rest). front: a cell known to be open air"""
  I=I[(np.abs((P[I].mean(1)-O)@R-(LO+HI)/2)<(HI-LO)/2+.05).all(1)];A,B,C=P[I[:,0]],P[I[:,1]],P[I[:,2]];fn=np.cross(B-A,C-A);ar=np.linalg.norm(fn,axis=1)
  # points spread evenly over the surface
  rng=np.random.default_rng(1);t=rng.choice(len(I),400000,p=ar/ar.sum());u,v=rng.random((2,len(t)));m=u+v>1;u[m],v[m]=1-u[m],1-v[m];w=1-u-v
  S=A[t]*w[:,None]+B[t]*u[:,None]+C[t]*v[:,None];SN=fn[t]/ar[t][:,None];S=(S-O)@R;SN=SN@R
  g=[np.arange(LO[i],HI[i]+H/2,H) for i in range(3)];nx,ny,nz=map(len,g);Z,Y,X=np.meshgrid(g[2],g[1],g[0],indexing='ij');Q=np.stack([X,Y,Z],-1).reshape(-1,3)
  dd,ii=cKDTree(S).query(Q,k=12,workers=-1);df=Q[:,None]-S[ii];pl=(df*SN[ii]).sum(-1);wg=1/(dd+.001)**2
  # outside is whatever air can be reached from there without crossing the surface
  air=label((dd[:,0]>.0075).reshape(nz,ny,nx))[0];outer=(air==air[front(nx,ny,nz)]).ravel();sg=np.where(outer,1.,np.where(air.ravel()>0,-1.,np.sign((np.sign(pl)*wg).sum(1))));sd=dd[:,0]*sg
  near=dd[:,0]<.012;sd[near]=np.clip((pl*wg).sum(1)/wg.sum(1),-dd[:,0]*1.05,dd[:,0]*1.05)[near] # smooth close to the surface
  q=np.clip(np.round(sd/.04*127),-127,127).astype(np.int8);G=q.reshape(nz,ny,nx)
  return G,g,(nx,ny,nz)
def rle(G):
  b=G.ravel();e=np.r_[np.nonzero(np.diff(b))[0]+1,len(b)];o=[];a=0
  for q in e:
    n=q-a;v=int(b[a])
    while n>3:c=min(n,255);o+=[-128,c if c<128 else c-256,v];n-=c
    o+=[v]*n;a=q
  return base64.b64encode(np.array(o,np.int8).tobytes()).decode()
def fingers(S,lo,h):
  """middle lines of the five fingers, tip last: walk the solid away from the wrist and follow each branch. S[z,y,x] <0 inside"""
  from scipy import ndimage as nd;from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import dijkstra
  V=S<0;lb,n=nd.label(V);V=lb==1+np.argmax([(lb==i+1).sum() for i in range(n)]);id_=-np.ones(V.shape,int);q=np.argwhere(V);id_[V]=np.arange(len(q));D3=nd.distance_transform_edt(V)*h;ii,jj,ww=[],[],[]
  for dz in(-1,0,1):
    for dy in(-1,0,1):
      for dx in(-1,0,1):
        if(dz,dy,dx)<=(0,0,0):continue
        r=q+[dz,dy,dx];ok=((r>=0)&(r<V.shape)).all(1);a=np.where(ok)[0];b=id_[tuple(r[a].T)];a,b=a[b>=0],b[b>=0];ii.append(a);jj.append(b);ww.append(np.full(len(a),h*(dz*dz+dy*dy+dx*dx)**.5))
  ii,jj,ww=map(np.concatenate,(ii,jj,ww));Gm=coo_matrix((ww,(ii,jj)),shape=(len(q),)*2).tocsr();y=lo[1]+q[:,1]*h;src=np.where(y<y.min()+h*1.5)[0];dist=dijkstra(Gm,False,src,min_only=True);xyz=np.array(lo)+q[:,::-1]*h;R=[];left=np.isfinite(dist)&(y>.03);rr=D3[V]
  for _ in range(5):
    t=np.argmax(np.where(left,dist,-1));dt=dijkstra(Gm,False,t);L=[];c0=xyz[t]
    for a in np.arange(0,.07,.004):
      # neighbours can touch along their sides, so stay close to the line so far
      m=(dt>=a)&(dt<a+.006)&(np.linalg.norm(xyz-c0,axis=1)<.0145);c=xyz[m]
      if not len(c):break
      c0=c.mean(0)+(0 if len(L)<2 else .5*(c.mean(0)-L[-1][:3]));L.append([*c.mean(0),min(.0125,np.sqrt(len(c)*h**3/.006/np.pi))])
    R.append(np.array(L)[::-1]);left&=(cKDTree(R[-1][:,:3]).query(xyz)[0]>.0135)&(dt>.03)
  R=[np.array([np.interp(np.linspace(0,len(l)-1,12),np.arange(len(l)),gaussian_filter1d(l,1.2,axis=0,mode='nearest')[:,i]) for i in range(4)]).T for l in R];R.sort(key=lambda l:l[-1,2]);return R # thumb first, then index to little finger
def traced(S,lo,h,ends,even=2.):
  """the same lines for a paw whose fingers touch: [knuckle, tip] of each finger is given by eye, the line between runs through the thick of that finger. even: how much a line is evened out, more for fingers pressed together"""
  from scipy import ndimage as nd
  V=S<0;lb,n=nd.label(V);V=lb==1+np.argmax([(lb==i+1).sum() for i in range(n)]);D3=nd.distance_transform_edt(V)*h;q=np.argwhere(V);xyz=np.array(lo)+q[:,::-1]*h;c=D3[V];R=[]
  for a,b in ends:
    a,b=(xyz[np.argmin(np.linalg.norm(xyz-np.array(p),axis=1)-e*c)] for p,e in((a,1.5),(b,0)))
    n_=np.cross(b-a,[1.,0,0]);n_/=np.linalg.norm(n_);w=(1+(.0055/np.maximum(c,h*.5))**2+(((xyz-a)@n_)/.0045)**2)
    T=cKDTree(xyz);from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import dijkstra
    near=np.where(np.abs((xyz-a)@n_)<.014)[0];X=xyz[near];p=cKDTree(X).query_pairs(h*1.75,output_type='ndarray');l=np.linalg.norm(X[p[:,0]]-X[p[:,1]],axis=1)*(w[near][p[:,0]]+w[near][p[:,1]])/2
    G=coo_matrix((np.r_[l,l],(np.r_[p[:,0],p[:,1]],np.r_[p[:,1],p[:,0]])),shape=(len(X),)*2).tocsr();i0,i1=np.argmin(np.linalg.norm(X-a,axis=1)),np.argmin(np.linalg.norm(X-b,axis=1));_,pr=dijkstra(G,False,i0,return_predecessors=True);L=[i1]
    while L[-1]!=i0 and pr[L[-1]]>=0:L.append(pr[L[-1]])
    L=X[L[::-1]];rr=c[near][[np.argmin(np.linalg.norm(X-v,axis=1)) for v in L]];L=gaussian_filter1d(np.c_[L,np.minimum(rr,.0125)],even,axis=0,mode='nearest');u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L[:,:3],axis=0),axis=1))]
    R.append(np.array([np.interp(np.linspace(0,u[-1],12),u,L[:,i]) for i in range(4)]).T)
  return R
def borrow(H2):
  """a hand whose fingers touch can't be told apart: lay the other hand's lines into it instead"""
  from scipy.optimize import minimize;from scipy.ndimage import map_coordinates;from scipy.spatial.transform import Rotation as Ro
  bad=[any(np.linalg.norm(np.subtract(h[1][i][-1][:3],h[1][j][-1][:3]))<.013 for i in range(5) for j in range(i)) or h[1][0][-1][2]>-.03 for h in H2]
  for a,b in((0,1),(1,0)):
    if bad[a] and not bad[b]:
      S,_,lo,h=H2[a];src=np.array(H2[b][1]);X=src[...,:3].reshape(-1,3);r=src[...,3].ravel();c=X.mean(0);G=S/127*.04
      ap=lambda q:(X-c)@Ro.from_rotvec(q[3:]).as_matrix().T+c+q[:3]
      def cost(q):
        p=((ap(q)-lo)/h)[:,::-1].T;return ((map_coordinates(G,p,order=1,mode='nearest')+r*.8)**2).sum()+1e-3*(np.array(q[3:])**2).sum()
      best=min((minimize(cost,[x,y,0,0,0,0],method='Powell',options={'maxiter':60}) for x in(-.01,.01,.025) for y in(-.02,0,.02)),key=lambda m:m.fun);Y=np.c_[ap(best.x),r].reshape(src.shape);H2[a][1][:]=list(Y);print('borrowed',a,best.fun,best.x.round(3))
def weights(P,o,q,R,lo,hi,h,on,*W):
  """how much each bone moves the skin nearby (0-127), so gear can follow it exactly"""
  l=((P-o)*[q,1,1])@R;k=on&((l>np.array(lo)-.03)&(l<np.array(hi)+.03)).all(1);g=[np.arange(lo[i],hi[i]+h,h) for i in range(3)];Z,Y,X=np.meshgrid(g[2],g[1],g[0],indexing='ij');dd,ii=cKDTree(l[k]).query(np.stack([X,Y,Z],-1).reshape(-1,3),k=24,workers=-1);w=1/(dd+.004)**2;w/=w.sum(1)[:,None]
  return {'h':h,'n':[len(a) for a in g],'d':[rle(np.round((V[k][ii]*w).sum(1)*127).astype(np.int8)) for V in W]}
def add_weights(O,i,s,P,bw):
  a,f,u,t,n=(bw(x+'.'+s) for x in('hand','forearm','upper_arm','foot','shin'))
  for g,A,B,step in(('hd',(a,),(f,),.012),('fa',(a,u),(f,),.018),('ft',(t,),(n,),.022)):
    S=O[g][i];T=sum(A)+sum(B);hi=[S['lo'][c]+S['h']*(S['n'][c]-1) for c in range(3)];z_=S.get('s',1.);S['w']=weights(P/z_,np.array(S['o'])/z_,S['q'],np.array(S['R']),S['lo'],hi,step,T>.5,*[x/np.maximum(T,1e-6) for x in A])
def trunk_weights(O,P,bw,jt,wt,names):
  a=[bw(x) for x in('neck','head','spine','hips')];b=[bw(x) for x in('chest','shoulder.L','shoulder.R')];T=sum(a)+sum(b);S=O['bd'];hi=[S['lo'][c]+S['h']*(S['n'][c]-1) for c in range(3)]
  S['w']=weights(P,np.array(S['o']),1,np.eye(3),S['lo'],hi,.04,T>.6,*[x/np.maximum(T,1e-6) for x in a])
  if 'tl' not in O:return
  X=np.array(O['tl'])[:,:3];W=np.stack([bw(f'tail.{i}') for i in range(4)],1);k=W.sum(1)>.6;dd,ii=cKDTree(X).query(P[k]);w=np.array([W[k][ii==i].mean(0) if (ii==i).sum()>5 else [np.nan]*4 for i in range(40)])
  for c in range(4):g=~np.isnan(w[:,c]);w[:,c]=gaussian_filter1d(np.interp(np.arange(40),np.arange(40)[g],w[g,c]),1)
  O['tw']=(w/w.sum(1)[:,None]).round(3).tolist()
# big paws: the hand is measured at this scale, so gloves drawn for a normal hand fit it and are enlarged with it (s in HEADFIT)
PAW={'bear_punk':1.42,'panther_punk':1.2,'raccoon_punk':1.2}
EVEN={'panther_punk':5.,'raccoon_punk':3.}
# knuckle and tip of thumb, index, middle, ring and little finger, in the hand's frame at that scale: left, right
FING={'bear_punk':[[[[-.03,.075,-.075],[-.055,.122,-.098]],[[-.012,.110,-.055],[-.053,.166,-.068]],[[-.012,.112,-.033],[-.064,.159,-.045]],[[-.014,.108,-.012],[-.067,.146,-.023]],[[-.020,.100,.010],[-.075,.135,-.001]]],
 [[[-.031,.072,-.047],[-.066,.114,-.068]],[[-.014,.104,-.026],[-.068,.154,-.030]],[[-.014,.106,-.004],[-.085,.148,-.007]],[[-.018,.100,.016],[-.100,.135,.011]],[[-.024,.090,.038],[-.096,.122,.034]]]],
 'panther_punk':[[[[-.021,.067,-.058],[-.065,.13,-.082]],[[-.003,.117,-.036],[-.058,.158,-.043]],[[-.01,.117,-.013],[-.07,.148,-.017]],[[-.018,.115,.011],[-.07,.145,.007]],[[-.022,.108,.032],[-.06,.132,.026]]],
 [[[-.019,.067,-.058],[-.067,.131,-.077]],[[-.007,.117,-.036],[-.058,.158,-.043]],[[-.017,.117,-.013],[-.07,.148,-.017]],[[-.03,.115,.011],[-.07,.145,.007]],[[-.028,.108,.032],[-.06,.132,.026]]]],
 'raccoon_punk':[[[[-.035,.065,-.058],[-.063,.116,-.077]],[[-.010,.114,-.044],[-.027,.150,-.048]],[[-.022,.116,-.019],[-.046,.150,-.023]],[[-.032,.114,.003],[-.056,.147,.005]],[[-.040,.112,.023],[-.066,.133,.022]]],
 [[[-.035,.062,-.056],[-.066,.110,-.073]],[[-.010,.108,-.044],[-.027,.148,-.048]],[[-.022,.110,-.019],[-.046,.147,-.022]],[[-.032,.108,-.001],[-.056,.143,.003]],[[-.040,.104,.019],[-.066,.122,.019]]]],
 'rabbit_punk':[[[[-.035,.085,-.045],[-.050,.125,-.055]],[[.006,.100,-.030],[-.044,.165,-.025]],[[.007,.102,-.003],[-.062,.156,-.006]],[[.005,.100,.022],[-.060,.155,.016]],[[-.002,.098,.038],[-.055,.132,.036]]],
 [[[-.040,.085,-.050],[-.054,.120,-.062]],[[.006,.100,-.028],[-.048,.165,-.035]],[[.006,.100,-.007],[-.062,.152,-.011]],[[.004,.100,.013],[-.060,.155,.015]],[[-.003,.098,.032],[-.058,.128,.035]]]],
 'cat_punk':[[[[-.030,.056,-.045],[-0.050,.090,-.045]],[[.016,.082,-.026],[-0.052,.131,-.026]],[[.016,.082,-.005],[-0.058,.117,-.006]],[[.012,.080,.015],[-0.058,.109,.017]],[[.004,.078,.034],[-0.047,.098,.038]]],
 [[[-.030,.056,-.045],[-0.052,.090,-.045]],[[.016,.082,-.026],[-0.057,.131,-.026]],[[.016,.082,-.005],[-0.063,.117,-.006]],[[.012,.080,.015],[-0.060,.109,.017]],[[.004,.078,.034],[-0.050,.098,.038]]]]}
# long hair that hangs over the collar: chains, collars and capes are fitted to the body under it. [x, z of the middle, half width, half depth, from, to] of the neck, which the generator never made there
NECKFILL={'cat_punk':[0,0,.070,.070,1.38,1.52]}
# a glove strap with a buckle under the cuff: its corners poke through, or stand up as lumps in, anything drawn over it. Below this height the wrist is wrapped tight (convex, level by level)
WRIST={'raccoon_punk':.056}
def wrist(S,lo,h,top):
  from scipy import ndimage as nd;from scipy.spatial import Delaunay
  y=lo[1]+h*np.arange(S.shape[1]);K=S<4;lb,n=nd.label(nd.binary_opening(np.pad(S<0,1,mode='edge'))[1:-1,1:-1,1:-1]);K&=nd.binary_dilation(lb==1+np.argmax([(lb==i+1).sum() for i in range(n)]),iterations=4);g=np.stack(np.meshgrid(*map(np.arange,(S.shape[0],S.shape[2])),indexing='ij'),-1).reshape(-1,2)
  for j in range(S.shape[1]):
    q=np.argwhere(K[:,j])
    if y[j]<top+.01 and len(q)>8:K[:,j]=(Delaunay(q).find_simplex(g)>=0).reshape(K[:,j].shape)
  E=nd.distance_transform_edt;D_=np.pad(E(~K)-E(K),((0,0),(6,0),(0,0)),mode='edge')
  for ax,s in((0,1.),(1,2.5),(2,1.)):D_=gaussian_filter1d(D_,s,axis=ax)
  D_=D_[:,6:]*h-.0010;t=np.clip((top-y[None,:,None])/.016,0,1);t=t*t*(3-2*t)
  return np.clip(np.round(np.minimum(S*(1-t)+D_/.04*127*t,127)),-127,127).astype(np.int8)
unit=lambda v:v/np.linalg.norm(v)
D=json.load(open(sys.argv[1]));H=.008;out={}
for k,d in D.items():
  box=lambda n:[np.array(v,float) for v in BIG.get(k,{}).get(n,BOX[n])];LO,HI=box('hd0')
  f=lambda n,t=np.float32:np.frombuffer(base64.b64decode(d[n]),t)
  P=f('pos').reshape(-1,3).astype(float);N=f('nrm').reshape(-1,3).astype(float);jt=f('jt').reshape(-1,4).astype(int);wt=f('wt').reshape(-1,4);I=f('idx',np.uint32).reshape(-1,3)
  e,n,yaw=E[k];ex,ey=np.mean([q[0] for q in e]),np.mean([q[1] for q in e]);ez=np.mean([P[(abs(P[:,0]-a)<.006)&(abs(P[:,1]-b)<.006)&(P[:,2]>.1)][:,2].max() for a,b in e]);O=np.array([ex,ey,ez])
  c,s=np.cos(np.radians(yaw)),np.sin(np.radians(yaw));R=np.array([[c,0,s],[0,1,0],[-s,0,c]]) # local -> rest
  G,g,(nx,ny,nz)=grid(P,I,O,R,LO,HI,H,lambda x,y,z:(-1,-1,x//2));enc=lambda G:base64.b64encode(G.tobytes()).decode()
  loc=lambda p:((np.array(p)-O)@R).round(4).tolist()
  out[k]={'o':O.round(5).tolist(),'yaw':yaw,'lo':LO.tolist(),'h':H,'n':[nx,ny,nz],'nose':loc(n),'eye':[loc([*a,ez]) for a in e],'d':enc(G)}
  # shoulders: mirrored so that +x always points away from the body
  SL,SH_=box('sh');out[k]['sh']=[]
  for side,m in(('L',1.),('R',-1.)):
    J=np.array(d['rest'][d['names'].index('upper_arm.'+side)]);Is=I if m>0 else I[:,::-1]
    S_,_,ns=grid(P*[m,1,1],Is,J*[m,1,1],np.eye(3),SL,SH_,H,lambda x,y,z:(z//2,-1,-1))
    out[k]['sh'].append({'o':J.round(5).tolist(),'q':int(m),'lo':SL.tolist(),'h':H,'n':list(ns),'d':enc(S_)})
  Jn=lambda n:np.array(d['rest'][d['names'].index(n)]);bw=lambda *n:(wt*np.isin(jt,[d['names'].index(x) for x in n])).sum(1)
  def part(vk,Jo,m,R,lo,hi,h,front,s=1.):
    """one more grid: vk = which vertices take part, m = -1 mirrors the right side onto the left's frame"""
    T=I[vk[I].any(1)];T=T if m>0 else T[:,::-1];lo,hi=np.array(lo),np.array(hi);S,_,ns=grid(P*[m,1,1]/s,T,Jo*[m,1,1]/s,R,lo,hi,h,front);S=wrist(S,lo,h,WRIST[k]) if k in WRIST and h==.0036 else S;part.S=S;return {**({'s':s} if s!=1 else {}),'o':Jo.round(5).tolist(),'q':int(m),'R':R.round(5).tolist(),'lo':lo.tolist(),'h':h,'n':list(ns),'d':rle(S)}
  al=np.ones(len(P),bool);trunk=bw('upper_arm.L','forearm.L','hand.L','upper_arm.R','forearm.R','hand.R','tail.0','tail.1','tail.2','tail.3')<.5
  if k in NECKFILL:
    cx,cz,rx,rz,y0,y1=NECKFILL[k];trunk&=bw('head','jaw','ear.L','ear.R')<.5;t=np.arange(48)/48*2*np.pi;ys=np.linspace(y0,y1,8);b0=len(P);P_,I_=P,I
    P=np.vstack([P]+[np.c_[cx+rx*np.sin(t),np.full(48,y),cz+rz*np.cos(t)] for y in ys]+[[[cx,y1,cz]]]);q=np.arange(7*48).reshape(7,48);r=np.roll(q,-1,1);top=b0+7*48+np.arange(48)
    I=np.vstack([I]+[np.stack(v,-1).reshape(-1,3)+b0 for v in((q,r,r+48),(q,r+48,q+48))]+[np.stack([top,np.roll(top,-1),np.full(48,len(P)-1)],1)]);trunk=np.r_[trunk,np.ones(len(P)-b0,bool)]
  out[k]['bd']=part(trunk,Jn('neck'),1.,np.eye(3),*box('bd'),.01,lambda x,y,z:(-1,y//2,0))
  if k in NECKFILL:P,I=P_,I_
  out[k]['fa'],out[k]['hd'],out[k]['ft']=[],[],[];HH=[]
  for side,m in(('L',1.),('R',-1.)):
    W=Jn('hand.'+side)*[m,1,1];E_=Jn('forearm.'+side)*[m,1,1];y=unit(W-E_);hv=P[bw('hand.'+side)>.6]*[m,1,1];hv=hv[(hv-W)@y>.03];w,v=np.linalg.eigh(np.cov((hv-hv.mean(0)).T));x=v[:,0]-y*(v[:,0]@y);x=unit(x);x=x if x[0]>0 else -x;F_=np.stack([x,y,np.cross(x,y)],1);av=bw('forearm.'+side,'hand.'+side,'upper_arm.'+side)>.5
    out[k]['fa'].append(part(av,Jn('hand.'+side),m,F_,*box('fa'),.006,lambda x,y,z:(0,y//2,0)));out[k]['hd'].append(part(av,Jn('hand.'+side),m,F_,*box('hd'),.0036,lambda x,y,z:(-1,8,-1),PAW.get(k,1.)));HH.append([part.S,traced(part.S,box('hd')[0].tolist(),.0036,FING[k][m<0],EVEN.get(k,2.)) if k in FING else fingers(part.S,box('hd')[0].tolist(),.0036),box('hd')[0].tolist(),.0036])
    A=Jn('foot.'+side)*[m,1,1];lv=bw('foot.'+side,'shin.'+side)>.5;fv=P[(bw('foot.'+side)>.5)]*[m,1,1];fv=fv[fv[:,1]<.07];q=fv[:,[0,2]]-fv[:,[0,2]].mean(0);w,v=np.linalg.eigh(np.cov(q.T));z=np.array([v[0,1],0,v[1,1]]);z=z if z[2]>0 else -z;F_=np.stack([np.cross([0,1.,0],z),[0,1.,0],z],1);lo_=fv[:,1].min()-A[1]
    e=(fv-A)@F_;print(side,'foot yaw',np.degrees(np.arctan2(z[0],z[2])).round(1),'sole',round(lo_,3),'foot x',e[:,0].min().round(3),e[:,0].max().round(3),'z',e[:,2].min().round(3),e[:,2].max().round(3),'hand',((hv-W)@y).max().round(3))
    out[k]['ft'].append({**part(lv,Jn('foot.'+side),m,F_,[box('ft')[0][0],lo_-.03,box('ft')[0][2]],box('ft')[1],.0085,lambda x,y,z:(0,-1,0)),'sole':round(float(lo_),4)})
  if k not in FING:borrow(HH)
  for i,sd_ in enumerate('LR'):add_weights(out[k],i,sd_,P,bw)
  for q,h_ in zip(out[k]['hd'],HH):q['fg']=[np.round(r,4).tolist() for r in h_[1]]
  tv=P[bw('tail.0','tail.1','tail.2','tail.3')>.6];print('joints',{n:np.round(p,3).tolist() for n,p in zip(d['names'],d['rest'])})
  tail=len(tv)>200 # a stub too short to show carries no tail gear
  tj=[Jn(f'tail.{i}') for i in range(4)];tj.append(tj[3]) if not tail else tj.append(np.array(TIP[k]) if k in TIP else tv[np.argmax((tv-tj[3])@unit(tj[3]-tj[2]))]);C=np.array(tj);kn=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];u=np.linspace(0,kn[-1],40);X=np.stack([np.interp(u,kn,C[:,i]) for i in range(3)],1)
  for _ in range(4*tail):
    dd,ii=cKDTree(X).query(tv);X2=np.array([(tv[ii==i].min(0)+tv[ii==i].max(0))/2 if (ii==i).sum()>12 else X[i] for i in range(40)]);X2=gaussian_filter1d(X2,3,axis=0,mode='nearest');X[1:-1]=X2[1:-1];kn=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];X=np.stack([np.interp(np.linspace(0,kn[-1],40),kn,X[:,i]) for i in range(3)],1)
  if tail:dd,ii=cKDTree(X).query(tv);r=np.array([np.median(dd[ii==i]) if (ii==i).sum()>4 else np.nan for i in range(40)]);g_=~np.isnan(r);r=gaussian_filter1d(np.interp(np.arange(40),np.arange(40)[g_],r[g_]),1.5);out[k]['tl']=np.c_[X,r].round(4).tolist();print('tail',np.c_[X,r][::6].round(3).tolist())
  trunk_weights(out[k],P,bw,jt,wt,d['names'])
  sdf=lambda x,y,z:G[int(round((z-LO[2])/H)),int(round((y-LO[1])/H)),int(round((x-LO[0])/H))]/127*.04
  print(k,'o',O,'nose',out[k]['nose'],'eyes',out[k]['eye'],'n',(nx,ny,nz))
  for z in np.arange(.13,-.3,-.03):
    row=[]
    for x in(-.12,-.09,-.06,-.03,0,.03,.06,.09,.12):
      top=[y for y in g[1] if sdf(x,y,z)<0];row.append(f'{max(top):+.3f}' if top else '  .   ')
    wd=[(max([abs(x) for x in g[0] if x<0 and sdf(x,y,z)<0],default=0),max([x for x in g[0] if x>0 and sdf(x,y,z)<0],default=0)) for y in(-.06,0,.05,.09)]
    print(f' z{z:+.2f} top',*row,' halfwidth y-.06,0,.05,.09',*[f'{a:.2f}/{b:.2f}' for a,b in wd])
# skins that are not in this dump keep what was measured before
import os
if os.path.exists(sys.argv[2]):
  t=open(sys.argv[2]).read();old=json.loads(t[t.index('{'):t.rindex('}')+1]);out={**old,**out}
open(sys.argv[2],'w').write('/* made by tools/skins/gear/headfit.py: the shape of each skin\'s head, for gear that has to fit it */\nconst HEADFIT='+json.dumps(out,separators=(',',':'))+';\n')
