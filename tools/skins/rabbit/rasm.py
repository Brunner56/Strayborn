# rabbit: weights on the straight sculpt -> one game mesh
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
def comp(m):   # connected piece labels inside a mask
    e=m[E].all(1);return cc(coo_matrix((np.ones(e.sum()),(E[e,0],E[e,1])),shape=(n,n)),directed=False)[1]
x,y,z=P.T;r_,g_,b_=C.T;l=C@[.3,.59,.11];mx=C.max(1);ax=np.abs(x)
# the head is grey fur and blonde hair; everything it meets (choker, vest collar) is black
hair=(sm(((r_-b_>.15)&(l>.33)).astype(float),5)>.5)&(z>1.385)&(z<1.68)&(x>-.06)&(y<-.02);hair&=~((z<1.44)&(x<.045))
L=comp(hair);hair&=np.bincount(L)[L]>400;print('hair',hair.sum(),P[hair].min(0).round(3),P[hair].max(0).round(3))
bright=st((sm((l>.2).astype(float),8)-.4)/.25)
line=1.452+y*.33
near=st((.05-np.abs(z-line))/.02);pr=st((z-line)/.02+.5);hd=pr*(1-near)+bright*near
hd[z<1.415]=0;hd[z>1.52]=1;hd[(y<-.105)&(z>1.425)]=1;hd[hair]=1
m=hd>.5;L=comp(m);hd[(L!=L[np.argmax(z)])]=0
hd=np.clip(sm(hd,6),0,1);hd[hair]=1;np.save('hd.npy',hd);np.save('hair.npy',hair)
Hs,Nk,Ch=g('head'),g('neck'),g('chest')
tot=Wl[:,[Hs,Nk,Ch]].sum(1);low=st((.045-(z-line))/.045)*(y>-.10)*(~hair);cn=np.interp(z-line,[-.09,-.03,.02],[.05,.30,.50])*np.interp(tot,[.3,.8],[0,1])
Wh=np.zeros_like(Wl);Wh[:,Hs]=1-.32*low;Wh[:,Nk]=.32*low
Wc=Wl.copy();mv=Wc[:,Hs]+Wc[:,Nk]+Wc[:,Ch];Wc[:,Hs]=0;Wc[:,Nk]=mv*cn;Wc[:,Ch]=mv*(1-cn)
Wl=Wc*(1-hd[:,None])+Wh*hd[:,None]
# arms: below the armpit they are pieces of their own
top=1.236
L=comp(z<top);cn_=np.bincount(L);arm=np.zeros(n,bool)
for c in np.nonzero(cn_>300)[0]:
    s=(L==c)&(z<top)
    if s.any() and ax[s].min()>.12 and z[s].max()>1.1:arm|=s;print('arm',s.sum(),x[s].min().round(3),x[s].max().round(3),z[s].min().round(3))
ua=[i for i,q in enumerate(G) if q.split('.')[0] in('upper_arm','forearm','hand')];no=[i for i in range(len(G)) if i not in ua];kz=st((top-z)/.05)
q=(~arm)*kz;m=Wl[:,ua].sum(1)*q;Wl[:,ua]*=(1-q)[:,None];tw=st((z-1.02)/.14);Wl[:,Ch]+=m*tw;Wl[:,g('spine')]+=m*(1-tw)
q=arm*kz;m=Wl[:,no].sum(1)*q;Wl[:,no]*=(1-q)[:,None];lr=x>0;Wl[lr,g('upper_arm.L')]+=m[lr];Wl[~lr,g('upper_arm.R')]+=m[~lr]
# the armhole of the vest stays on the ribs; the sleeve alone goes up with the arm
q=st((.172-ax)/.022)*st((z-1.18)/.05)*st((1.42-z)/.05)*.6;m=Wl[:,ua].sum(1)*q;Wl[:,ua]*=(1-q)[:,None];Wl[:,Ch]+=m
# left bones never pull the right half, legs stop below the belt
for q in'LR':
    o=(x<-.02) if q=='L' else (x>.02);ii=[i for i,v in enumerate(G) if v.endswith('.'+q)];t=[g(G[i][:-1]+('R' if q=='L' else 'L')) for i in ii];Wl[np.ix_(o,t)]+=Wl[np.ix_(o,ii)];Wl[np.ix_(o,ii)]=0
th=[i for i,q in enumerate(G) if q[:5] in('thigh','shin.','foot.')];bk=st((z-.87)/.07)*(~arm);m=Wl[:,th].sum(1)*bk;Wl[:,th]*=(1-bk)[:,None];Wl[:,g('hips')]+=m
# the wallet hangs as one stiff piece on the thigh it lies against
s=(z<.715)&(z>.57)&(x<-.13);L=comp(s);wal=np.zeros(n,bool)
for c in np.unique(L[s]):
    v=(L==c)&s
    if v.sum()>300 and x[v].max()<-.165 and x[v].min()<-.21:wal|=v
q=wal|((l<.17)&(mx-C.min(1)<.05)&(x<-.185)&(z<.80)&(z>.57)&(ax<.27)&~arm);q=np.clip(sm(q.astype(float),6)*1.6-.3,0,1);print('wallet',(q>.5).sum(),P[q>.5].min(0).round(3),P[q>.5].max(0).round(3));Wl*=(1-q)[:,None];Wl[:,g('thigh.R')]+=q
# loose straps at the knees: stiff on the shin
for s0 in((x>.045)&(x<.100),(x>.185)&(x<.25),(x<-.20)&(x>-.25),(x<-.06)&(x>-.105)):
    s=s0&(z>.35)&(z<.50)&(l<.12)&(r_-g_<.04);s=sm(s.astype(float),4)>.5;print('strap',s.sum());q=np.clip(sm(s.astype(float),5),0,1);i=g('shin.L') if x[s0].mean()>0 else g('shin.R');Wl*=(1-q)[:,None];Wl[:,i]+=q
Wl=np.maximum(Wl,0);Wl/=np.maximum(Wl.sum(1,keepdims=True),1e-9);ok=Wl.sum(1)>.5;print('refilled',(~ok).sum())
if (~ok).any():Wl[~ok]=Wl[ok][cKDTree(P[ok]).query(P[~ok])[1]]
Wl=sm(Wl,6);Wl/=Wl.sum(1,keepdims=True)
names=G+[f'tail.{i}' for i in range(4)]+['ear.L','ear.R'];F=np.zeros((n,len(names)));F[:,:len(G)]=Wl;P0=P.copy()
# ears: long enough to swing a little on their own bones
for q,s in(('L',1),('R',-1)):
    e=st((z-1.635)/.075)*st((s*x-.012)/.02)*hd*(1-np.clip(sm(hair.astype(float),6),0,1));F*=(1-e)[:,None];F[:,names.index('ear.'+q)]+=e;print('ear',(e>.5).sum())
# pom-pom: one ball on the first tail joint
pm=((mx-C.min(1)<.09)&(l>.24)&(y>.075)&(z>.83)&(z<1.03)&(ax<.10)).astype(float);pm=sm(pm,6)>.45;L=comp(pm);pm&=L==np.bincount(L[pm]).argmax();print('pom',pm.sum(),P[pm].min(0).round(3),P[pm].max(0).round(3));np.save('pom.npy',pm)
q=np.clip(sm(pm.astype(float),8),0,1);F*=(1-q)[:,None];F[:,names.index('tail.0')]+=q
# the crease where a sleeve was cut free: iron it and spread the stretch
ln=np.unique(b['lin']);dl=np.minimum(cKDTree(P0[ln]).query(P0)[0]/.012,cKDTree(b['pit']).query(P0)[0]/.030);iron=st(1.5-dl)*(ax>.10)*(z>1.10)*(z<1.31)
for _ in range(60):P+=(A@P-P)*(.6*iron)[:,None]
u_=iron*st((z-1.20)/.03)
for _ in range(25):F+=(A@F-F)*(.6*u_)[:,None]
J=__import__('ast').literal_eval(open('joints.txt').read())
for sd in'LR':
    a,h=np.array(J['forearm.'+sd]),np.array(J['hand.'+sd]);u=(h-a)/np.linalg.norm(h-a);t_=(P0-h)@u;ra=np.linalg.norm(np.cross(P0-h,u),axis=1);fa,ha=names.index('forearm.'+sd),names.index('hand.'+sd);tot=F[:,fa]+F[:,ha];k_=(tot>.5)&(np.abs(t_)<.11)&(ra<.10);w_=st((t_[k_]+.040)/.085);b_l=st((.11-np.abs(t_[k_]))/.04);hw=F[k_,ha]/tot[k_]*(1-b_l)+w_*b_l
    F[k_,ha]=tot[k_]*hw;F[k_,fa]=tot[k_]*(1-hw)
o=np.argsort(-F,1);r=np.take_along_axis(F,o,1);r[:,4:]=0;r/=r.sum(1,keepdims=True);F[:]=0;np.put_along_axis(F,o,r,1);t=np.zeros(n)
np.savez('heat2.npz',P=P.astype('f4'));np.savez('heat2b.npz',P=P0.astype('f4'));np.savez('wts2.npz',F=F.astype('f4'),names=np.array(names),tl=t,coll=1-hd);np.savez('tailc.npz',n0=n,mark=b['rim'],vc=C*255);np.savez('asm.npz',P=P,I=I,C=C*255)
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('low');me.from_pydata(P.tolist(),[],I.tolist());me.uv_layers.new(name='UVMap');me.shade_smooth();ob=bpy.data.objects.new('low',me);bpy.context.collection.objects.link(ob);bpy.ops.wm.save_as_mainfile(filepath='/tmp/w/low2.blend');print('asm',n,len(I))
pal={'head':(230,40,40),'neck':(240,220,40),'chest':(50,190,60),'spine':(40,200,210),'hips':(50,70,230),'shoulder':(150,220,120),'upper_arm':(230,90,200),'forearm':(250,140,30),'hand':(245,245,245),'thigh':(130,60,200),'shin':(90,140,90),'foot':(120,80,40),'tail':(0,0,0),'ear':(255,170,170)}
np.savez('wv.npz',P=P,I=I,C=F@np.array([pal.get(q.split('.')[0],(255,0,255)) for q in names],float))
