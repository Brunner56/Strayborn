# panther: weights on the sculpt (its own tail stays) -> one game mesh
import bpy,numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix,diags
import pkind as k_
b=np.load('body.npz');P,I,C=b['P'].astype(float),b['I'],b['C']/255.;h=np.load('heat.npz');W,G,Q=h['W'],list(h['G']),h['Q'];n=len(P);g=G.index
d,k=cKDTree(Q).query(P,k=6,workers=-1);w=1/(d+2e-3)**2;w/=w.sum(1,keepdims=True);Wl=(W[k]*w[...,None]).sum(1);A=k_.A
st=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def sm(X,it,a=.6):
    for _ in range(it):X=X*(1-a)+(A@X)*a
    return X
x,y,z=P.T;ax=np.abs(x);arm=k_.armr
# the head is all the fur above the clothes; its lower edge at the throat and nape eases into the neck
line=k_.nl;hd=np.clip(sm(k_.head.astype(float),5),0,1);hd[z>1.70]=1
Hs,Nk,Ch=g('head'),g('neck'),g('chest');tot=Wl[:,[Hs,Nk,Ch]].sum(1)
low=st((1.665-z+np.maximum(0,y+.02)*.0)/.10)*(y>-.16);low[(y<-.13)&(z>1.585)]=0
cn=np.interp(z,[1.46,1.55,1.66],[0,.10,.30])*np.interp(tot,[.3,.8],[0,1])
Wh=np.zeros_like(Wl);Wh[:,Hs]=1-.62*low;Wh[:,Nk]=.62*low
Wc=Wl.copy();mv=Wc[:,Hs]+Wc[:,Nk]+Wc[:,Ch];Wc[:,Hs]=0;Wc[:,Nk]=mv*cn;Wc[:,Ch]=mv*(1-cn)
Wl=Wc*(1-hd[:,None])+Wh*hd[:,None]
# below the armpit a sleeve moves with its arm only and the jacket's side with the body only (ppit.py slit them apart)
side=np.where(arm,1,np.where(z<1.34,-1,0));side=np.where(b['side']!=0,b['side'],side);arm=arm|(b['side']==1)
ua=[i for i,q in enumerate(G) if q.split('.')[0] in('upper_arm','forearm','hand')];no=[i for i in range(len(G)) if i not in ua];kz=st((1.352-z)/.05)
q=(side<0)*kz;m=Wl[:,ua].sum(1)*q;Wl[:,ua]*=(1-q)[:,None];tw=st((z-1.08)/.18);Wl[:,Ch]+=m*tw;Wl[:,g('spine')]+=m*(1-tw)
q=(side>0)*kz;m=Wl[:,no].sum(1)*q;Wl[:,no]*=(1-q)[:,None];lr=x>0;Wl[lr,g('upper_arm.L')]+=m[lr];Wl[~lr,g('upper_arm.R')]+=m[~lr]
for q in'LR':
    o=(x<-.02) if q=='L' else (x>.02);ii=[i for i,v in enumerate(G) if v.endswith('.'+q)];t=[g(G[i][:-1]+('R' if q=='L' else 'L')) for i in ii];Wl[np.ix_(o,t)]+=Wl[np.ix_(o,ii)];Wl[np.ix_(o,ii)]=0
# legs stop below the belt; the jacket's skirt follows the hips and only a little of the thighs
th=[i for i,q in enumerate(G) if q[:5] in('thigh','shin.','foot.')];bk=st((z-.93)/.10)*(~arm);bk=np.maximum(bk,(k_.vel&~arm)*.75);m=Wl[:,th].sum(1)*bk;Wl[:,th]*=(1-bk)[:,None];Wl[:,g('hips')]+=m
Wl=np.maximum(Wl,0);Wl/=np.maximum(Wl.sum(1,keepdims=True),1e-9);ok=Wl.sum(1)>.5;print('refilled',(~ok).sum())
if (~ok).any():Wl[~ok]=Wl[ok][cKDTree(P[ok]).query(P[~ok])[1]]
Wl=sm(Wl,6);Wl/=Wl.sum(1,keepdims=True)
# the added links are stiff: each takes the mean weight of the cloth behind it
lk=k_.lk;li=k_.LK['lid'];cl=(~lk)&(ax>.03)&(z<1.0)&~k_.armr&~k_.vel;ci=np.nonzero(cl)[0]
for q in np.unique(li):
    v=np.nonzero(lk)[0][li==q];j=ci[cKDTree(P[ci]).query(P[v].mean(0),40)[1]];Wl[v]=Wl[j].mean(0)
S=np.load('spine.npz');X,tk=S['X'],S['tk'];s=np.linspace(0,1,len(X));dd,kk=cKDTree(X).query(P,workers=-1);sv=s[kk]
t=np.clip(sm((k_.tail&~lk).astype(float),3)*1.4-.2,0,1)
names=G+[f'tail.{i}' for i in range(4)];u=np.interp(sv,tk,np.arange(5));i=np.floor((u-.5).clip(0)).astype(int).clip(0,3);fr=np.clip(u-.5-i,0,1);FT=np.zeros((n,len(names)));r=np.arange(n);FT[r,len(G)+i]+=1-fr;FT[r,len(G)+np.minimum(3,i+1)]+=fr
ro=1-st((sv-.05)/.16);FT*=(1-ro)[:,None];FT[:,g('hips')]+=ro;F=np.zeros((n,len(names)));F[:,:len(G)]=Wl;F=F*(1-t[:,None])+FT*t[:,None];print('tail verts',(t>.5).sum())
P0=P.copy()
# sculpted tufts on the crown and nape stab through hats: melt them, real hair stands there instead
er=1-st((np.minimum(np.linalg.norm(P0-[.098,-.06,1.795],axis=1),np.linalg.norm(P0-[-.098,-.06,1.795],axis=1))-.042)/.025)
cr=(hd>.9)*st((z-1.70)/.05)*(1-er)*st((y+.115)/.05)
for _ in range(110):P+=(A@P-P)*(.7*cr)[:,None]
print('crown lowered mm',np.percentile((P0-P)[cr>.9][:,2]*1e3,[5,50,95,100]).round(1))
ln=np.unique(b['lin']);dl=np.minimum(cKDTree(P0[ln]).query(P0)[0]/.014,cKDTree(b['pit']).query(P0)[0]/.036);iron=st(1.5-dl)*(ax>.13)*(z>1.24)*(z<1.42)
for _ in range(60):P+=(A@P-P)*(.6*iron)[:,None]
u_=iron*st((z-1.31)/.03)
for _ in range(25):F+=(A@F-F)*(.6*u_)[:,None]
J=k_.J
for sd in'LR':
    a,h=np.array(J['forearm.'+sd]),np.array(J['hand.'+sd]);u=(h-a)/np.linalg.norm(h-a);t_=(P0-h)@u;ra=np.linalg.norm(np.cross(P0-h,u),axis=1);fa,ha=names.index('forearm.'+sd),names.index('hand.'+sd);tot=F[:,fa]+F[:,ha];q_=(tot>.5)&(np.abs(t_)<.13)&(ra<.12);w_=st((t_[q_]+.045)/.10);b_l=st((.13-np.abs(t_[q_]))/.05);hw=F[q_,ha]/tot[q_]*(1-b_l)+w_*b_l
    F[q_,ha]=tot[q_]*hw;F[q_,fa]=tot[q_]*(1-hw)
o=np.argsort(-F,1);r=np.take_along_axis(F,o,1);r[:,4:]=0;r/=r.sum(1,keepdims=True);F[:]=0;np.put_along_axis(F,o,r,1)
np.savez('heat2.npz',P=P.astype('f4'));np.savez('heat2b.npz',P=P0.astype('f4'));np.savez('wts2.npz',F=F.astype('f4'),names=np.array(names),tl=t,coll=1-hd);np.savez('tailc.npz',n0=n,mark=b['rim'],vc=C*255);np.savez('asm.npz',P=P,I=I,C=C*255);np.save('hd.npy',hd)
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('low');me.from_pydata(P.tolist(),[],I.tolist());me.uv_layers.new(name='UVMap');me.shade_smooth();ob=bpy.data.objects.new('low',me);bpy.context.collection.objects.link(ob);bpy.ops.wm.save_as_mainfile(filepath='/tmp/w/low2.blend');print('asm',n,len(I))
pal={'head':(230,40,40),'neck':(240,220,40),'chest':(50,190,60),'spine':(40,200,210),'hips':(50,70,230),'shoulder':(150,220,120),'upper_arm':(230,90,200),'forearm':(250,140,30),'hand':(245,245,245),'thigh':(130,60,200),'shin':(90,140,90),'foot':(120,80,40),'tail':(0,0,0)}
np.savez('wv.npz',P=P,I=I,C=F@np.array([pal[q.split('.')[0]] for q in names],float))
