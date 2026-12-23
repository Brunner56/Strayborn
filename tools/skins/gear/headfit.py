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
E={'fox_punk':([[-.0615,1.5205],[.0195,1.5195]],[-.033,1.462,.352],-9.),'wolf_punk':([[-.0896,1.6535],[.001,1.654]],[-.055,1.584,.355],-6.)}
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
unit=lambda v:v/np.linalg.norm(v)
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
  Jn=lambda n:np.array(d['rest'][d['names'].index(n)]);bw=lambda *n:(wt*np.isin(jt,[d['names'].index(x) for x in n])).sum(1)
  def part(vk,Jo,m,R,lo,hi,h,front):
    """one more grid: vk = which vertices take part, m = -1 mirrors the right side onto the left's frame"""
    T=I[vk[I].any(1)];T=T if m>0 else T[:,::-1];lo,hi=np.array(lo),np.array(hi);S,_,ns=grid(P*[m,1,1],T,Jo*[m,1,1],R,lo,hi,h,front);return {'o':Jo.round(5).tolist(),'q':int(m),'R':R.round(5).tolist(),'lo':lo.tolist(),'h':h,'n':list(ns),'d':rle(S)}
  al=np.ones(len(P),bool);trunk=bw('upper_arm.L','forearm.L','hand.L','upper_arm.R','forearm.R','hand.R','tail.0','tail.1','tail.2','tail.3')<.5
  out[k]['bd']=part(trunk,Jn('neck'),1.,np.eye(3),[-.25,-.66,-.24],[.25,.14,.26],.01,lambda x,y,z:(-1,y//2,0));out[k]['fa'],out[k]['hd'],out[k]['ft']=[],[],[]
  for side,m in(('L',1.),('R',-1.)):
    W=Jn('hand.'+side)*[m,1,1];E_=Jn('forearm.'+side)*[m,1,1];y=unit(W-E_);hv=P[bw('hand.'+side)>.6]*[m,1,1];hv=hv[(hv-W)@y>.03];w,v=np.linalg.eigh(np.cov((hv-hv.mean(0)).T));x=v[:,0]-y*(v[:,0]@y);x=unit(x);x=x if x[0]>0 else -x;F_=np.stack([x,y,np.cross(x,y)],1);av=bw('forearm.'+side,'hand.'+side,'upper_arm.'+side)>.5
    out[k]['fa'].append(part(av,Jn('hand.'+side),m,F_,[-.09,-.20,-.09],[.09,.06,.09],.006,lambda x,y,z:(0,y//2,0)));out[k]['hd'].append(part(av,Jn('hand.'+side),m,F_,[-.062,-.03,-.075],[.062,.215,.085],.0042,lambda x,y,z:(0,-1,0)))
    A=Jn('foot.'+side)*[m,1,1];lv=bw('foot.'+side,'shin.'+side)>.5;fv=P[(bw('foot.'+side)>.5)]*[m,1,1];fv=fv[fv[:,1]<.07];q=fv[:,[0,2]]-fv[:,[0,2]].mean(0);w,v=np.linalg.eigh(np.cov(q.T));z=np.array([v[0,1],0,v[1,1]]);z=z if z[2]>0 else -z;F_=np.stack([np.cross([0,1.,0],z),[0,1.,0],z],1);lo_=fv[:,1].min()-A[1]
    e=(fv-A)@F_;print(side,'foot yaw',np.degrees(np.arctan2(z[0],z[2])).round(1),'sole',round(lo_,3),'foot x',e[:,0].min().round(3),e[:,0].max().round(3),'z',e[:,2].min().round(3),e[:,2].max().round(3),'hand',((hv-W)@y).max().round(3))
    out[k]['ft'].append({**part(lv,Jn('foot.'+side),m,F_,[-.13,lo_-.03,-.16],[.13,.30,.27],.0085,lambda x,y,z:(0,-1,0)),'sole':round(float(lo_),4)})
  tj=[Jn(f'tail.{i}') for i in range(4)];tv=P[bw('tail.0','tail.1','tail.2','tail.3')>.6];tj.append(tv[np.argmax((tv-tj[3])@unit(tj[3]-tj[2]))]);C=np.array(tj);kn=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];u=np.linspace(0,kn[-1],40);X=np.stack([np.interp(u,kn,C[:,i]) for i in range(3)],1)
  for _ in range(4):
    dd,ii=cKDTree(X).query(tv);X2=np.array([(tv[ii==i].min(0)+tv[ii==i].max(0))/2 if (ii==i).sum()>12 else X[i] for i in range(40)]);X2=gaussian_filter1d(X2,3,axis=0,mode='nearest');X[1:-1]=X2[1:-1];kn=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];X=np.stack([np.interp(np.linspace(0,kn[-1],40),kn,X[:,i]) for i in range(3)],1)
  dd,ii=cKDTree(X).query(tv);r=np.array([np.median(dd[ii==i]) if (ii==i).sum()>4 else np.nan for i in range(40)]);g_=~np.isnan(r);r=gaussian_filter1d(np.interp(np.arange(40),np.arange(40)[g_],r[g_]),1.5);out[k]['tl']=np.c_[X,r].round(4).tolist();print('tail',np.c_[X,r][::6].round(3).tolist());print('joints',{n:np.round(p,3).tolist() for n,p in zip(d['names'],d['rest'])})
  sdf=lambda x,y,z:G[int(round((z-LO[2])/H)),int(round((y-LO[1])/H)),int(round((x-LO[0])/H))]/127*.04
  print(k,'o',O,'nose',out[k]['nose'],'eyes',out[k]['eye'],'n',(nx,ny,nz))
  for z in np.arange(.13,-.3,-.03):
    row=[]
    for x in(-.12,-.09,-.06,-.03,0,.03,.06,.09,.12):
      top=[y for y in g[1] if sdf(x,y,z)<0];row.append(f'{max(top):+.3f}' if top else '  .   ')
    wd=[(max([abs(x) for x in g[0] if x<0 and sdf(x,y,z)<0],default=0),max([x for x in g[0] if x>0 and sdf(x,y,z)<0],default=0)) for y in(-.06,0,.05,.09)]
    print(f' z{z:+.2f} top',*row,' halfwidth y-.06,0,.05,.09',*[f'{a:.2f}/{b:.2f}' for a,b in wd])
open(sys.argv[2],'w').write('/* made by tools/skins/gear/headfit.py: the shape of each skin\'s head, for gear that has to fit it */\nconst HEADFIT='+json.dumps(out,separators=(',',':'))+';\n')
