# bear: weights on the straight sculpt (no tail) -> one game mesh
import bpy,numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import connected_components as cc
b=np.load('body.npz');P,I,C=b['P'].astype(float),b['I'],b['C']/255.;h=np.load('heat.npz');W,G,Q=h['W'],list(h['G']),h['Q'];n=len(P);g=G.index
d,k=cKDTree(Q).query(P,k=6,workers=-1);w=1/(d+2e-3)**2;w/=w.sum(1,keepdims=True);Wl=(W[k]*w[...,None]).sum(1)
E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);E=np.concatenate([E,E[:,::-1]]);A=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)).tocsr();A.data[:]=1;A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
st=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def sm(X,it,a=.6):
    for _ in range(it):X=X*(1-a)+(A@X)*a
    return X
x,y,z=P.T;r_,g_,b_=C.T;l=C@[.3,.59,.11];mx=C.max(1);ax=np.abs(x)
# head fur is brown (red over green a little, blue lowest); the flannel collar is crimson and near-black, the vest and shirt are grey-black
brown=((r_/np.maximum(g_,.01)<1.75)&(r_/np.maximum(g_,.01)>1.06)&(r_-b_>.07)&(l>.10)).astype(float)
line=1.551+y*.52
fur=sm(brown,14);fur=st((fur-.32)/.3)
near=st((.085-np.abs(z-line))/.03);pr=st((z-line)/.02+.5);hd=pr*(1-near)+fur*near
hd[(z<1.40)|((z<1.47)&(ax>.13))]=0;hd[z>1.66]=1;hd[(y<-.24)&(z>1.44)]=1
# only fur that hangs together with the head counts
m=(hd>.5)[E].all(1);_,L=cc(coo_matrix((np.ones(m.sum()),(E[m,0],E[m,1])),shape=(n,n)),directed=False);hd[(L!=L[np.argmax(z)])&(z<1.66)]=0
hd=np.clip(sm(hd,8),0,1);np.save('hd.npy',hd)
Hs,Nk,Ch=g('head'),g('neck'),g('chest');up=Wl[:,[Hs,Nk]].sum(1)
# clothes at the neck: chest, a little neck at the very top of the collar; fur: head, easing into the neck at its lower edge
tot=Wl[:,[Hs,Nk,Ch]].sum(1);low=st((.055-(z-line))/.055)*(y>-.21);cn=np.interp(z-line,[-.09,-.03,.02],[.05,.22,.40])*np.interp(tot,[.3,.8],[0,1])
sh_=[g('shoulder.L'),g('shoulder.R')]
z0=st((z-1.40)/.06)
Wh=np.zeros_like(Wl);Wh[:,Hs]=1-.32*low;Wh[:,Nk]=.32*low
Wc=Wl.copy();mv=Wc[:,Hs]+Wc[:,Nk]+Wc[:,Ch];Wc[:,Hs]=0;Wc[:,Nk]=mv*cn;Wc[:,Ch]=mv*(1-cn)
Wl=Wc*(1-hd[:,None])+Wh*hd[:,None]
# arms: below the armpit they are pieces of their own
m=(z<1.262)[E].all(1);_,L=cc(coo_matrix((np.ones(m.sum()),(E[m,0],E[m,1])),shape=(n,n)),directed=False);cn_=np.bincount(L);arm=np.zeros(n,bool)
for c in np.nonzero(cn_>300)[0]:
    s=(L==c)
    if ax[s].min()>.20 and z[s].max()>1.1:arm|=s;print('arm',s.sum(),x[s].min().round(3),x[s].max().round(3),z[s].min().round(3))
ua=[i for i,q in enumerate(G) if q.split('.')[0] in('upper_arm','forearm','hand')];no=[i for i in range(len(G)) if i not in ua];kz=st((1.262-z)/.05)
q=(~arm)*kz;m=Wl[:,ua].sum(1)*q;Wl[:,ua]*=(1-q)[:,None];tw=st((z-1.0)/.16);Wl[:,Ch]+=m*tw;Wl[:,g('spine')]+=m*(1-tw)
q=arm*kz;m=Wl[:,no].sum(1)*q;Wl[:,no]*=(1-q)[:,None];lr=x>0;Wl[lr,g('upper_arm.L')]+=m[lr];Wl[~lr,g('upper_arm.R')]+=m[~lr]
# the armhole of the vest stays on the ribs; the sleeve alone goes up with the arm
q=st((.243-ax)/.02)*st((z-1.20)/.05)*st((1.47-z)/.05)*.6;m=Wl[:,ua].sum(1)*q;Wl[:,ua]*=(1-q)[:,None];Wl[:,Ch]+=m
# left bones never pull the right half, legs stop below the belt
for q in'LR':
    o=(x<-.02) if q=='L' else (x>.02);ii=[i for i,v in enumerate(G) if v.endswith('.'+q)];t=[g(G[i][:-1]+('R' if q=='L' else 'L')) for i in ii];Wl[np.ix_(o,t)]+=Wl[np.ix_(o,ii)];Wl[np.ix_(o,ii)]=0
th=[i for i,q in enumerate(G) if q[:5] in('thigh','shin.','foot.')];bk=st((z-.80)/.09)*(~arm);m=Wl[:,th].sum(1)*bk;Wl[:,th]*=(1-bk)[:,None];Wl[:,g('hips')]+=m
# the vest rides the ribs, its hem and the shirt tail follow the hips; belt and waistband the hips alone
Wl=np.maximum(Wl,0);Wl/=np.maximum(Wl.sum(1,keepdims=True),1e-9);ok=Wl.sum(1)>.5;print('refilled',(~ok).sum())
if (~ok).any():Wl[~ok]=Wl[ok][cKDTree(P[ok]).query(P[~ok])[1]]
Wl=sm(Wl,6);Wl/=Wl.sum(1,keepdims=True)
names=G+[f'tail.{i}' for i in range(4)];F=np.zeros((n,len(names)));F[:,:len(G)]=Wl;P0=P.copy()
# sculpted tufts on the crown stab through hats: melt them, real hair stands there instead
er=1-st((np.minimum(np.linalg.norm(P0-[.128,-.10,1.765],axis=1),np.linalg.norm(P0-[-.128,-.10,1.765],axis=1))-.045)/.03)
cr=hd*st((z-1.60)/.09)*(1-er)*st((y+.215)/.04)
for _ in range(110):P+=(A@P-P)*(.7*cr)[:,None]
print('crown lowered mm',np.percentile((P0-P)[cr>.9][:,2]*1e3,[5,50,95,100]).round(1))
# the crease where a sleeve was cut free: iron it and spread the stretch
ln=np.unique(b['lin']);dl=np.minimum(cKDTree(P0[ln]).query(P0)[0]/.014,cKDTree(b['pit']).query(P0)[0]/.036);iron=st(1.5-dl)*(ax>.17)*(z>1.12)*(z<1.34)
for _ in range(60):P+=(A@P-P)*(.6*iron)[:,None]
u_=iron*st((z-1.23)/.03)
for _ in range(25):F+=(A@F-F)*(.6*u_)[:,None]
J=__import__('ast').literal_eval(open('joints.txt').read())
for sd in'LR':
    a,h=np.array(J['forearm.'+sd]),np.array(J['hand.'+sd]);u=(h-a)/np.linalg.norm(h-a);t_=(P0-h)@u;ra=np.linalg.norm(np.cross(P0-h,u),axis=1);fa,ha=names.index('forearm.'+sd),names.index('hand.'+sd);tot=F[:,fa]+F[:,ha];k_=(tot>.5)&(np.abs(t_)<.13)&(ra<.13);w_=st((t_[k_]+.045)/.10);b_l=st((.13-np.abs(t_[k_]))/.05);hw=F[k_,ha]/tot[k_]*(1-b_l)+w_*b_l
    F[k_,ha]=tot[k_]*hw;F[k_,fa]=tot[k_]*(1-hw)
o=np.argsort(-F,1);r=np.take_along_axis(F,o,1);r[:,4:]=0;r/=r.sum(1,keepdims=True);F[:]=0;np.put_along_axis(F,o,r,1);t=np.zeros(n)
np.savez('heat2.npz',P=P.astype('f4'));np.savez('heat2b.npz',P=P0.astype('f4'));np.savez('wts2.npz',F=F.astype('f4'),names=np.array(names),tl=t,coll=1-hd);np.savez('tailc.npz',n0=n,mark=b['rim'],vc=C*255);np.savez('asm.npz',P=P,I=I,C=C*255)
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('low');me.from_pydata(P.tolist(),[],I.tolist());me.uv_layers.new(name='UVMap');me.shade_smooth();ob=bpy.data.objects.new('low',me);bpy.context.collection.objects.link(ob);bpy.ops.wm.save_as_mainfile(filepath='/tmp/w/low2.blend');print('asm',n,len(I))
# picture of the bones: red head, yellow neck, green chest, cyan spine, blue hips, pink upper arm, orange forearm, white hand
pal={'head':(230,40,40),'neck':(240,220,40),'chest':(50,190,60),'spine':(40,200,210),'hips':(50,70,230),'shoulder':(150,220,120),'upper_arm':(230,90,200),'forearm':(250,140,30),'hand':(245,245,245),'thigh':(130,60,200),'shin':(90,140,90),'foot':(120,80,40),'tail':(0,0,0)}
np.savez('wv.npz',P=P,I=I,C=F@np.array([pal[q.split('.')[0]] for q in names],float))
