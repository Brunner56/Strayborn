# weights on the straight sculpt (its own tail stays), printed emblems pressed flat -> one game mesh
import bpy,numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix,diags
b=np.load('body.npz');P,I,C=b['P'].astype(float),b['I'],b['C']/255.;h=np.load('heat.npz');W,G,Q=h['W'],list(h['G']),h['Q'];n=len(P);g=G.index
d,k=cKDTree(Q).query(P,k=6,workers=-1);w=1/(d+2e-3)**2;w/=w.sum(1,keepdims=True);Wl=(W[k]*w[...,None]).sum(1)
E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);E=np.concatenate([E,E[:,::-1]]);A=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)).tocsr();A.data[:]=1;A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
st=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def sm(X,it,a=.6):
    for _ in range(it):X=X*(1-a)+(A@X)*a
    return X
x,y,z=P.T;mx=C.max(1);olive=(C[:,1]>C[:,0]*.90)&(C[:,1]>C[:,2]*1.25)&(z>1.27)&(z<1.52)
# scarf and shearling collar hang on the neck and chest, never on the skull
line=1.402+(y+.19)*.42;coll=np.maximum(st((line+.010-z)/.02),sm(olive.astype(float),2));coll=np.clip(sm(coll,5)*1.3-.15,0,1)
def mv(a,b_,q):
    m=Wl[:,g(a)]*q;Wl[:,g(a)]-=m;Wl[:,g(b_)]+=m
mv('head','neck',coll);mv('neck','chest',coll*np.interp(line-z,[0,.03,.09],[.35,.6,.95]))
hd=st((z-line-.004)/.03)*(1-coll);hd=np.maximum(hd,st((-.20-y)/.03)*(z>1.42));m=(Wl[:,g('neck')]+Wl[:,g('chest')])*hd;Wl[:,g('head')]+=m;Wl[:,g('neck')]*=1-hd;Wl[:,g('chest')]*=1-hd
arm=[i for i,q in enumerate(G) if q.split('.')[0] in('forearm','hand')];lim=np.interp(z,[.6,.8,.9,1.0,1.1,1.2],[.27,.25,.22,.195,.169,.13]);tor=(np.abs(x)<lim)&(z>.55);Wl[np.ix_(tor,arm)]=0
hand=(np.abs(x)>lim+.004)&(z>.77)&(z<1.10);non=[i for i,q in enumerate(G) if q.split('.')[0] not in('forearm','hand','upper_arm')];Wl[np.ix_(hand,non)]=0
th=[i for i,q in enumerate(G) if q[:5] in('thigh','shin.')];bk=st((z-.855)/.05)*(z<1.2);m=Wl[:,th].sum(1)*bk;Wl[:,th]*=(1-bk)[:,None];Wl[:,g('hips')]+=m
bad=Wl.sum(1)<1e-3
if bad.any():Wl[bad]=(A@Wl)[bad]
Wl=np.maximum(Wl,0);Wl/=np.maximum(Wl.sum(1,keepdims=True),1e-9);ok=Wl.sum(1)>.5;q=cKDTree(P[ok]).query(P[~ok])[1];Wl[~ok]=Wl[ok][q];print('refilled',(~ok).sum());# below the armpit a sleeve moves with its arm only and the jacket's side with the body only (mpit.py slit them apart)
side=b['side'];ua=[i for i,q in enumerate(G) if q.split('.')[0] in('upper_arm','forearm','hand')];no=[i for i in range(len(G)) if i not in ua];kz=st((1.245-z)/.045)
q=(side<0)*kz;m=Wl[:,ua].sum(1)*q;Wl[:,ua]*=(1-q)[:,None];tw=st((z-1.02)/.14);Wl[:,g('chest')]+=m*tw;Wl[:,g('spine')]+=m*(1-tw)
q=(side>0)*kz;m=Wl[:,no].sum(1)*q;Wl[:,no]*=(1-q)[:,None];lr=x>0;Wl[lr,g('upper_arm.L')]+=m[lr];Wl[~lr,g('upper_arm.R')]+=m[~lr]
Wl=sm(Wl,6);Wl/=Wl.sum(1,keepdims=True)
# tail
S=np.load('spine.npz');X,tk=S['X'],S['tk'];s=np.linspace(0,1,len(X));dd,kk=cKDTree(X).query(P,workers=-1);sv=s[kk]
tan=(C[:,0]>C[:,2]*1.25)&(C[:,0]>C[:,1]*1.04)
t=((dd<.085)&(y>.0)&(z<.94)&(tan|(sv>.45))).astype(float);t[(y>.075)&(z<.93)&(dd<.1)]=1;t=np.clip(sm(t,3)*1.4-.2,0,1)
names=G+[f'tail.{i}' for i in range(4)];u=np.interp(sv,tk,np.arange(5));i=np.floor((u-.5).clip(0)).astype(int).clip(0,3);fr=np.clip(u-.5-i,0,1);FT=np.zeros((n,len(names)));r=np.arange(n);FT[r,len(G)+i]+=1-fr;FT[r,len(G)+np.minimum(3,i+1)]+=fr
ro=1-st((sv-.035)/.14);FT*=(1-ro)[:,None];FT[:,g('hips')]+=ro;F=np.zeros((n,len(names)));F[:,:len(G)]=Wl;F=F*(1-t[:,None])+FT*t[:,None]
print('tail verts',(t>.5).sum(),'ymin',y[t>.5].min())
# printed scorpions stood out like carvings
N=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);nv=np.zeros_like(P)
for q in range(3):np.add.at(nv,I[:,q],N)
nv/=np.maximum(np.linalg.norm(nv,axis=1,keepdims=True),1e-15)
bx=lambda v,a,b_,e:st((v-a)/e)*st((b_-v)/e)
fr_=bx(x,-.075,.075,.012)*bx(z,1.055,1.29,.012)*(y<-.13)*(nv[:,1]<-.3)*(~tan);bk_=bx(x,-.125,.125,.012)*bx(z,1.0,1.255,.012)*(y>-.04)*(nv[:,1]>.3)
flat=np.maximum(fr_,bk_);P0=P.copy()
for _ in range(60):P[:,1]+=(A@P[:,1]-P[:,1])*.6*flat   # straight in and out only: sliding sideways would bend the print
# the crease where a sleeve was cut free is a deep, folded pleat: iron it out and share the stretch over more of the leather, or it opens as dark shreds
# hard sculpted tufts on the crown stab through hats: melt them down to the skull, real hair stands there instead (crest in GROOMS)
cr=st((z-1.578)/.022)*(1-st((np.abs(x+.0147)-.066)/.018))
for _ in range(220):P+=(A@P-P)*(.8*cr)[:,None]
print('crown lowered mm',np.percentile((P0-P)[cr>.9][:,2]*1e3,[5,50,95,100]).round(1))
ln=np.unique(np.r_[b['lin']]);dl=np.minimum(cKDTree(P0[ln]).query(P0)[0]/.014,cKDTree(b['pit']).query(P0)[0]/.036);iron=st(1.5-dl)*(np.abs(x)>.09)*(z>1.1)*(z<1.31)*(~((C.min(1)>.6)))
for _ in range(60):P+=(A@P-P)*(.6*iron)[:,None]
up=iron*st((z-1.205)/.03)
for _ in range(25):F+=(A@F-F)*(.6*up)[:,None]
# the glove's cuff stands off the wrist: both must turn together, by distance along the arm alone, or the gap between them tears when the hand bends
J=lambda nm:np.array(__import__('ast').literal_eval(open('joints.txt').read())[nm])
for sd in'LR':
    a,h=J('forearm.'+sd),J('hand.'+sd);u=(h-a)/np.linalg.norm(h-a);t_=(P-h)@u;ra=np.linalg.norm(np.cross(P-h,u),axis=1);fa,ha=names.index('forearm.'+sd),names.index('hand.'+sd);tot=F[:,fa]+F[:,ha];k_=(tot>.5)&(np.abs(t_)<.13)&(ra<.10);w_=st((t_[k_]+.045)/.10);b_l=st((.13-np.abs(t_[k_]))/.05);hw=F[k_,ha]/tot[k_]*(1-b_l)+w_*b_l
    F[k_,ha]=tot[k_]*hw;F[k_,fa]=tot[k_]*(1-hw)
o=np.argsort(-F,1);r=np.take_along_axis(F,o,1);r[:,4:]=0;r/=r.sum(1,keepdims=True);F[:]=0;np.put_along_axis(F,o,r,1)
np.savez('heat2.npz',P=P.astype('f4'));np.savez('heat2b.npz',P=P0.astype('f4'),flat=flat);np.savez('wts2.npz',F=F.astype('f4'),names=np.array(names),tl=t,coll=coll);np.savez('tailc.npz',n0=n,mark=b['rim'],vc=C*255);np.savez('asm.npz',P=P,I=I,C=C*255)
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('low');me.from_pydata(P.tolist(),[],I.tolist());me.uv_layers.new(name='UVMap');me.shade_smooth();ob=bpy.data.objects.new('low',me);bpy.context.collection.objects.link(ob);bpy.ops.wm.save_as_mainfile(filepath='/tmp/w/low2.blend');print('asm',n,len(I))
