# bind.py dir : close the cuffs, give every vertex its bones and its material
import sys;sys.path.insert(0,'/tmp/sk')
import bpy,numpy as np
from collections import defaultdict
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix,diags
from PIL import Image
from old import load
from cfg import CFG
Image.MAX_IMAGE_PIXELS=None
D=sys.argv[1];c=CFG[D];z=np.load(D+'/cut.npz');P,N,C,I=z['P'].astype(float),z['N'],z['C'].astype(float),z['I'];s=z['s']
old=load(f'/home/user/Strayborn/src/models/{c["animal"]}_punk/body.glb');R=dict(zip(old['names'],old['rest']));names=list(old['names'])
# the cut at the wrist leaves torn teeth: draw them back level. A thin sleeve also narrows and centres on the glove it runs into
if c.get('level'):
  op=old['P'].astype(float)
  for sd in 'LR':
    h=R['hand.'+sd];ax=h-R['forearm.'+sd];ax/=np.linalg.norm(ax);e=c.get('wrist',0.);xs=np.linspace(-.12,e,10)
    def ring(V):
      q=V-h;t=q@ax;m=(np.linalg.norm(q-t[:,None]*ax,axis=1)<.09)&(t>-.12)&(t<.03);return t,m,np.array([(V[k].max(0)+V[k].min(0))/2 if (k:=m&(np.abs(t-x)<.006)).sum()>9 else h+ax*x for x in xs])
    t,m,ce=ring(P);cc_=np.stack([np.interp(t,xs,ce[:,i]) for i in range(3)],1)
    if c.get('tuck'):
      _,_,go=ring(op);gg=np.stack([np.interp(t,xs,go[:,i]) for i in range(3)],1);u=np.clip((t-(e-.07))/.045,0,1);u=(u*u*(3-2*u))[:,None];P[m]=(cc_*(1-u)+gg*u+(P-cc_)*(1-(1-c['tuck'])*u))[m]
    t=(P-h)@ax;lim=e-c['level'];k=m&(t>lim);P[k]-=(t[k]-lim)[:,None]*ax;print('sleeve end mm',(np.linalg.norm((P-(gg if c.get('tuck') else cc_))[k],axis=1)*1e3).mean().round(),'levelled',k.sum())
# cuffs: each open loop round a wrist gets a dark lid set back inside the sleeve
E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);n=len(P);k=E[:,0]*n+E[:,1];kr=E[:,1]*n+E[:,0];bd=E[~np.isin(k,kr)];nx=defaultdict(list)
for a,b in bd:nx[a].append(b)
used=set();VP,VF,VC,lid=[],[],[],0;done_=set()
for a in list(nx):
  if a in used:continue
  lp=[a];used.add(a)
  while True:
    q=[b for b in nx.get(lp[-1],[]) if b not in used]
    if not q:break
    lp.append(q[0]);used.add(q[0])
  lp=np.array(lp);ce=P[lp].mean(0);sd='L' if ce[0]>0 else 'R';h=R['hand.'+sd];ax=h-R['forearm.'+sd];ax/=np.linalg.norm(ax)
  if np.linalg.norm(ce-h)<.13 and len(lp)>8:print('loop',sd,len(lp),(np.linalg.norm(ce-h)*1e3).round(),'width mm',(np.ptp(P[lp],0)*1e3).round())
  if len(lp)<40 or np.linalg.norm(ce-h)>.13:continue
  lid+=1;done_.add(sd);m=len(lp);base=n+sum(len(v) for v in VP);r1=P[lp]*.93+ce*.07-ax*.006;r2=P[lp]*.6+ce*.4-ax*.016;VP.append(np.concatenate([r1,r2,[ce-ax*.018]]));VC.append(np.concatenate([C[lp]*.35,np.full((m+1,3),.03)]))
  j=np.arange(m);jn=(j+1)%m;o=lp;A,B=base,base+m
  VF.append(np.concatenate([np.c_[o[jn],o[j],A+j],np.c_[o[jn],A+j,A+jn],np.c_[A+jn,A+j,B+j],np.c_[A+jn,B+j,B+jn],np.c_[B+jn,B+j,np.full(m,B+m)]]))
# a cuff whose edge came out in pieces gets a loose dark disc just inside it instead
for sd in 'LR':
  if sd in done_ or not c.get('plane'):continue
  h=R['hand.'+sd];ax=h-R['forearm.'+sd];ax/=np.linalg.norm(ax);e1=np.cross(ax,[0,0,1.]);e1/=np.linalg.norm(e1);e2=np.cross(ax,e1);tc=c.get('wrist',0.)-.014;q=P-h;t=q@ax;u,v=q@e1,q@e2;m_=(np.abs(t-tc)<.006)&(np.hypot(u,v)<.09)
  if m_.sum()<20:print('no cuff',sd);continue
  cu,cv=np.median(u[m_]),np.median(v[m_]);an=np.arctan2(v[m_]-cv,u[m_]-cu);rr=np.hypot(u[m_]-cu,v[m_]-cv);M=48;th=np.arange(M)*2*np.pi/M;rad=np.array([np.percentile(rr[np.abs(np.angle(np.exp(1j*(an-t_))))<.25],60) if (np.abs(np.angle(np.exp(1j*(an-t_))))<.25).any() else np.median(rr) for t_ in th])
  for _ in range(4):rad=rad*.5+(np.roll(rad,1)+np.roll(rad,-1))*.25
  base=n+sum(len(x) for x in VP);ring=h+ax*tc+e1*(cu+rad*np.cos(th))[:,None]+e2*(cv+rad*np.sin(th))[:,None];VP.append(np.concatenate([ring,[ring.mean(0)-ax*.006]]));VC.append(np.full((M+1,3),.03));j=np.arange(M);jn=(j+1)%M;F_=np.c_[base+j,base+jn,np.full(M,base+M)];a_,b_,c_=(VP[-1][F_[0]-base]);F_=F_ if np.cross(b_-a_,c_-a_)@ax>0 else F_[:,::-1];VF.append(F_);lid+=1;print('disc',sd,'radius mm',(rad.min()*1e3).round(),(rad.max()*1e3).round())
nb=n
if VP:P=np.concatenate([P]+VP);C=np.concatenate([C]+VC);I=np.concatenate([I]+VF);N=np.concatenate([N,np.zeros((len(P)-n,3))])
n=len(P);print('lids',lid,'verts',n,'faces',len(I))
E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);E=np.concatenate([E,E[:,::-1]]);A=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)).tocsr();A.data[:]=1;A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def sm(X,it,a=.6):
  for _ in range(it):X=X*(1-a)+(A@X)*a
  return X
h=np.load(D+'/heat.npz');G=list(h['G']);d,k=cKDTree(h['Q']).query(P,k=6,workers=-1);w=1/(d+2e-3)**2;w/=w.sum(1,keepdims=True);Wh=(h['W'][k]*w[...,None]).sum(1);W=np.zeros((n,len(names)));
for i,g in enumerate(G):W[:,names.index(g)]=Wh[:,i]
g=names.index;st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def segd(P,a,b):
  v=b-a;t=np.clip((P-a)@v/(v@v),0,1);return np.linalg.norm(P-a-t[:,None]*v,axis=1)
# an arm bone never pulls anything that isn't sleeve: hem, belt and chains hang close by
for sd in 'LR':
  dd=np.minimum(segd(P,R['forearm.'+sd],R['hand.'+sd]),segd(P,R['upper_arm.'+sd],R['forearm.'+sd]));far=st(c.get('arm',.105),c.get('arm',.105)+.02,dd)
  for b in('forearm.','hand.'):W[:,g(b+sd)]*=1-far
  # the cuff rides the forearm: only the last bit gives to the hand
  a=R['forearm.'+sd];hh=R['hand.'+sd];L=np.linalg.norm(hh-a);t=((P-a)@(hh-a))/L**2;mv=W[:,g('hand.'+sd)]*(1-c.get('cuff',.25));W[:,g('hand.'+sd)]-=mv;W[:,g('forearm.'+sd)]+=mv
from sleeve import sleeve
for sd in 'LR':
  S_,E_,H_=R['upper_arm.'+sd],R['forearm.'+sd],R['hand.'+sd];sl=sm(sleeve(P,S_,E_,H_),3);sl=np.clip(sl*1.6-.3,0,1);side=P[:,0]*np.sign(H_[0])>.05;low=st(S_[1]-.17,S_[1]-.27,P[:,1])*side
  ai=[g(x+sd) for x in('upper_arm.','forearm.','hand.')];off=W[:,ai].sum(1)*low*(1-sl);W[:,ai]*=(1-low*(1-sl))[:,None];W[:,g('spine') if 'spine' in names else g('chest')]+=off*st(R['hips'][1]+.12,R['hips'][1]+.2,P[:,1]);W[:,g('hips')]+=off*(1-st(R['hips'][1]+.12,R['hips'][1]+.2,P[:,1]))
  # and the sleeve below the armpit answers to nothing but the arm
  ot=[i for i in range(len(names)) if i not in ai];mv=W[:,ot].sum(1)*low*sl;W[:,ot]*=(1-low*sl)[:,None];te=np.clip(((P-S_)@(E_-S_))/((E_-S_)@(E_-S_)),0,2);W[:,ai[0]]+=mv*(te<1);W[:,ai[1]]+=mv*(te>=1)
# clothing over the hips stays on the hips
hy=R['hips'][1];th=[i for i,x in enumerate(names) if x[:5] in('thigh','shin.')];bk=st(hy+.045,hy+.10,P[:,1])*(P[:,1]<hy+.36);mv=W[:,th].sum(1)*bk;W[:,th]*=(1-bk)[:,None];W[:,g('hips')]+=mv
# webs the generator left between arm and jacket would stretch into rags when the arm lifts: cut them
arms=[g(x+sd) for sd in 'LR' for x in('upper_arm.','forearm.','hand.')];aw=W[:,arms].sum(1)/np.maximum(W.sum(1),1e-9);lowf=P[I][:,:,1].max(1)<R['upper_arm.L'][1]-.17;web=lowf&(np.ptp(aw[I],axis=1)>.42)&(np.abs(P[I][:,:,0]).mean(1)>.1);print('webs cut',web.sum());WEB=web
# a coat's skirt swings from the hips and thighs, never folds at the knee, and its back panel shares the two legs smoothly
# materials: 0 cloth 1 coat 2 fleece 3 leather 4 metal 5 inside
u8=lambda f:np.asarray(Image.open(D+'/'+f))
gm=np.load(D+'/game.npz');orm=u8('orm.png');U=gm['U'];tr=cKDTree(np.load(D+'/fit.npy').astype(float));dd,kk=tr.query(P,k=8,workers=-1);uv=U[kk];px=orm[np.clip((uv[...,1]*4096).astype(int),0,4095),np.clip((uv[...,0]*4096).astype(int),0,4095)].astype(float).mean(1)/255
lum=C@[.3,.59,.11];mx=C.max(1);sat=(mx-C.min(1))/np.maximum(mx,.02);nk=R['neck'];hd=R['head']
r=np.hypot(P[:,0]-nk[0]*.5,P[:,2]-nk[2]-.02);yv=c.get('vee',nk[1]-.09);cw=c.get('crew')
warm=(sat>.35)&(C[:,1]/np.maximum(C[:,0],.02)>.3)&(C[:,0]>.2)
K=np.zeros(n,int);fl=c.get('fleece')
if fl:K[(lum>.5)&(sat<.16)]=2
K[(lum<.17)&(sat<.45)]=3;red=(C[:,0]-np.maximum(C[:,1],C[:,2])>.12)&(C[:,1]<C[:,2]*1.5+.02);gold=(C[:,1]>C[:,2]*1.25)&(C[:,1]>C[:,0]*.6)&(sat>.18)&(lum>.2);ax=np.abs(P[:,0])
# brown boots and belt are leather too
if c.get('brown'):K[(C[:,1]>.45*C[:,0])&(lum<.42)&((P[:,1]<c['brown'][0])|(P[:,1]>c['brown'][1])&(P[:,1]<c['brown'][2]))]=3
if fl:
  from scipy.sparse.csgraph import connected_components
  e_=E[(K[E]==2).all(1)];L_=connected_components(coo_matrix((np.ones(len(e_)),(e_[:,0],e_[:,1])),shape=(n,n)),directed=False)[1];sz_=np.bincount(L_,K==2);sm_=(K==2)&(sz_[L_]<c.get('tuftmin',700));print('small pale patches',sm_.sum());K[sm_]=4
coat=np.zeros(n,bool)
if c.get('coat'):
  # the innermost surface round each leg is the trousers, whatever hangs outside it is the coat
  y0,y1=c['coat'];ks=[]
  for sd in 'LR':
    pt=np.array([R['foot.'+sd],R['shin.'+sd],R['thigh.'+sd]]);cx=np.interp(P[:,1],pt[:,1],pt[:,0]);cz=np.interp(P[:,1],pt[:,1],pt[:,2]);sg=np.sign(pt[0,0]);m=(P[:,1]>y0-.02)&(P[:,1]<y1)&(P[:,0]*sg>-.01);rr=np.hypot(P[:,0]-cx,P[:,2]-cz);an=((np.arctan2(P[:,2]-cz,P[:,0]-cx)+np.pi)/(2*np.pi)*24).astype(int)%24;yy=((P[:,1]-y0+.02)/.02).astype(int).clip(0,60);cell=yy*24+an;mn=np.full(61*24,9.);np.minimum.at(mn,cell[m],rr[m]);coat|=m&((rr>mn[cell]+.022)|(rr>.125))
  h_=coat.astype(float)
  for _ in range(6):h_=h_*.4+(A@h_)*.6
  coat=(h_>.5)&(P[:,1]>y0-.02)
if not fl:
  K[:]=0;tor=(P[:,1]>R['hips'][1]+.13);tee=(ax<.085)&(P[:,2]>R['chest'][2]-.02)
  if c.get('coat'):K[(tor&~((lum>.27)&(sat<.3)&(ax<.12)))|coat|(P[:,1]<.25)|(ax>.235)&(P[:,1]>R['hand.L'][1]-.02)]=3
  elif c.get('denim'):K[(P[:,1]<.27)|(lum<.34)&(C[:,1]>.45*C[:,0])&(sat>.3)&(P[:,1]>.93)&(P[:,1]<1.0)&(ax<.2)|(ax>.235)&(P[:,1]>R['hand.L'][1]-.03)&(sat>.22)&(lum>.05)]=3
  else:K[(tor&(lum>.12)&(ax<.24))|(P[:,1]<.27)]=3
olv=(C[:,1]>C[:,0]*1.03)&(sat>.12)&(P[:,1]<R['hips'][1]+.12)&(P[:,1]>.27) if c.get('olive') else np.zeros(n,bool)
K[olv]=0;gold&=~olv&((C[:,0]>C[:,1]*1.02)|(not c.get('olive')))
if c.get('tee'):K[(P[:,1]>R['hips'][1]+.04)&(ax<c['tee'])&(P[:,2]>R['chest'][2])&(lum<.13)&(sat<.45)]=0
for a_,b_,x0,x1,l0 in c['metal']:
  q=(P[:,1]>a_)&(P[:,1]<b_)&(ax>=x0)&(ax<x1)&~red&(lum>l0)&(sat<.35)&(C[:,2]>c.get('grey',0)*C[:,0])
  if not fl and a_>.5 and b_<1.1 and q.any():
    # faded denim is as pale as a chain, but it is a broad smooth patch where a chain is thin and stands proud
    j=np.nonzero(q)[0];ps=sm(P,40);pr=np.linalg.norm(P-ps,axis=1);t_=cKDTree(P);nb_=t_.query_ball_point(P[j],.016,workers=-1);fr=np.array([q[k].mean() for k in nb_]);rg=np.array([pr[k].mean() for k in nb_]);q[j[(fr>.8)|(rg<.0011)]]=False;print('metal box kept',q.sum(),'of',len(j),'rough',np.percentile(rg,[10,50,90]).round(5))
  K[q]=4
K[gold&(P[:,1]>c['gold'][0])&(P[:,1]<c['gold'][1])&(ax<.27)]=4
if c.get('buckle'):K[(P[:,1]>c['buckle'][0])&(P[:,1]<c['buckle'][1])&(ax<c['buckle'][2])&(lum>.36)&(sat>.12)&(P[:,2]>R['hips'][2])]=4
fur=(P[:,1]>yv)&(P[:,2]>nk[2]-.02)&(np.abs(P[:,0]-nk[0])<(np.full(n,cw) if cw else np.interp(P[:,1],[yv,yv+.03,nk[1]+.02,nk[1]+.09],[.012,.03,.062,.105])))&(r<.12)&(warm|(lum>c['furl'])&(sat<.3) if c['animal']!='wolf' else (lum>c['furl'])&(sat<.35)) if not c.get('nofur') else np.zeros(n,bool)
K[fur]=1;K[nb:]=5
if coat.any():
  sh=0
  for sd in 'LR':
    for b_ in('shin.','foot.'):sh=sh+W[:,g(b_+sd)]*coat;W[:,g(b_+sd)]*=~coat
    
  tl_,tr_=W[:,g('thigh.L')]*coat,W[:,g('thigh.R')]*coat;tt_=tl_+tr_+sh;lf=st(-.12,.12,P[:,0]);bkp=st(R['hips'][2]-.02,R['hips'][2]-.07,P[:,2]);fl_=np.where(tl_+tr_>1e-6,tl_/np.maximum(tl_+tr_,1e-6),lf);fl_=fl_*(1-bkp)+lf*bkp;low=st(R['hips'][1]+.05,R['hips'][1]-.25,P[:,1]);tot=tt_+W[:,g('hips')]*coat;th_=tot*(.10+.62*low);W[coat,g('thigh.L')]=(th_*fl_)[coat];W[coat,g('thigh.R')]=(th_*(1-fl_))[coat];W[coat,g('hips')]=(tot-th_)[coat]
# tidy: majority vote among neighbours
H=np.eye(6)[K]
for _ in range(4):H=H*.5+(A@H)*.5

if fl:
  # a red speck inside the fleece is a painting slip
  h2=(K==2).astype(float)
  for _ in range(14):h2=h2*.4+(A@h2)*.6
  K[(h2>.62)&(K==0)]=2;pk=(P[:,1]>1.27)&(P[:,1]<1.43)&(np.abs(P[:,0])>.07)&(np.abs(P[:,0])<.175)&(P[:,2]>.04)&(h2>.25)&(K==0)&(C@np.array([.3,.59,.11])>.36);print('pink',pk.sum());K[pk]=2;H[:]=np.eye(6)[K]
  for _ in range(4):H=H*.5+(A@H)*.5
K2=H.argmax(1);K=np.where((K==4)|(K2==4)&(H[:,4]<.6),K,K2);K[nb:]=5
# clothes at the neck follow the chest, not the head; the throat fur follows the old throat it runs up into
cl=sm((K!=1).astype(float),6);cl=np.clip(cl*1.5-.25,0,1)
for a,b,q in(('head','neck',1.),('neck','chest',.8)):mv=W[:,g(a)]*cl*q;W[:,g(a)]-=mv;W[:,g(b)]+=mv
# a sleeveless vest stays with the body however the arm swings; only the sleeve under it moves
if c.get('denim'):
  sy=R['upper_arm.L'][1];dn=sm((lum[:n]>.22).astype(float),12)*st(sy-.03,sy-.10,P[:,1])*(np.abs(P[:,0])<.25)*(P[:,1]>R['hips'][1]);ai=[g(x+sd) for sd in 'LR' for x in('upper_arm.','forearm.','hand.')];mv=W[:,ai].sum(1)*dn;W[:,ai]*=(1-dn)[:,None];up=st(R['hips'][1]+.15,R['hips'][1]+.3,P[:,1]);W[:,g('chest')]+=mv*up;W[:,g('spine')]+=mv*(1-up)
# round the armpit the share between sleeve and jacket fades over a few centimetres of cloth, or it creases into shards
if c.get('pit'):
  sy=R['upper_arm.L'][1];pm=st(sy-.40,sy-.33,P[:,1])*st(sy+.02,sy-.04,P[:,1])*st(.08,.115,np.abs(P[:,0]))*st(c['pit']+.04,c['pit'],np.abs(P[:,0]));pm=(pm*.6)[:,None]
  for _ in range(c.get('pitn',320)):W=W*(1-pm)+(A@W)*pm
  # and the crumpled cloth the generator left where the two touched is ironed flat
  pq=pm*st(sy-.02,sy-.09,P[:,1])[:,None]*st(.125,.15,np.abs(P[:,0]))[:,None]*st(.215,.185,np.abs(P[:,0]))[:,None]*(~coat)[:,None];P0_=P.copy()
  for _ in range(c.get('iron',60)):P=P*(1-pq)+(A@P)*pq
  P=P0_+(P-P0_)*(np.clip(.03/np.maximum(np.linalg.norm(P-P0_,axis=1),1e-6),0,1))[:,None]
W=sm(W,4);bad=W.sum(1)<1e-4;W[bad]=W[~bad][cKDTree(P[~bad]).query(P[bad])[1]] if bad.any() else 0;W/=np.maximum(W.sum(1,keepdims=True),1e-9)
hw=old['W'];oj=old['J'];OW=np.zeros((len(hw),len(names)));np.add.at(OW,(np.repeat(np.arange(len(hw)),4),oj.ravel()),hw.ravel());hn=[g('head'),g('neck'),g('jaw')];sel=OW[:,hn].sum(1)>.5;t2=cKDTree(old['P'][sel]);dd,kk=t2.query(P,k=8,workers=-1);T=OW[sel][kk].mean(1);f=st(nk[1]-.01,c['col'][0]-.03,P[:,1])*sm((K==1).astype(float),3);W=W*(1-f[:,None])+T*f[:,None]
if nb<n: # lids turn with their sleeve
  j=cKDTree(P[:nb]).query(P[nb:],4)[1];W[nb:]=W[:nb][j].mean(1)
o=np.argsort(-W,1);r_=np.take_along_axis(W,o,1);r_[:,4:]=0;r_/=r_.sum(1,keepdims=True);F=np.zeros_like(W);np.put_along_axis(F,o,r_,1)
# and whatever still tears when the arms are lifted sideways and forward
WEB2=np.zeros(len(I),bool);l0=np.linalg.norm(P[I]-P[np.roll(I,1,1)],axis=2)
for ax_ in((0,0,1.),(1.,0,0)):
  Q=P*0;ax_=np.array(ax_);tot=np.zeros(n)
  for sd in 'LR':
    S_=R['upper_arm.'+sd];an=np.radians(75)*(np.sign(S_[0]) if ax_[2] else -1);wa=F[:,[g(x+sd) for x in('upper_arm.','forearm.','hand.')]].sum(1);v=P-S_;v=v*np.cos(an)+np.cross(ax_,v)*np.sin(an)+ax_*(v@ax_)[:,None]*(1-np.cos(an));Q+=(v+S_)*wa[:,None];tot+=wa
  Q+=P*(1-tot)[:,None];l1=np.linalg.norm(Q[I]-Q[np.roll(I,1,1)],axis=2);WEB2|=((l1>np.maximum(l0,.002)*5)&(l1>.012)).any(1)
WEB=WEB|WEB2&(P[I][:,:,1].max(1)<R['upper_arm.L'][1]-.10);print('torn faces',WEB2.sum(),'cut',WEB.sum());TI=np.sort(I[WEB],1);I=I[~WEB]
# where sleeve and jacket were one lump there is no surface underneath: close every hole left, in the colour and stuff of its edge
E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);kk_=E[:,0]*n+E[:,1];bd=E[~np.isin(kk_,E[:,1]*n+E[:,0])];nx=defaultdict(list)
for a,b_ in bd:nx[a].append(b_)
used=set();aP,aC,aK,aF,aI=[],[],[],[],[];nn=n;done=0
for a in list(nx):
  while nx.get(a):
    lp=[a];b_=nx[a].pop();
    while b_!=a and nx.get(b_):lp.append(b_);b_=nx[b_].pop()
    if b_!=a or len(lp)<3:continue
    lp=np.array(lp);pe=np.linalg.norm(P[lp]-P[np.roll(lp,1)],axis=1).sum();ce=P[lp].mean(0)
    if pe>.75 or ce[1]>R['neck'][1]-.03:continue
    m=len(lp);RG=max(1,min(4,int(pe/.05)));cc=C[lp].mean(0);cp=sm(C,0)[lp];kd=np.bincount(K[lp],minlength=6).argmax();fc=F[lp].mean(0);prev=lp;j=np.arange(m);jn=(j+1)%m;done+=1;pp=P[lp].copy()
    for q in range(RG):
      t=(q+1)/(RG+1);cur=nn+j;nn+=m;ps=pp*(1-t)+ce*t
      for _ in range(3*q+2):ps=ps*.5+(np.roll(ps,1,0)+np.roll(ps,-1,0))*.25
      aP.append(ps);aC.append(cp*(1-t)+cc*t);aK.append(np.full(m,kd));aF.append(F[lp]*(1-t)+fc*t);aI.append(np.concatenate([np.c_[prev[jn],prev[j],cur[j]],np.c_[prev[jn],cur[j],cur[jn]]]));prev=cur
    aP.append(ce[None]);aC.append(cc[None]);aK.append(np.array([kd]));aF.append(fc[None]);aI.append(np.c_[prev[jn],prev[j],np.full(m,nn)]);nn+=1
if aP:P=np.concatenate([P]+aP);C=np.concatenate([C]+aC);K=np.concatenate([K]+aK);F=np.concatenate([F]+aF);I=np.concatenate([I]+aI)
srt=np.sort(-F,1)[:,3:4];F=np.where(-F<=srt,F,0);F/=F.sum(1,keepdims=True);print('holes closed',done,'verts',nn-n);n=nn
print('kinds',np.bincount(K,minlength=6));X=np.stack([P[:,0],-P[:,2],P[:,1]],1)
np.savez(D+'/heat2.npz',P=X.astype('f4'));np.savez(D+'/wts2.npz',F=F.astype('f4'),names=np.array(names),tl=np.zeros(n));np.savez(D+'/bind.npz',P=P,I=I,C=C,K=K,nb=nb,cut=np.zeros((0,3),int))
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('low');me.from_pydata(X.tolist(),[],I.tolist());me.uv_layers.new(name='UVMap');me.shade_smooth();ob=bpy.data.objects.new('low',me);bpy.context.collection.objects.link(ob);bpy.ops.wm.save_as_mainfile(filepath=f'/tmp/sk/{D}/low2.blend')
