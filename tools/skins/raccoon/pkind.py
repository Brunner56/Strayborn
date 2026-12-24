# raccoon: what every point of the mesh is. 0 cloth, 1 coat, 3 leather (never dyed here), 4 metal, 6 short finger fur, 14 striped cotton (its light stripes take the jacket colours)  -> kind.npz
import numpy as np,os
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import connected_components as cc,dijkstra
from scipy.spatial import cKDTree
from scipy.ndimage import median_filter
b=np.load('body.npz');P,I,C=b['P'].astype(float),b['I'],b['C']/255.;n=len(P);t_=np.load('trm.npz');R,M=t_['R'].astype(float),t_['M'].astype(float)
E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);E=np.concatenate([E,E[:,::-1]]);A=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)).tocsr();A.data[:]=1;A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def sm(X,it):
    X=X.astype(float)
    for _ in range(it):X=X*.4+(A@X)*.6
    return X
def lab(m):
    e=E[m[E].all(1)];return cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),directed=False)[1]
def comp(m,k):   # only pieces of at least k vertices
    L=lab(m);return m&(np.bincount(L)[L]>=k)
x,y,z=P.T;ax=np.abs(x);S=sm(C,2);l=S@[.3,.59,.11];mx=S.max(1);sat=(mx-S.min(1))/np.maximum(mx,.02);l0=C@[.3,.59,.11]
J=__import__('ast').literal_eval(open('joints.txt').read());T=np.zeros(n)
for sd in'LR':
    e,h=np.array(J['forearm.'+sd]),np.array(J['hand.'+sd]);q=(x>0)==(sd=='L');u=(h-e);T[q]=((P-e)@u)[q]/(u@u)
np.save('armt.npy',T);lin=np.zeros(n,bool);lin[b['lin']]=1;armr=(b['side']==1)
eg=np.load('edg.npz');fr=lambda q:np.interp(z,eg['zs'],eg[q]);hem_=np.interp(np.degrees(np.arctan2(x,-y)),eg['H'][:,0],median_filter(eg['H'][:,1],7,mode='wrap'))
hem_=np.where((ax<.14)&(y<0),np.interp(ax,[.09,.13],[.90,.905]),hem_)
# head: the fur above the collar
rr=np.zeros(n);hz=(ax<.16)&(z>1.455);lc=sm(l,6);head=hz&((z>1.63)|(lc>.215)|((y<-.13)&(z>1.505))|((z>1.60)&(y<.06)));head=comp(head,3000);head|=hz&(z>1.47)&comp(~head&hz,1)&~comp(~head,400)
front=(y<.03)&(x<fr('L')-.001)&(x>-fr('R')+.001)&~armr&~head&(z>.96)
sleeve_cuff_end=armr&(z<1.10)            # fur of the forearm begins under the turned-up cuff
lf=sm(l,8);wm=sat
cu=np.load('cuff.npz');lip=np.zeros(n)
for sd in'LR':
    e,h=np.array(J['forearm.'+sd]),np.array(J['hand.'+sd]);u=(h-e)/np.linalg.norm(h-e);X=np.cross(u,[0,1.,0]);X/=np.linalg.norm(X);Y=np.cross(u,X);q=(x>0)==(sd=='L');lip[q]=np.interp(np.arctan2((P-e)@Y,(P-e)@X)[q],np.r_[cu['B'][-1]-2*np.pi,cu['B'],cu['B'][0]+2*np.pi],(lambda v:np.r_[v[-1],v,v[0]])(np.clip(median_filter(cu[sd],13,mode='wrap'),.36,.485)))
cloth_arm=armr&(sm((T<lip).astype(float),3)>.5)
fx=(y<.03)&(x<fr('L')-.001)&(x>-fr('R')+.001)&(z<=.966)
jack=((z>hem_-.002)&~front&~fx&~head&~armr)|cloth_arm|lin
# tail: below the seat a piece of its own
m=(z<.735)&(z>.02);L=lab(m);tl=L==np.bincount(L[m&(y>.27)]).argmax();tail=(tl&m)|((z>=.735)&(z<.945)&(y>np.interp(z,[.735,.80,.93],[.10,.125,.135]))&(ax<np.interp(z,[.735,.80,.93],[.088,.074,.056]))&~jack)
wm=sm((S[:,0]-S[:,2])/np.maximum(mx,.02),4)
tail|=(z>=.72)&(z<.94)&(y>np.interp(z,[.735,.80,.93],[.095,.112,.125]))&(ax<np.interp(z,[.735,.80,.93],[.108,.100,.082]))&(wm<.02)&((x>0)|(x>-.074-(.93-z)*.40))&~jack
tail=comp(sm(tail,3)>.5,3000)&~jack;print('warm',np.percentile(wm[tail],[5,50,95]).round(3),np.percentile(wm[(z<.55)&(z>.3)&~tail],[5,50,95]).round(3));jack=jack&~tail
leg=~jack&~front&~head&~tail&~armr;l12=sm(l,14)
trou=(leg|(front&(z<.968)))&(z>.15)
cargo=trou&(z>.578)&(z<.822)&(ax>.14)&(y>-.165)&(y<.115)&(l12<.29)
pouch=trou&(x>.105)&(y<-.07)&(z>.795)&(z<.94)&(l12<.27)
cargo=(sm(comp(cargo,800),4)>.5);pouch=sm(comp(pouch,200),3)>.5
boot=(leg&(z<.235)&(l12<.245)&(z<.20))|(leg&(z<.16));boot=comp(sm(boot,3)>.5,800)
belt=front&(z>.966)&(z<1.052)
cv=sm(1-np.linalg.norm(sm((lambda f:(lambda N:N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12))(np.stack([np.bincount(I.ravel(),np.repeat(f[:,k],3),n) for k in range(3)],1)))(np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]])),4),axis=1),2)
glove=armr&~cloth_arm&(sm((T>.86).astype(float)-.4*(lc>.33)*(T<.93),4)>.5)
furarm=armr&~cloth_arm&~glove
# claws and the bare black fingertips: rings round the sharpest point of each finger (thumb last)
TIPS=([(.300,-.083,.732),(.303,-.050,.724),(.303,-.018,.723),(.306,.010,.744),(.265,-.113,.782)],[(-.304,-.106,.739),(-.305,-.072,.737),(-.304,-.041,.737),(-.307,-.020,.772),(-.261,-.135,.796)])
ew=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1);tip=np.zeros(n,bool);claw=np.zeros(n,bool)
for q,tp in zip((x>0,x<0),TIPS):
    v_=np.nonzero(armr&q&(T>.9))[0];mp=-np.ones(n,int);mp[v_]=np.arange(len(v_));e_=(mp[E]>=0).all(1);Gg=coo_matrix((ew[e_],(mp[E[e_,0]],mp[E[e_,1]])),shape=(len(v_),)*2).tocsr();t3=cKDTree(P[v_])
    for i,c in enumerate(tp):
        g_=dijkstra(Gg,indices=t3.query(c)[1],limit=.2);tip[v_[g_<(.108 if i==4 else .150)]]=1;claw[v_[g_<(.046 if i==4 else .026)]]=1
tip=sm(tip,2)>.5
# metal: chains (small curved bright faces hanging on the trousers), buckles, buttons
af_=np.linalg.norm(np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]),axis=1)/2;big=np.zeros(n);np.maximum.at(big,I.ravel(),np.repeat(af_,3));flat_=(big>6e-5)
hi=(l>.26)&(sat<.16)&(z>.57)&(z<.96)&(ax>.055)&~armr&~jack&~tail
chain=comp(hi&(cv>.12),100)
for _ in range(2):chain|=(z>.56)&(z<.96)&~armr&~jack&~tail&(l>.17)&(cv>.09)&(cKDTree(P[chain]).query(P)[0]<.004)
top_=(z>.89)&(z<.98)&(x<-.085)&(x>-.145)&(y<-.09)&(l>.24)&(sat<.12)&(cv>.12);chain|=top_&(cKDTree(P[chain]).query(P)[0]<.07);chain&=~flat_;chain=comp(chain,260)
bk=belt&(l>.30)&(x>-.062)&(x<.045);sbk=glove&(T>.93)&(T<1.14)&(l>.29)
# leather chest pockets
from matplotlib.path import Path
PK=([(-.126,1.397),(-.245,1.392),(-.250,1.345),(-.224,1.335),(-.222,1.258),(-.187,1.232),(-.138,1.275),(-.136,1.350)],[(.112,1.395),(.236,1.392),(.246,1.342),(.224,1.335),(.224,1.255),(.181,1.230),(.134,1.258),(.127,1.345)])
pock=np.zeros(n,bool)
for q in PK:pock|=Path(q).contains_points(np.c_[x,z])
pock&=(y<-.055)&jack&~armr
if __name__=='__main__':
    K=np.zeros(n);K[jack]=14;K[head|furarm|tail]=1;K[glove]=3;K[tip]=6;K[claw]=5;K[cargo|pouch|boot|belt|pock]=3;K[chain|bk|sbk]=4
    np.savez('kind.npz',K=K,cv=cv,front=front,jack=jack,T=T,armr=armr,tip=tip,claw=claw,chain=chain,bk=bk|sbk,head=head,tail=tail,cargo=cargo,pouch=pouch,boot=boot,belt=belt,glove=glove,pock=pock,farm=furarm,cuffarm=cloth_arm)
    pal={0:[90,110,220],1:[210,150,70],3:[120,70,70],4:[60,255,120],6:[255,150,0],5:[250,250,250],14:[230,60,120]};c=np.zeros((n,3))
    for k,v in pal.items():c[K==k]=v
    c[front&(K==0)]=[20,200,220];c=c*np.clip(.45+l*1.1,0,1.1)[:,None];np.savez('dbg.npz',P=P,I=I,C=c.clip(0,255));print(np.unique(K,return_counts=True))
