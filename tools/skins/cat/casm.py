# cat: weights on the sculpt (its own tail stays) -> one game mesh
import bpy,numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc
import ckind as k_
b=np.load('body.npz');P,I,C=b['P'].astype(float),b['I'],b['C']/255.;h=np.load('heat.npz');W,G,Q=h['W'],list(h['G']),h['Q'];n=len(P);g=G.index
d,k=cKDTree(Q).query(P,k=6,workers=-1);w=1/(d+2e-3)**2;w/=w.sum(1,keepdims=True);Wl=(W[k]*w[...,None]).sum(1);A=k_.A
st=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def sm(X,it,a=.6):
    for _ in range(it):X=X*(1-a)+(A@X)*a
    return X
x,y,z=P.T;ax=np.abs(x);arm=k_.arm
hd=np.clip(sm(k_.head.astype(float),5),0,1);hd[z>1.50]=1;hd[k_.hair]=1
Hs,Nk,Ch=g('head'),g('neck'),g('chest');tot=Wl[:,[Hs,Nk,Ch]].sum(1)
low=st((1.520-z)/.06)*(y>-.10)*(~k_.hair)
cn=np.interp(z,[1.37,1.42,1.46,1.50],[.05,.35,.60,.65])*np.interp(tot,[.3,.8],[0,1])*np.where(k_.neck,1,.25)
Wh=np.zeros_like(Wl);Wh[:,Hs]=1-.45*low;Wh[:,Nk]=.45*low
Wc=Wl.copy();mv=Wc[:,Hs]+Wc[:,Nk]+Wc[:,Ch];Wc[:,Hs]=0;Wc[:,Nk]=mv*cn;Wc[:,Ch]=mv*(1-cn)
Wl=Wc*(1-hd[:,None])+Wh*hd[:,None]
side=np.where(arm,1,np.where(z<1.25,-1,0));side=np.where(b['side']!=0,b['side'],side)
ua=[i for i,q in enumerate(G) if q.split('.')[0] in('upper_arm','forearm','hand')];no=[i for i in range(len(G)) if i not in ua];kz=st((1.262-z)/.05)
q=(side<0)*kz;m=Wl[:,ua].sum(1)*q;Wl[:,ua]*=(1-q)[:,None];tw=st((z-1.02)/.16);Wl[:,Ch]+=m*tw;Wl[:,g('spine')]+=m*(1-tw)
q=(side>0)*kz;m=Wl[:,no].sum(1)*q;Wl[:,no]*=(1-q)[:,None];lr=x>0;Wl[lr,g('upper_arm.L')]+=m[lr];Wl[~lr,g('upper_arm.R')]+=m[~lr]
# the sleeveless vest sits on the ribs and shoulders; only the arm inside its hole goes up
v_=sm(((k_.vest|k_.spk|k_.patch)&~arm).astype(float),3)*st((z-1.20)/.05)*.62
for sd in'LR':
    ii=[g(q+'.'+sd) for q in('upper_arm','forearm','hand')];m=Wl[:,ii].sum(1)*v_;Wl[:,ii]*=(1-v_)[:,None];Wl[:,g('shoulder.'+sd)]+=m
for q in'LR':
    o=(x<-.02) if q=='L' else (x>.02);ii=[i for i,v in enumerate(G) if v.endswith('.'+q)];t=[g(G[i][:-1]+('R' if q=='L' else 'L')) for i in ii];Wl[np.ix_(o,t)]+=Wl[np.ix_(o,ii)];Wl[np.ix_(o,ii)]=0
th=[i for i,q in enumerate(G) if q[:5] in('thigh','shin.','foot.')];bk=st((z-.88)/.09)*(~arm);m=Wl[:,th].sum(1)*bk;Wl[:,th]*=(1-bk)[:,None];Wl[:,g('hips')]+=m
# the belt is one stiff ring
bl=((k_.leg|k_.buck)&(z>.955)&~arm).astype(float)*.8;Wl*=(1-bl)[:,None];Wl[:,g('hips')]+=bl
Wl=np.maximum(Wl,0);Wl/=np.maximum(Wl.sum(1,keepdims=True),1e-9);ok=Wl.sum(1)>.5;print('refilled',(~ok).sum())
if (~ok).any():Wl[~ok]=Wl[ok][cKDTree(P[ok]).query(P[~ok])[1]]
Wl=sm(Wl,6);Wl/=Wl.sum(1,keepdims=True)
# chains lie on the cloth behind them and keep their links stiff
ci=np.nonzero(k_.cloth)[0];ch=np.nonzero(k_.chain)[0];kk=cKDTree(P[ci]).query(P[ch],60)[1];Wx=Wl[ci][kk].mean(1);t=cKDTree(P[ch])
for _ in range(2):Wx=np.array([Wx[j].mean(0) for j in t.query_ball_point(P[ch],.012)])
mk=np.zeros(n);mk[ch]=1;mk=np.clip(sm(mk,3)*1.5,0,1);Wf=Wl.copy();Wf[ch]=Wx
for _ in range(6):Wf=np.where(k_.chain[:,None],Wf,A@Wf)
Wl=Wl*(1-mk[:,None])+Wf*mk[:,None]
# each spike and claw is stiff
for m_ in(k_.spk,k_.claw):
    e=k_.E[m_[k_.E].all(1)];L=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),directed=False)[1];base=np.nonzero(~m_&~k_.hair)[0];tb=cKDTree(P[base])
    for c in np.unique(L[m_]):
        v=np.nonzero((L==c)&m_)[0]
        if len(v)>8:Wl[v]=Wl[base[tb.query(P[v].mean(0),30)[1]]].mean(0)
S=np.load('spine.npz');X,tk=S['X'],S['tk'];s=np.linspace(0,1,len(X));dd,kk=cKDTree(X).query(P,workers=-1);sv=s[kk]
t=np.clip(sm(k_.tail.astype(float),3)*1.4-.2,0,1)
names=G+[f'tail.{i}' for i in range(4)]+['ear.L','ear.R'];u=np.interp(sv,tk,np.arange(5));i=np.floor((u-.5).clip(0)).astype(int).clip(0,3);fr=np.clip(u-.5-i,0,1);FT=np.zeros((n,len(names)));r=np.arange(n);FT[r,len(G)+i]+=1-fr;FT[r,len(G)+np.minimum(3,i+1)]+=fr
ro=1-st((sv-.05)/.16);FT*=(1-ro)[:,None];FT[:,g('hips')]+=ro;F=np.zeros((n,len(names)));F[:,:len(G)]=Wl;F=F*(1-t[:,None])+FT*t[:,None];print('tail verts',(t>.5).sum())
P0=P.copy()
for q,s_ in(('L',1),('R',-1)):
    e=sm(((s_*x>.055)&(z>1.62)&k_.face&(y>-.11)).astype(float),6)*st((z-1.635)/.055)*st((s_*x-.07)/.03)*(~k_.hair);F*=(1-e)[:,None];F[:,names.index('ear.'+q)]+=e;print('ear',(e>.5).sum())
# the sculpted tufts of the crown would stab through every hat: melt them, the long strands stand there instead
cr=k_.hair*st((z-1.655)/.03)*st((y+.115)/.04)
for _ in range(140):P+=(A@P-P)*(.7*cr)[:,None]
print('crown lowered mm',np.percentile((P0-P)[cr>.9][:,2]*1e3,[5,50,95,100]).round(1),'top',P[k_.hair][:,2].max())
# pleats the generator drew under the choker: plain fur of the throat
fn=sm(k_.fur_n.astype(float),2);fn=st((fn-.3)/.6)
for _ in range(120):P+=(A@P-P)*(.7*fn)[:,None]
ln=np.unique(b['lin']);dl=np.minimum(cKDTree(P0[ln]).query(P0)[0]/.010,cKDTree(b['pit']).query(P0)[0]/.022);iron=st(1.4-dl)*(ax>.10)*(z>1.19)*(z<1.30)
for _ in range(40):P+=(A@P-P)*(.6*iron)[:,None]
u_=iron*st((z-1.235)/.03)
for _ in range(25):F+=(A@F-F)*(.6*u_)[:,None]
J=k_.J
for sd in'LR':
    a,h=np.array(J['forearm.'+sd]),np.array(J['hand.'+sd]);u=(h-a)/np.linalg.norm(h-a);t_=(P0-h)@u;ra=np.linalg.norm(np.cross(P0-h,u),axis=1);fa,ha=names.index('forearm.'+sd),names.index('hand.'+sd);tot=F[:,fa]+F[:,ha];q_=(tot>.5)&(np.abs(t_)<.12)&(ra<.10);w_=st((t_[q_]+.042)/.09);b_l=st((.12-np.abs(t_[q_]))/.045);hw=F[q_,ha]/tot[q_]*(1-b_l)+w_*b_l
    F[q_,ha]=tot[q_]*hw;F[q_,fa]=tot[q_]*(1-hw)
o=np.argsort(-F,1);r=np.take_along_axis(F,o,1);r[:,4:]=0;r/=r.sum(1,keepdims=True);F[:]=0;np.put_along_axis(F,o,r,1)
np.savez('heat2.npz',P=P.astype('f4'));np.savez('heat2b.npz',P=P0.astype('f4'));np.savez('wts2.npz',F=F.astype('f4'),names=np.array(names),tl=t,coll=1-hd);np.savez('tailc.npz',n0=n,mark=b['rim'],vc=C*255);np.savez('asm.npz',P=P,I=I,C=C*255);np.save('hd.npy',hd);np.save('hair.npy',k_.hair)
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('low');me.from_pydata(P.tolist(),[],I.tolist());me.uv_layers.new(name='UVMap');me.shade_smooth();ob=bpy.data.objects.new('low',me);bpy.context.collection.objects.link(ob);bpy.ops.wm.save_as_mainfile(filepath='/tmp/w/low2.blend');print('asm',n,len(I),len(me.polygons))
pal={'head':(230,40,40),'neck':(240,220,40),'chest':(50,190,60),'spine':(40,200,210),'hips':(50,70,230),'shoulder':(150,220,120),'upper_arm':(230,90,200),'forearm':(250,140,30),'hand':(245,245,245),'thigh':(130,60,200),'shin':(90,140,90),'foot':(120,80,40),'tail':(20,20,20),'ear':(255,170,170)}
np.savez('wv.npz',P=P0,I=I,C=F@np.array([pal[q.split('.')[0]] for q in names],float))
