# cut.py dir : line the simplified model up with the game skin, take its head and hands off, close the cuffs
import sys;sys.path.insert(0,'/tmp/sk')
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from old import load
from cfg import CFG
D=sys.argv[1];c=CFG[D];z=np.load(D+'/game.npz');f=np.load(D+'/w_f.npy');I=np.fromfile(D+'/lo_i.u32','u4').reshape(-1,3);u,J=np.unique(I,return_inverse=True);I=J.reshape(-1,3);P=z['P'][f[u]].astype(float);C=z['C'][f[u]]/255.;N=z['N'][f[u]].astype(float)
old=load(f'/home/user/Strayborn/src/models/{c["animal"]}_punk/body.glb');R=dict(zip(old['names'],old['rest']));Q=old['P'].astype(float)
yn=R['neck'][1];o=Q[(Q[:,1]<yn)&(np.abs(Q[:,0])<.26)&(Q[:,1]>.05)&~((Q[:,2]<.0)&(Q[:,1]>.25)&(Q[:,1]<.95))];t=cKDTree(o);s=np.zeros(3);s[2]=.16
b=P[(P[:,1]<yn)&(P[:,1]>.05)&(np.abs(P[:,0])<.26)][::7]
for _ in range(40):
  d,k=t.query(b+s,workers=-1);g=d<np.percentile(d,80);e=(o[k]-b-s)[g].mean(0);e[1]=0;s+=e*1.5
print('shift',s.round(4),'fit mm',(np.percentile(d,[50,80])*1e3).round(1))
# sleeves: the generated arms are a little longer than the skin's. Each arm slides along its own line until the sleeve ends at the wrist
def slab(F,y,near):
  q=F[np.abs(F[:,1]-y)<.006][:,[0,2]];g=np.floor(q/.007).astype(int);cells={tuple(x) for x in g};seen={};k=0
  for c0 in cells:
    if c0 in seen:continue
    st=[c0];seen[c0]=k
    while st:
      x=st.pop()
      for dx in(-1,0,1):
        for dz in(-1,0,1):
          v=(x[0]+dx,x[1]+dz)
          if v in cells and v not in seen:seen[v]=k;st.append(v)
    k+=1
  L=np.array([seen[tuple(x)] for x in g]);best=None
  for i in range(k):
    m=q[L==i]
    if len(m)<40 or np.ptp(m[:,0])>.2:continue
    ce=(m.max(0)+m.min(0))/2;d=np.hypot(*(ce-near))
    if best is None or d<best[0]:best=(d,ce)
  return best
GP=z['P'].astype(float)+s;Pa=P+s;ARM=[]
for sd in 'LR':
  S_,E_,H_=R['upper_arm.'+sd].astype(float),R['forearm.'+sd].astype(float),R['hand.'+sd].astype(float);cy=c['cuff_y'];ey=S_[1]+(E_[1]-S_[1])*(S_[1]-cy)/(S_[1]-H_[1])
  w_=slab(GP,cy,H_[[0,2]]);e_=slab(GP,ey,E_[[0,2]]);w1=np.array([w_[1][0],cy,w_[1][1]]);e1=np.array([e_[1][0],ey,e_[1][1]]) if e_ and e_[0]<.08 else E_+(w1-H_)*.5;print(sd,'elbow off mm',((e1-E_)*1e3).round(),'wrist off mm',((w1-H_)*1e3).round());ARM.append((np.sign(H_[0]),S_,e1,w1,E_,H_))
from sleeve import sleeve
from scipy.spatial import cKDTree
def armfit(X):
  X=X.copy()
  for sg,S_,e1,w1,E_,H_ in ARM:
    k=np.nonzero(X[:,0]*sg>.12)[0];q=X[k];lam=[]
    for a_,b_ in((S_,e1),(e1,w1)):v=b_-a_;lam.append(((q-a_)@v/(v@v)))
    d1=np.linalg.norm(q-S_-np.clip(lam[0],0,1)[:,None]*(e1-S_),axis=1);d2=np.linalg.norm(q-e1-np.clip(lam[1],0,3)[:,None]*(w1-e1),axis=1)
    # displacement: nothing at the shoulder, the elbow's at the elbow, the wrist's from there on
    u=np.clip(lam[0],0,1);u2=np.clip(lam[1],0,1);f=np.where((lam[1]>0)&(d2<d1+.01),1,0)[:,None];D1=u[:,None]*(E_-e1);D2=(E_-e1)*(1-u2[:,None])+(H_-w1)*u2[:,None];dsp=D1*(1-f)+D2*f
    m=sleeve(q,S_,e1,w1);T_=cKDTree(q);nb_=T_.query(q,12,workers=-1)[1]
    for _ in range(10):m=.4*m+.6*m[nb_].mean(1)*1.0
    top=np.clip((S_[1]-.06-q[:,1])/.10,0,1);m=m*np.where(q[:,1]>S_[1]-.16,top*top*(3-2*top),1);X[k]=q+dsp*m[:,None]
  return X
np.save(D+'/fit.npy',armfit(GP).astype('f4'));P=armfit(Pa)-s
n=len(P);E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);A=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr();A.data[:]=1
lum=C@[.3,.59,.11];mx=C.max(1);sat=(mx-C.min(1))/np.maximum(mx,.02);hue=(C[:,1]-C[:,2])/np.maximum(mx-C.min(1),.02)
orange=(sat>.4)&(C[:,1]/np.maximum(C[:,0],.02)>.3)&(C[:,0]>.2);dark=(lum<.62)
fz=np.interp(P[:,2],*c['top']);r=np.hypot(P[:,0]-R['neck'][0]*.5,P[:,2]+s[2]-R['neck'][2]-.02)
colm=(r<c['col'][1])&(P[:,1]<c['col'][0])
head=(P[:,1]>fz+.002)&~colm;chin=(P[:,2]>c['chin'][0])&(P[:,1]>c['chin'][1])&(np.abs(P[:,0])<.09)&~((lum>.75)&(P[:,2]<c['chin'][0]+.02)&(np.abs(P[:,0])>.06));head|=chin
tuft=np.zeros(n,bool) if not c['tuft'] else (P[:,1]>fz-.07)&(P[:,1]>c['col'][0]-.03)&(orange if c['tuft']=='orange' else dark&~((sat>.5)))&~colm
if c.get('tuftr'):tuft&=(r<c['tuftr'])&(C[:,1]>.5*C[:,0])
head|=tuft
head|=(np.asarray(A@head.astype(float)).ravel()/np.maximum(np.asarray(A.sum(1)).ravel(),1)>.5)
# hands: the dark glove past the cuff
hand=np.zeros(n,bool);P2=P+s
for sd in 'LR':
  h=R['hand.'+sd];a=R['forearm.'+sd];d=(h-a)/np.linalg.norm(h-a);q=P2-h;tt=q@d;side=np.sign(h[0]);hand|=(P[:,0]*side>.235)&((tt>c.get('wrist',.0)) if c.get('plane') else (tt>-.075)&(C[:,1]>.45*C[:,0])&(sat>.22)&(lum<.7) if c.get('glove')=='brown' else (tt>-.06)&(lum<.30))&(P[:,1]>h[1]-.30)&(np.linalg.norm(q-tt[:,None]*d,axis=1)<.13)
L=connected_components(coo_matrix((np.ones((m:=hand[E].all(1)).sum()),(E[m,0],E[m,1])),shape=(n,n)),directed=False)[1];cnt=np.bincount(L,hand);hand&=cnt[L]>1500
for _ in range(2):hand|=np.asarray(A@hand.astype(float)).ravel()>=4
gone=head|hand;keep=~gone[I].any(1);F=I[keep]
G=connected_components(coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),shape=(n,n)),directed=False)[1];cn=np.bincount(G[F[:,0]],minlength=G.max()+1);small=cn[G[F[:,0]]]<c.get('scrap',400);small|=(F[:,0]<0);print('faces',len(I),'kept',keep.sum(),'scraps',small.sum(),'hands',hand.sum(),'head',head.sum());F=F[~small]
u2=np.unique(F);mp=np.full(n,-1);mp[u2]=np.arange(len(u2));np.savez(D+'/cut.npz',P=P2[u2],N=N[u2],C=C[u2],I=mp[F],s=s,full=P2,fullI=I)
