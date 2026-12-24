# panther: what every point of the mesh is. 0 cloth, 1 coat, 3 leather, 4 metal, 5 lining, 6 short finger fur, 10 velvet (takes the jacket colours)  -> kind.npz
import numpy as np
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import connected_components as cc,dijkstra
from scipy.spatial import cKDTree
b=np.load('body.npz');P,I,C=b['P'].astype(float),b['I'],b['C']/255.;n=len(P);t_=np.load('trm.npz');R,M=[np.r_[t_[q].astype(float)[:int(np.load('links.npz')['n0'])],np.full(n-int(np.load('links.npz')['n0']),v)] for q,v in(('R',118.),('M',207.))]
E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);E=np.concatenate([E,E[:,::-1]]);A=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)).tocsr();A.data[:]=1;A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def sm(X,it):
    X=X.astype(float)
    for _ in range(it):X=X*.4+(A@X)*.6
    return X
def comp(m,k):   # only pieces of at least k vertices
    e=E[m[E].all(1)];_,L=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),directed=False);return m&(np.bincount(L)[L]>=k)
x,y,z=P.T;ax=np.abs(x);S=sm(C,2);r,g,bl=S.T;l=S@[.3,.59,.11];mx=S.max(1);sat=(mx-S.min(1))/np.maximum(mx,.02);l0=C@[.3,.59,.11];red=(r-np.maximum(g,bl))/np.maximum(mx,.02)
J=__import__('ast').literal_eval(open('joints.txt').read());T=np.zeros(n);D=np.zeros(n)
for sd in'LR':
    e,h=np.array(J['forearm.'+sd]),np.array(J['hand.'+sd]);q=(x>0)==(sd=='L');L_=np.linalg.norm(h-e);u=(h-e)/L_;T[q]=((P-e)@u)[q]/L_;D[q]=np.linalg.norm(np.cross(P-e,u),axis=1)[q]
np.save('armt.npy',T);# the arms are pieces of their own below the armpit
_m=(z<1.27);_e=E[_m[E].all(1)];_,_L=cc(coo_matrix((np.ones(len(_e)),(_e[:,0],_e[:,1])),shape=(n,n)),directed=False);armr=np.zeros(n,bool)
for c in np.nonzero(np.bincount(_L)>300)[0]:
    s_=_L==c
    if _m[s_].all() and ax[s_].min()>.17 and z[s_].max()>1.1 and z[s_].min()<.9:armr|=s_
lin=np.zeros(n,bool);lin[np.unique(b['lin'])]=1
vel=(sm(R>138,3)>.5)&(z>.93)&(z<1.72)&((M<120)|(red>.25))
seat=(ax<.05)&(y>.12)&(z<1.05)&(sm((bl>r*.98),2)>.5)&(np.abs(x-.003)<.003+np.maximum(0,1.025-z)*.62);vel&=~seat;slit=(ax<.075)&(y>.12)&(z>.95)&(z<1.05)&~seat&(R>140);vel|=slit
cuff=armr&(T>-.12)&(T<.45)&(sm(((R>140)&(red<.2)&(l>.15)),4)>.4)
vel&=~cuff;vel=comp(vel,400)|lin
vel|=comp(~vel&(z>.96),1)&~comp(~vel,60)&(z>.96)      # specks inside
fur_arm=armr&~vel&~cuff&(T<.93)&(T>.05)
nl=1.527+(ax/.075)**2*.048+np.maximum(0,y+.06)*.6
head=(z>nl)&~vel&(ax<.16);head=comp(head,3000)
shirt=(ax<.13)&(y<-.02)&(z>1.10)&~vel&~head
inner=~vel&~head&~armr&(z>1.13)&(z<1.75)&((ax>.13)|(y>=-.02)|(ax>np.interp(z,[1.1,1.45,1.52],[.2,.2,.073])));vel|=inner;shirt&=~inner
grey=sat<.2
cv=sm(1-np.linalg.norm(sm((lambda f:(lambda N:N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12))(np.stack([np.bincount(I.ravel(),np.repeat(f[:,k],3),n) for k in range(3)],1)))(np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]])),4),axis=1),2)
hi=(l>.33)&(M>90)&(z>.5)&(z<1.10)&(ax>.06)&~armr&~vel
chain=comp(hi&(cv>.13),120)
if chain.any():
    for _ in range(2):chain|=(z>.5)&(z<1.08)&~armr&~vel&(l>.2)&(cv>.10)&(l0>.2)&(cKDTree(P[chain]).query(P)[0]<.004)
bk=(ax<.05)&(z>1.02)&(z<1.115)&(y<-.13)&(l>.33)
LK=np.load('links.npz');lk=np.arange(n)>=int(LK['n0']);af_=np.linalg.norm(np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]),axis=1)/2;big=np.zeros(n);np.maximum.at(big,I.ravel(),np.repeat(af_,3))
# a chain is all small curved faces: a point on a broad flat one belongs to the denim beside it, and would show there as a pale splinter
flat_=(big>6e-5)&(z<1.0);print('off the chains',(chain&flat_).sum());chain&=~flat_
chain|=lk;tail_=0
neckl=shirt&(z>1.38)&((l>.27)|((M>25)&(cv>.12)))
neckl=comp(neckl,60)&(l0>.2)
btn=vel&(red<.12)&(l>.30)&(sat<.35)&(y<.03);btn=comp(sm(btn,1)>.5,12)&(l0>.3)&(z>1.02)
hand=armr&(T>=.93)
# claws: the five sharpest points of each hand (thumb last); the fur of the fingertips ends in a clean ring round each of them
TIPS=([(.296,-.021,.761),(.277,-.039,.769),(.294,.002,.78),(.289,-.078,.764),(.261,-.096,.813)],[(-.296,-.079,.768),(-.276,-.095,.779),(-.306,-.054,.781),(-.285,-.137,.765),(-.257,-.144,.81)])
ew=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1);tip=np.zeros(n,bool);claw=np.zeros(n,bool)
for q,tp in zip((x>0,x<0),TIPS):
    v_=np.nonzero(armr&q&(T>.9))[0];mp=-np.ones(n,int);mp[v_]=np.arange(len(v_));e_=(mp[E]>=0).all(1);Gg=coo_matrix((ew[e_],(mp[E[e_,0]],mp[E[e_,1]])),shape=(len(v_),)*2).tocsr();t3=cKDTree(P[v_])
    for i,c in enumerate(tp):
        g_=dijkstra(Gg,indices=t3.query(c)[1],limit=.15);tip[v_[g_<(.14 if i==4 else .112)]]=1;claw[v_[g_<(.036 if i==4 else .033)]]=1
tip=sm(tip,3)>.5
X_=np.load('tailx.npy');dd=cKDTree(np.repeat(X_[:-1],6,0)+np.tile(np.arange(6)/6,len(X_)-1)[:,None]*np.repeat(np.diff(X_,axis=0),6,0)).query(P)[0]
tail=(dd<np.interp(z,[.82,.87],[.075,.049]))&(z<1.05)&~vel&(ax<.06)&((z<.965)|seat)&(y>np.interp(z,[.80,.84,.92],[.09,.118,.128]))&((z<.88)|(R<108)|(y>.135));tail=comp((sm(tail,4)>.5)|seat,3000)
if __name__=='__main__':
    K=np.zeros(n);K[head]=1;K[vel]=10;K[cuff]=0;K[fur_arm]=1;K[tail&~lk]=1;K[hand]=3;K[tip]=6;K[claw]=5;K[z<.25]=3;K[(z>1.03)&(z<1.125)&(ax<.14)&(y<-.05)&~vel]=3;K[shirt]=0;K[chain|bk|neckl|btn]=4
    np.savez('kind.npz',K=K,chain=chain|neckl,vel=vel,cuff=cuff,shirt=shirt|neckl,bk=bk,btn=btn,tip=tip,claw=claw,T=T,hand=hand,arm=armr,lk=lk)
    pal=np.array([[90,110,220],[210,150,70],[255,255,255],[70,70,70],[60,255,120],[255,60,255],[255,150,0],[0,0,0],[200,30,50]],float);c=pal[np.where(K==10,8,K).astype(int)];c[shirt&(K==0)]=[20,200,220];c[cuff]=[240,240,120];np.savez('dbg.npz',P=P,I=I,C=c)
    q=hand;F=np.stack([(R-50)*4,l*600,cv*600],1).clip(0,255);F[~q]=90;np.savez('dbg2.npz',P=P,I=I,C=c)
