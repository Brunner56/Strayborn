# weights, new tail, chain end -> one game mesh
import bpy,numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix,diags
rng=np.random.default_rng(4)
b=np.load('body.npz');P,I,C,nb=b['P'].astype(float),b['I'],b['C']/255.,int(b['n0']);h=np.load('heat.npz');W,G,Q=h['W'],list(h['G']),h['Q'];n=len(P);g=G.index
d,k=cKDTree(Q).query(P,k=6,workers=-1);w=1/(d+2e-3)**2;w/=w.sum(1,keepdims=True);Wl=(W[k]*w[...,None]).sum(1)
E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);E=np.concatenate([E,E[:,::-1]]);A=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)).tocsr();A.data[:]=1;A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def sm(X,it,a=.6):
    for _ in range(it):X=X*(1-a)+(A@X)*a
    return X
def b_n(P,I):
    q=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);N=np.zeros_like(P)
    for i in range(3):np.add.at(N,I[:,i],q)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-15)
lum=C@[.3,.59,.11];sat=(C.max(1)-C.min(1))/np.maximum(C.max(1),.02)
face=(P[:,1]<-.19)&(P[:,2]>1.52);skin=(lum>.27)&((sat<.45)|(P[:,1]<-.10)&(np.abs(P[:,0]+.03)<.10))
coll=(((P[:,2]<1.625)&~face&(sm(lum,3)<.25)&(P[:,2]>1.40))|((P[:,2]<1.50)&~((lum>.33)&(sat<.5)&(np.abs(P[:,0]+.02)<.09)&(P[:,2]>1.46)))).astype(float)
coll=np.clip(sm(coll,6)*1.5-.25,0,1)
for a,b_,q in(('head','neck',1.),('neck','chest',.8)):mv=Wl[:,g(a)]*coll*q;Wl[:,g(a)]-=mv;Wl[:,g(b_)]+=mv
# the muzzle, ears and skull are bone: no neck in them
hd=np.clip((P[:,2]-1.60)/.05,0,1)*(1-coll);hd=np.maximum(hd,np.clip((-.20-P[:,1])/.04,0,1)*(P[:,2]>1.53));mv=(Wl[:,g('neck')]+Wl[:,g('chest')])*hd;Wl[:,g('head')]+=mv;Wl[:,g('neck')]*=1-hd;Wl[:,g('chest')]*=1-hd
# belt and jacket hem stay on the hips and spine, never on an arm; the hands never pull hip gear
arm=[i for i,x in enumerate(G) if x.split('.')[0] in('forearm','hand')];tor=np.abs(P[:,0])<np.interp(P[:,2],[.6,.8,.9,1.0,1.1,1.2],[.29,.285,.265,.25,.215,.17]);Wl[np.ix_(tor,arm)]=0
th=[i for i,x in enumerate(G) if x[:5] in('thigh','shin.')];bk=np.clip((P[:,2]-.915)/.04,0,1)*(P[:,2]<1.2);mv=Wl[:,th].sum(1)*bk;Wl[:,th]*=(1-bk)[:,None];Wl[:,g('hips')]+=mv
Wl=sm(Wl,4);Wl/=Wl.sum(1,keepdims=True)
# ---- tail: a closed tube, thin at the root, fullest past the middle, drawn out to a point
S=np.load('spine.npz');X,tk,T=S['X'],S['tk'],S['T'];NR=len(X);s=np.linspace(0,1,NR);NA=40;D=np.gradient(X,axis=0);D/=np.linalg.norm(D,axis=1,keepdims=True);a=np.cross(D,[1.,0,0]);a/=np.linalg.norm(a,axis=1,keepdims=True);c=np.cross(D,a)
from scipy.interpolate import PchipInterpolator as PC
R=PC([0,.08,.3,.55,.75,.9,1],[.020,.040,.068,.080,.062,.030,.004])(s);an=(np.arange(NA)+.5)/NA*2*np.pi
V=X[:,None]+(a[:,None]*np.cos(an)[None,:,None]+c[:,None]*np.sin(an)[None,:,None])*R[:,None,None]
up=(a[:,None]*np.cos(an)[None,:,None]+c[:,None]*np.sin(an)[None,:,None])@np.array([0,.8,.6])   # 1 along the top of the tail
no=rng.normal(size=(NR,NA));from scipy import ndimage as nd
no=nd.gaussian_filter(no,(7,1.1),mode=('nearest','wrap'));no/=no.std();st=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
top,side,end=np.array([.026,.027,.031]),np.array([.085,.086,.092]),np.array([.40,.375,.345])
m=st((up+.25+.18*no)/1.0)[...,None];col=side*(1-m)+top*m;e=st((s[:,None]+.045*no-.60-.10*st(up)) /.20)[...,None];col=col*(1-e)+end*e;col*=(1+.10*nd.gaussian_filter(rng.normal(size=(NR,NA)),(5,.7),mode=('nearest','wrap'))[...,None]*3).clip(.75,1.3)
V=np.concatenate([V.reshape(-1,3),X[[-1]]+D[-1]*.006,X[[0]]]);KC=np.concatenate([col.reshape(-1,3),col[-1].mean(0)[None],col[0].mean(0)[None]])
i,j=np.meshgrid(np.arange(NR-1),np.arange(NA),indexing='ij');p=(i*NA+j).ravel();q=(i*NA+(j+1)%NA).ravel();f=np.concatenate([np.c_[p,q,p+NA],np.c_[q,q+NA,p+NA],[((NR-1)*NA+j,(NR-1)*NA+(j+1)%NA,NR*NA) for j in range(NA)],[((j+1)%NA,j,NR*NA+1) for j in range(NA)]])
if (np.cross(V[f[0,1]]-V[f[0,0]],V[f[0,2]]-V[f[0,0]])@(V[f[0]].mean(0)-X[0]))<0:f=f[:,::-1]
names=G+[f'tail.{i}' for i in range(4)];F=np.zeros((n,len(names)));F[:,:len(G)]=Wl
u=np.r_[np.repeat(np.interp(s,tk,np.arange(5)),NA),4,0];i=np.floor((u-.5).clip(0)).astype(int).clip(0,3);fr=np.clip(u-.5-i,0,1);FT=np.zeros((len(V),len(names)));r=np.arange(len(V));FT[r,len(G)+i]+=1-fr;FT[r,len(G)+np.minimum(3,i+1)]+=fr
ro=st(1-u/.5)*.5;ss=np.r_[np.repeat(s,NA),1,0];FT*=(1-ro)[:,None];FT[:,g('hips')]+=ro
# ---- the last links of the left chain, up to the belt (the sculpt lost them inside the tail)
from scipy.interpolate import CubicSpline
CP=np.array([(.203,-.084,.779),(.172,-.064,.812),(.150,-.044,.835),(.128,-.031,.872),(.112,-.027,.915),(.104,-.029,.958),(.102,-.036,1.0)]);kn=np.r_[0,np.cumsum(np.linalg.norm(np.diff(CP,axis=0),axis=1))];cs=CubicSpline(kn,CP);PIT=.026;N=int(kn[-1]/PIT)+1
LV,LF,LC=[],[],[];nu,nv=28,10
for q in range(N):
    o=cs(q*PIT);t=cs(q*PIT,1);t/=np.linalg.norm(t);x=np.cross(t,[0,1.,0]);x/=np.linalg.norm(x);y=np.cross(t,x);ro_=np.radians(45+90*(q%2));x,y=x*np.cos(ro_)+y*np.sin(ro_),-x*np.sin(ro_)+y*np.cos(ro_)
    A_=np.arange(nu)/nu*2*np.pi;L_,B_=.0142,.0092;cx=np.cos(A_);cy=np.sin(A_);mid=o+t*(L_*np.sign(cx)*np.abs(cx)**.8)[:,None]+x*(B_*np.sign(cy)*np.abs(cy)**.8)[:,None]
    tn=np.roll(mid,-1,0)-np.roll(mid,1,0);tn/=np.linalg.norm(tn,axis=1,keepdims=True);n1=np.cross(tn,y);B=np.arange(nv)/nv*2*np.pi;v=mid[:,None]+(n1[:,None]*np.cos(B)[None,:,None]+y[None,None]*np.sin(B)[None,:,None])*.0041
    a_,b_=np.meshgrid(np.arange(nu),np.arange(nv),indexing='ij');ix=lambda a,b:(a%nu)*nv+(b%nv);f1=np.concatenate([np.c_[ix(a_,b_).ravel(),ix(a_+1,b_).ravel(),ix(a_,b_+1).ravel()],np.c_[ix(a_+1,b_).ravel(),ix(a_+1,b_+1).ravel(),ix(a_,b_+1).ravel()]])
    v=v.reshape(-1,3);ce=np.repeat(mid,nv,0);nn=np.cross(v[f1[:,1]]-v[f1[:,0]],v[f1[:,2]]-v[f1[:,0]]);f1=f1 if (nn*(v[f1].mean(1)-ce[f1].mean(1))).sum()>0 else f1[:,::-1]
    LF.append(f1+len(LV)*nu*nv);LV.append(v);inn=((v-o)@x)*np.sign((ce-o)@x)<np.abs((ce-o)@x);LC.append(np.where(inn[:,None],[.055,.03,.013],[.20,.105,.052])*(1+.25*rng.normal(size=(len(v),1))).clip(.6,1.5))
LV=np.concatenate(LV);LF=np.concatenate(LF);LC=np.concatenate(LC)
nch=len(LV)
# ---- shoulder yoke: the generator smeared its studs; press the panel flat and set real ones
m2=lambda p:np.array([(-.030-(a-650)*.0003868,1.47-(b_-650)*.0003868) for a,b_ in p])
seam=m2([(125,778),(340,738),(420,742),(545,768),(700,760),(850,755),(1000,772),(1160,800)]);topl=m2([(60,612),(290,530),(450,508),(650,504),(900,518),(1040,566),(1240,622)])
from scipy.interpolate import PchipInterpolator as PI
sx=lambda q:PI(*q[np.argsort(q[:,0])].T,extrapolate=True)
lo_,hi_=sx(seam),sx(topl);xl=lambda z_:np.interp(z_,[1.412,1.485],[-.222,-.250]);xr=lambda z_:np.interp(z_,[1.42,1.485],[.170,.197])
back=(P[:,1]>-.10)&(b_n(P,I)[:,1]>.15)
gap=np.minimum.reduce([P[:,2]-lo_(P[:,0]),hi_(P[:,0])-P[:,2],P[:,0]-xl(P[:,2]),xr(P[:,2])-P[:,0]]);yk=np.where(back,np.clip((gap-.0035)/.003,0,1),0)
for _ in range(120):P=P+(A@P-P)*(.6*yk)[:,None]
print('yoke verts',(yk>.5).sum())
ear=((P[:,2]>1.70)&(np.abs(P[:,0]+.045)>.045)&(P[:,1]<-.10)&(sat>.12)).astype(float);ear=np.clip(sm(ear,3)*1.4-.3,0,1);S_=P.copy()
for _ in range(14):S_=S_*.4+(A@S_)*.6
ek=ear*np.clip((np.linalg.norm(P-S_,axis=1)-.0009)/.001,0,1)
for _ in range(3):ek=np.maximum(ek,((A@(ek>.6).astype(float))>.12)*ear)
for _ in range(16):P=P+(A@P-P)*(.7*ek)[:,None]
orn=back*np.maximum(np.clip(np.minimum.reduce([P[:,0]-.088,.113-P[:,0],P[:,2]-1.348,1.431-P[:,2]])/.004,0,1),np.clip(np.minimum.reduce([P[:,0]+.153,-.124-P[:,0],P[:,2]-1.348,1.420-P[:,2]])/.004,0,1))
for _ in range(60):P=P+(A@P-P)*(.6*orn)[:,None]
SV,SF,SC=[],[],[];sn=b_n(P,I);yb=np.nonzero(back)[0];tr=cKDTree(P[yb][:,[0,2]])
for off,dx,r_,ph in((.0105,.0205,.0066,0),(.034,.0205,.0046,.5),(.056,.0205,.0046,0)):
    for x in np.arange(-.23,.21,dx)+ph*dx:
        zz=float(lo_(x))+off
        if zz>hi_(x)-r_-.004 or x<xl(zz)+r_+.004 or x>xr(zz)-r_-.004:continue
        kk=yb[tr.query([x,zz],8)[1]];o=np.array([x,P[kk,1].mean(),zz]);nn=sn[kk].mean(0);nn/=np.linalg.norm(nn);tx=np.cross([0,0,1.],nn);tx/=np.linalg.norm(tx);ty=np.cross(nn,tx)
        rr=np.array([1.0,1.0,.80,.58,.36,.17]);hh=np.array([-.25,.10,.42,.74,1.02,1.20]);t_=np.arange(16)/16*2*np.pi;v=(o+nn*(hh*r_)[:,None,None]+(tx*np.cos(t_)[:,None]+ty*np.sin(t_)[:,None])[None]*(rr*r_)[:,None,None]).reshape(-1,3);v=np.concatenate([v,[o+nn*1.26*r_]])
        a_,b2=np.meshgrid(np.arange(5),np.arange(16),indexing='ij');ix=lambda a,b:a*16+b%16;f1=np.concatenate([np.c_[ix(a_,b2).ravel(),ix(a_,b2+1).ravel(),ix(a_+1,b2).ravel()],np.c_[ix(a_,b2+1).ravel(),ix(a_+1,b2+1).ravel(),ix(a_+1,b2).ravel()],[(80+j,80+(j+1)%16,96) for j in range(16)]])
        fn=np.cross(v[f1[:,1]]-v[f1[:,0]],v[f1[:,2]]-v[f1[:,0]]);f1=f1 if (fn*(v[f1].mean(1)-o)).sum()>0 else f1[:,::-1]
        SF.append(f1+97*len(SV)+nch);SV.append(v);SC.append(np.r_[np.repeat([.05,.30,.42,.44,.46,.46],16),.46][:,None]*np.array([1.03,1,.95]))
print('studs',len(SV));LV=np.concatenate([LV]+SV);LF=np.concatenate([LF]+SF);LC=np.concatenate([LC]+SC)
bo=np.nonzero((P[:,1]>-.16)&(P[:,2]>.7)&(P[:,2]<1.03)&(P[:,0]>.03))[0];dd,jj=cKDTree(P[bo]).query(LV,40);ww=1/(dd+.02)**2;FL=(F[bo][jj]*ww[...,None]).sum(1);FL/=FL.sum(1,keepdims=True);jj=cKDTree(P[yb]).query(LV[nch:],6)[1];FL[nch:]=np.repeat(F[yb][jj].mean(1).reshape(-1,97,F.shape[1]).mean(1),97,0)
nt=len(V);P2=np.concatenate([P,V,LV])
# the sculpted end of that chain is a melted lump: it goes, the new links start inside the last good one
rb=((C[:,0]**(1/2.2)-C[:,2]**(1/2.2))>.10)&(C[:,1]>C[:,2]);cc=P[I].mean(1);lump=(rb[I].sum(1)>=1)&(cc[:,0]>.165)&(cc[:,0]<.209)&(cc[:,1]<-.05)&(cc[:,1]>-.10)&(cc[:,2]<.815)&(cc[:,2]>.774+(cc[:,0]-.178)*.4);print('lump faces',lump.sum());I=I[~lump]
I2=np.concatenate([I,f+n,LF+n+nt]);F=np.concatenate([F,FT,FL]);o=np.argsort(-F,1);r=np.take_along_axis(F,o,1);r[:,4:]=0;r/=r.sum(1,keepdims=True);F[:]=0;np.put_along_axis(F,o,r,1)
tl=np.r_[np.zeros(n),np.ones(nt),np.zeros(len(LV))]
lin=np.concatenate([KC,LC]);rm=np.concatenate([np.tile([255,205,0],(nt,1)),np.tile([255,105,190],(nch,1)),np.tile([255,80,235],(len(LV)-nch,1))])
# seat patch: cloth colour of the trousers round it
gp=C.copy();gp[nb:]=[.115,.115,.118];ref=np.median(C[(yk>.5)&(lum<.2)],0);print('yoke colour',ref);gp=gp*(1-yk[:,None])+(ref.mean()*np.array([1.01,1,.99]))*yk[:,None];gp=gp*(1-orn[:,None])+(ref.mean()*.95*np.array([1.01,1,.99]))*orn[:,None];gs=gp.copy()
for _ in range(10):gs=gs*.4+(A@gs)*.6
gp=gp*(1-ek[:,None])+gs*ek[:,None];mark=np.maximum.reduce([yk,orn,ek,(np.arange(n)>=nb)*1.]);mark=np.maximum(mark,np.clip(sm(mark,1)*1.6,0,1)*(np.arange(n)>=nb-1))
np.savez('heat2.npz',P=P2.astype('f4'));np.savez('wts2.npz',F=F.astype('f4'),names=np.array(names),tl=tl,coll=np.r_[coll,np.zeros(nt+len(LV))]);np.savez('tailc.npz',n0=n,mark=mark,nb=nb,nt=nt,col=lin,rm=rm,vc=np.concatenate([gp,lin.clip(0,1)**(1/2.2)])*255)
np.savez('asm.npz',P=P2,I=I2,C=np.concatenate([gp,lin**(1/2.2)])*255)
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('low');me.from_pydata(P2.tolist(),[],I2.tolist());me.uv_layers.new(name='UVMap');me.shade_smooth();ob=bpy.data.objects.new('low',me);bpy.context.collection.objects.link(ob);bpy.ops.wm.save_as_mainfile(filepath='/tmp/w/low2.blend');print('asm',len(P2),len(I2),'tail',nt,'chain',len(LV))
