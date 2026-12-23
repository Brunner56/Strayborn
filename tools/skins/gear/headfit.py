"""Measure each skin's head so snap-on gear can be sculpted to fit it.
usage: python3 headfit.py dump.json out.js     (dump.json: see README.md)
Writes HEADFIT: for each skin a signed-distance grid of the bare (groomed) head in a tidy frame:
origin midway between the eyes, +x the character's left, +y up, +z the way the face points.
sh holds the same for each clothed shoulder, left then right: origin at the arm joint, +x outward (so one design fits both sides), +y up, +z forward."""
import json,base64,sys,numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import label
# eyes and nose as in GROOMS (groom.js), model rest pose; ear = joints of the two ears
E={'fox_punk':([[-.0615,1.5205],[.0195,1.5195]],[-.033,1.462,.352],-9.),'wolf_punk':([[-.0896,1.6535],[.001,1.654]],[-.055,1.584,.355],-6.),'meerkat_punk':([[-.061,1.5305],[.0395,1.5305]],[-.0147,1.463,.336],0.)}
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
D=json.load(open(sys.argv[1]));H=.008;LO=np.array([-.2,-.16,-.3]);HI=np.array([.2,.26,.14]);out={}
for k,d in D.items():
  f=lambda n,t=np.float32:np.frombuffer(base64.b64decode(d[n]),t)
  P=f('pos').reshape(-1,3).astype(float);N=f('nrm').reshape(-1,3).astype(float);jt=f('jt').reshape(-1,4).astype(int);wt=f('wt').reshape(-1,4);I=f('idx',np.uint32).reshape(-1,3)
  e,n,yaw=E[k];ex,ey=np.mean([q[0] for q in e]),np.mean([q[1] for q in e]);ez=np.mean([P[(abs(P[:,0]-a)<.006)&(abs(P[:,1]-b)<.006)&(P[:,2]>.1)][:,2].max() for a,b in e]);O=np.array([ex,ey,ez])
  c,s=np.cos(np.radians(yaw)),np.sin(np.radians(yaw));R=np.array([[c,0,s],[0,1,0],[-s,0,c]]) # local -> rest
  G,g,(nx,ny,nz)=grid(P,I,O,R,LO,HI,H,lambda x,y,z:(-1,-1,x//2));enc=lambda G:base64.b64encode(G.tobytes()).decode()
  loc=lambda p:((np.array(p)-O)@R).round(4).tolist()
  out[k]={'o':O.round(5).tolist(),'yaw':yaw,'lo':LO.tolist(),'h':H,'n':[nx,ny,nz],'nose':loc(n),'eye':[loc([*a,ez]) for a in e],'d':enc(G)}
  # shoulders: mirrored so that +x always points away from the body
  SL,SH_=np.array([-.12,-.2,-.14]),np.array([.16,.12,.14]);out[k]['sh']=[]
  for side,m in(('L',1.),('R',-1.)):
    J=np.array(d['rest'][d['names'].index('upper_arm.'+side)]);Is=I if m>0 else I[:,::-1]
    S_,_,ns=grid(P*[m,1,1],Is,J*[m,1,1],np.eye(3),SL,SH_,H,lambda x,y,z:(z//2,-1,-1))
    out[k]['sh'].append({'o':J.round(5).tolist(),'q':int(m),'lo':SL.tolist(),'h':H,'n':list(ns),'d':enc(S_)})
  sdf=lambda x,y,z:G[int(round((z-LO[2])/H)),int(round((y-LO[1])/H)),int(round((x-LO[0])/H))]/127*.04
  print(k,'o',O,'nose',out[k]['nose'],'eyes',out[k]['eye'],'n',(nx,ny,nz))
  for z in np.arange(.13,-.3,-.03):
    row=[]
    for x in(-.12,-.09,-.06,-.03,0,.03,.06,.09,.12):
      top=[y for y in g[1] if sdf(x,y,z)<0];row.append(f'{max(top):+.3f}' if top else '  .   ')
    wd=[(max([abs(x) for x in g[0] if x<0 and sdf(x,y,z)<0],default=0),max([x for x in g[0] if x>0 and sdf(x,y,z)<0],default=0)) for y in(-.06,0,.05,.09)]
    print(f' z{z:+.2f} top',*row,' halfwidth y-.06,0,.05,.09',*[f'{a:.2f}/{b:.2f}' for a,b in wd])
open(sys.argv[2],'w').write('/* made by tools/skins/gear/headfit.py: the shape of each skin\'s head, for gear that has to fit it */\nconst HEADFIT='+json.dumps(out,separators=(',',':'))+';\n')
