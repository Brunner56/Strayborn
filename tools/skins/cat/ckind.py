# cat: what every point of the mesh is. 0 cloth, 1 coat, 3 denim vest (takes the jacket colours), 4 metal, 6 fingers, 8 leather never dyed, 9 hair  -> kind.npz
import numpy as np
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import connected_components as cc,maximum_flow,breadth_first_order
from scipy.spatial import cKDTree
b=np.load('body.npz');P,I,C=b['P'].astype(float),b['I'],b['C']/255.;n=len(P)
E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);E=np.concatenate([E,E[:,::-1]]);A=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)).tocsr();A.data[:]=1;A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def sm(X,it):
    X=np.asarray(X,float)
    for _ in range(it):X=X*.4+(A@X)*.6
    return X
def comp(m):
    e=E[m[E].all(1)];return cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),directed=False)[1]
def big(m,k):L=comp(m);return m&(np.bincount(L)[L]>=k)
x,y,z=P.T;ax=np.abs(x);S=sm(C,2);r,g,bl=S.T;l=S@[.3,.59,.11];mx=S.max(1);sat=(mx-S.min(1))/np.maximum(mx,.02)
pur=(np.minimum(r,bl)>1.55*g)&(mx>.10)
J=__import__('ast').literal_eval(open('joints.txt').read());T=np.zeros(n)
for sd in'LR':
    e,h=np.array(J['forearm.'+sd]),np.array(J['hand.'+sd]);q=(x>0)==(sd=='L');u=(h-e)/np.linalg.norm(h-e);T[q]=((P-e)@u)[q]/np.linalg.norm(h-e)
np.save('armt.npy',T)
# arms: pieces of their own below the armpit (cpit3.py)
m_=(z<1.25);L=comp(m_);arm=(b['side']==1)|b['claw']
for c in np.nonzero(np.bincount(L)>1500)[0]:
    s=(L==c)&m_
    if s.any() and ax[s].min()>.13 and z[s].max()>1.2:arm|=s
lin=np.zeros(n,bool);lin[b['lin']]=True
# bare fur of the shoulder above the slit: the dark surface outside the armhole's fringe
sh=(z>=1.245)&(z<1.43)&(ax>.140)&(l<.16)&(ax>np.interp(z,[1.25,1.30,1.36,1.40,1.43],[.150,.150,.158,.168,.18]))&(y>-.05)&(y<.115);sh=big(sm(sh,3)>.5,300)
arm|=sh
# ---- head: hair, face and ears parted along the folds of the sculpt (cheapest cut)
hz=z-(1.462+np.clip(y+.02,-.2,0)*.05);dark=l<.30
back=(y>.02)&(z>1.425)&dark&(ax<.12)
loose=(z>1.415)&(pur&(x>.03)&(z>1.43))
head=((z>1.468)&(ax<.175))|back|loose
head&=~((l>.32)&(y>-.02)&(z<1.485)&(sat<.35)&~pur)
L=comp(head);head&=L==L[np.argmax(z)]
def cut(F,sa,sb,extra=None):   # faces F (ids) split into a/b
    Fi=I[F];ce=P[Fi].mean(1);fn=np.cross(P[Fi[:,1]]-P[Fi[:,0]],P[Fi[:,2]]-P[Fi[:,0]]);fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-12;nF=len(F);cf=S[Fi].mean(1)
    H=np.concatenate([Fi[:,[0,1]],Fi[:,[1,2]],Fi[:,[2,0]]]);fi=np.tile(np.arange(nF),3);K=np.sort(H,1);K=K[:,0]*10**7+K[:,1];o=np.argsort(K);K=K[o];fi=fi[o];H=H[o];m=np.where(K[1:]==K[:-1])[0];f1,f2=fi[m],fi[m+1];ln=np.linalg.norm(P[H[m,0]]-P[H[m,1]],axis=1)
    cv=((ce[f2]-ce[f1])*fn[f1]).sum(1)/(np.linalg.norm(ce[f2]-ce[f1],axis=1)+1e-9);w=ln*np.exp(-np.clip(cv,-.1,.6)*7)*np.exp(-np.linalg.norm(cf[f1]-cf[f2],axis=1)*8)
    w=(w*3e6).astype('i4')+1;B=10**7;A_,B_=sa[Fi].all(1),sb[Fi].all(1)&~sa[Fi].all(1);r_=np.r_[f1,f2,np.full(A_.sum(),nF),np.nonzero(B_)[0]];c_=np.r_[f2,f1,np.nonzero(A_)[0],np.full(B_.sum(),nF+1)];v=np.r_[w,w,np.full(A_.sum(),B),np.full(B_.sum(),B)].astype('i4')
    G=coo_matrix((v,(r_,c_)),shape=(nF+2,)*2).tocsr();fl=maximum_flow(G,nF,nF+1);rs=G-fl.flow;rs.data[rs.data<0]=0;rs.eliminate_zeros();k=breadth_first_order(rs,nF,return_predecessors=False);a=np.zeros(nF+2,bool);a[k]=True;a=a[:nF]
    o=np.zeros(n);np.add.at(o,Fi.ravel(),np.repeat(np.where(a,1,-1),3));return o>0
F=np.nonzero(head[I].all(1))[0]
yb=np.interp(z,[1.46,1.50,1.55,1.60,1.64],[-.068,-.056,-.048,-.048,-.062])
ears=((ax>.098)&(z>1.665)&(y<-.01)&(y>-.115))|((r>1.25*g)&(l>.05)&~pur&(z>1.600)&(ax>.075)&(y<.01))|((l>.16)&~pur&(x>.085)&(z>1.60)&(z<1.70)&(y<.0))
hs=(pur&(y<-.02))|((y>.045)&(z>1.44))|((z>1.70)&(ax<.07)&(y>-.05))|((np.abs(x-.03)<.03)&(z>1.668)&(y<-.05))|((ax<.05)&(z>1.69))|((x>.075)&(z<1.60)&(y>-.045)&(z>1.45))|((x<-.095)&(z<1.60)&(y>-.02))
fs=((x<-.012)&(y<yb-.012)&(z<1.640))|((x<.035)&(z<1.585)&(y<-.1))|((l>.3)&(y<-.05)&(z<1.55))|((x<.06)&(z<1.54)&(y<-.09)&~pur)|ears
fs|=(g>1.3*bl)&(np.minimum(r,g)>.25)&(z>1.54)&(z<1.6)&(y<-.05)
fs|=(x<.058)&(x>0)&(z<1.575)&(y<-.095)
fs&=~pur
hair=np.zeros(n,bool);hair=cut(F,hs&~fs,fs)&head
hair&=~(sm(hair,3)<.5);hair=(big(hair,250));q=head&~hair;hair|=q&~big(q,400)
face=head&~hair
# ---- arms: bare fur, striped warmers, white fingers with black claws
up=np.zeros(n);warm=np.zeros(n,bool);hand=np.zeros(n,bool)
for sd in'LR':
    e,h=np.array(J['forearm.'+sd]),np.array(J['hand.'+sd]);q=arm&((x>0)==(sd=='L'));u=(h-e)/np.linalg.norm(h-e);f1=np.cross(u,[0,1,0]);f1/=np.linalg.norm(f1);f2=np.cross(u,f1);d=P-(e+(h-e)*T[:,None]);an=np.arctan2(d@f2,d@f1)
    m=q&pur&(T<.6);bn=np.round((an+np.pi)/(2*np.pi)*24).astype(int)%24;lo=np.array([np.quantile(T[m&(bn==k)],.01) if (m&(bn==k)).sum()>5 else np.nan for k in range(24)]);bad=np.isnan(lo);k_=np.arange(24);lo[bad]=np.interp(k_[bad],k_[~bad],lo[~bad],period=24)
    lo=np.convolve(np.r_[lo[-2:],lo,lo[:2]],[.1,.2,.4,.2,.1],'valid');t0=np.interp((an+np.pi)/(2*np.pi)*24,np.arange(25),np.r_[lo,lo[0]]);warm|=q&(T>t0-.012);print(sd,'warmer top',lo.round(2))
hand=arm&(z<.90)&(sm(((l>.22)&(sat<.35)).astype(float),3)>.5)
L=comp(arm&(z<.90)&~(pur|((l<.2)&(z>.835))));
hand=arm&(z<.90)&(sm(((l>.2)&~pur)|(z<.795),2)>.5);hand=big(hand,300);L=comp(arm&(z<.9)&~hand);cn=np.bincount(L);hand|=arm&(z<.86)&~hand&(cn[L]<250)
claw=b['claw'];hand&=~claw;warm&=~(hand|claw);bare=arm&~warm&~hand
# ---- tail
X_=np.load('tailx.npy');dd=cKDTree(np.repeat(X_[:-1],6,0)+np.tile(np.arange(6)/6,len(X_)-1)[:,None]*np.repeat(np.diff(X_,axis=0),6,0)).query(P)[0]
tail=(dd<.075)&(z<.97)&(ax<.085)&(y>.085)&~arm;zt=(z<.975)&(y>.02)&(z>.74)&(ax<.12)&~arm
F=np.nonzero(zt[I].all(1))[0];tc=cut(F,(dd<.043)&(z<.915)&(y>.10),((dd>.064)&(z<.90))|(z>.955)|(y<.07));tail=(tail&(z<=.75))|(tc&zt);tail=big(sm(tail,2)>.5,3000)
# ---- trunk
f_=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);N=np.stack([sum(np.bincount(I[:,j],f_[:,k],n) for j in range(3)) for k in range(3)],1);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-15;cv=1-np.linalg.norm(sm(N,5),axis=1);cvs=sm(cv,3);Ns=sm(N,30);pr=((P-sm(P,120))*Ns).sum(1)
trunk=~arm&~head&~tail&(z>1.02)&~((ax<.06)&(z<1.034)&(y<-.12)&~pur);tcol=trunk&(sm(C@[.3,.59,.11]>.30,8)>.33)
rad=np.hypot(x/.078,(y+.005)/.085)
neck=trunk&(z>1.372)&(y<.02)&(rad<1.35)&(x>np.interp(z,[1.37,1.40,1.44,1.47],[-.066,-.070,-.072,-.075]))&(x<np.interp(z,[1.37,1.40,1.44,1.47],[.062,.066,.072,.075]))&(z>1.372+(ax/.07)**2*.022)&~pur
# vest: white cloth with its seams and dirt; its patches keep their own colours
vest=tcol&~neck&(z<1.475)
vest|=trunk&~neck&(z>1.40)&(y>-.01)
L=comp(trunk&~vest&~neck);cn=np.bincount(L);vest|=trunk&~vest&~neck&(cn[L]<170)
# shirt: everything dark or purple inside the opening and below the hem
spk=big(trunk&(l<.21)&(z>1.405)&(ax>.085)&(ax<.20)&(y>-.075)&(y<.14)&~neck&(sm(l<.21,2)>.5)&~((z<1.425)&(y>.085)),25)
nz=neck&(z>1.428+np.maximum(0,y+.06)*.16)
chok=nz&(l<.30)|(neck&(z>1.436+np.maximum(0,y+.06)*.16)&(z<1.462)&(l<.35));chok&=(z<1.467)
fur_n=neck&~chok
ring=(ax<.032)&(y<-.03)&(z>1.424)&(z<1.4635)&(np.abs(np.hypot(x+.002,z-1.448)-.0125)<.0035)&neck
print('neck',neck.sum(),'chok',chok.sum(),'ring',ring.sum(),'spk',spk.sum(),'vest',vest.sum(),'hand',hand.sum(),'claw',claw.sum(),'tail',tail.sum())
leg=~arm&~head&~tail&(z<=1.045)&~trunk;leg=leg|(~arm&~head&~tail&(z<1.045)&(l<.25)&~pur&~vest)
R_,M_=np.load('trm.npz')['R'],np.load('trm.npz')['M']
fl_=(z>.262)&(z<.336)&leg
zc=np.interp(ax,[.095,.115,.15,.185,.205],[.965,.935,.877,.832,.80])
buck=(x>-.050)&(x<.042)&(z>.958)&(z<1.036)&(y<-.12)&~pur&(sm(l>.20,1)>.4)
stud=leg&(z>.985)&(z<1.045)&(l>.17)&(sat<.35)&~buck
near=leg&(ax>.075)&(ax<.24)&(z>.775)&(z<.982)&(np.abs(z-zc)<np.interp(ax,[.10,.12,.16],[.055,.040,.027]))
zone=sm(near|(leg&(ax>.18)&(z>.785)&(z<.875)),4)>.12
from cbase import Base
cloth=leg&~zone&(cvs<.06);bs=Base(P,cloth);ze=np.nonzero(zone)[0];ht=np.zeros(n);ht[ze]=bs.h(P[ze]);np.savez('cloth.npz',P=P,c=cloth);print('height mm',np.percentile(ht[ze]*1e3,[5,25,50,75,95]).round(1))
near2=np.abs(z-zc)<.045
chain=zone&near2&(ht>.0035);chain|=leg&(ax>.075)&(ax<.12)&(z>.93)&(z<1.0)&(y>0)&(l>.17);chain=big(chain&~((y<0)&(z>.957)&(ax<.099)),40)
fleece=leg&(z>.283)&(z<.320)&(l<.075)
spk=spk|(trunk&(sm(spk,2)>.15)&(l<.30)&(z>1.405))
patch=trunk&~vest&~neck&(ax>.075)&(z>1.07);
K=np.zeros(n);K[leg]=8;K[vest]=3;K[face]=1;K[hair]=9;K[bare]=1;K[tail]=1;K[fur_n]=1;K[chok]=8;K[hand]=6;K[claw]=5;K[spk|ring|chain|buck|stud]=4;K[fleece]=2;K[lin&(b['side']==1)]=1;K[lin&(b['side']==-1)]=3
# vest cloth in the shade of the armhole
K[K==3]=12;q=(K==12)&(ax>.12)&(z>1.14)&(z<1.30);t_=arm&(z<1.32);K[q&((cKDTree(P[t_]).query(P)[0]<.010))]=13;K[lin&(b['side']==-1)]=13;from cpatch import frames,front_of,inside
fo=front_of(P,K);K[patch]=12
zn_=1.3745+4.6*x**2;nk_=(P[:,1]<0)&(np.abs(x)<.072)&(np.abs(P[:,2]-zn_)<.016)&np.isin(K,[0,1])&~arm;K[nk_]=np.where(P[nk_][:,2]>zn_[nk_],1,0);fur_n=(fur_n&~nk_)|(nk_&(K==1))  # one clean neckline
K[inside(P,frames(P,fo))&np.isin(K,[0,12,13])&(np.abs(x)>.08)]=0
if __name__=='__main__':
    print('kinds',np.bincount(K.astype(int)))
    np.savez('kind.npz',K=K,face=face,hair=hair,fur_n=fur_n,zone=zone,spk=spk,buck=buck,ring=ring,arm=arm&~claw&~hand&~warm,lin=lin,vest=vest,patch=patch,chain=chain,tail=tail)
    pal=np.array([[60,110,240],[240,170,60],[120,220,220],[250,250,250],[60,255,120],[255,60,255],[255,120,0],[0,0,0],[150,60,160],[70,190,250],[0,0,0],[0,0,0],[250,250,250],[250,120,120]],float);np.savez('dbg.npz',P=P,I=I,C=pal[K.astype(int)])
