# rabbit: what every point of the mesh is. 0 cloth, 1 coat, 3 vest, 4 metal, 6 fingers, 8 leather that never takes the vest's dye, 9 blonde hair -> kind.npz
import numpy as np
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import connected_components as cc
from scipy.spatial import cKDTree
b=np.load('body.npz');P,I,C=np.load('heat2b.npz')['P'].astype(float),b['I'],b['C']/255.;n=len(P);hd=np.load('hd.npy');hair=np.load('hair.npy');pom=np.load('pom.npy');z_=np.load('wts2.npz');F=z_['F'];nm=[str(q) for q in z_['names']]
E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);E=np.concatenate([E,E[:,::-1]]);A=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)).tocsr();A.data[:]=1;A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def sm(X,it):
    for _ in range(it):X=X*.4+(A@X)*.6
    return X
def big(m,k):
    e=m[E].all(1);L=cc(coo_matrix((np.ones(e.sum()),(E[e,0],E[e,1])),shape=(n,n)),directed=False)[1];return m&(np.bincount(L)[L]>k)
S=sm(C.copy(),3);x,y,z=P.T;ax=np.abs(x);r,g,bl=S.T;l=S@[.3,.59,.11];mx=S.max(1);sat=(mx-S.min(1))/np.maximum(mx,.02);R,M=np.load('trm.npz')['R'],np.load('trm.npz')['M']
arm=F[:,[i for i,q in enumerate(nm) if q.split('.')[0] in('forearm','hand')]].sum(1)
J=__import__('ast').literal_eval(open('joints.txt').read());T=np.zeros(n)
for sd in'LR':
    e,h=np.array(J['forearm.'+sd]),np.array(J['hand.'+sd]);q=(x>0)==(sd=='L');u=(h-e)/np.linalg.norm(h-e);T[q]=((P-e)@u)[q]/np.linalg.norm(h-e)
fa=(arm>.5)&(ax>.17)
trunk=(z>1.0)&(hd<.5)&~hair
cream=((l>.30)&(r-bl>.03)&(sat<.55)).astype(float)
# shirt: the opening between the vest's fronts, the hem under it, and both sleeves
xl=np.interp(z,[1.02,1.05,1.12,1.20,1.30,1.36,1.39],[-.112,-.106,-.097,-.090,-.086,-.080,-.062]);xr=np.interp(z,[1.02,1.05,1.12,1.20,1.26,1.36,1.39],[.106,.100,.088,.074,.066,.066,.055])
shirt=(x>xl)&(x<xr)&(y<-.02)&(z>1.005)&(z<1.39)&(hd<.5)
hem=(z>.985)&(z<1.032)&~fa&(hd<.5)&(sm(cream,12)>.12)
sleeve=((b['side']==1)|((fa|(ax>.150))&(sm(cream,40)>.22)&(z<1.40)&(z>.93)))&(T<.86)&(hd<.5)&(b['side']!=-1)
back=(y>.055)&(ax<.128)&(z>1.10)&(z<1.375);sleeve&=~back
fl=shirt|hem|sleeve
# fur of the neck above the shirt, grey skin of the wrists, fingers
nk=(z>1.355)&(z<1.44)&(ax<.075)&(y<.0)&(hd<.5)&(sm(((l>.15)&(l<.6)&(sat<.30)&(r-bl<.13)).astype(float),3)>.5)
wr=fa&(T>.62)&(T<.95)&(sm(((l>.15)&(sat<.42)&(l<.75)).astype(float),4)>.5)&~((T<.80)&(sm(cream,10)>.40))
fing=fa&(T>1.05)&(sm((l>.17).astype(float),4)>.5);from_=lambda m_:sm(m_.astype(float),3)>.5
fing=(fing&(((z<.797)&(T>1.44))|((y<-.078)&(z<.818))))|(fa&(((z<.783)&(T>1.45))|((y<-.084)&(z<.806)&(T>1.3))));fing=from_(fing);sleeve&=~wr;fl&=~(wr|nk)
K=np.zeros(n)
K[trunk&~fl]=3
leg=(z<1.0)&(hd<.5)&~fa&~pom
red=(r>1.45*np.maximum(g,.02))&(r-g>.035)
K[leg]=0
dark=leg&(sm(((~red)&(l<.21)&(sat<.45)).astype(float),4)>.55)
belt=(z>.93)&(z<1.012)&~fa&dark
knee=(z>.44)&(z<.60)&dark&(y<.06);strap=(z>.34)&(z<.52)&dark&(l<.13);wallet=(x<-.165)&(z>.56)&(z<.82)&dark&big(dark,400)
patch=((z>.31)&(z<.60)&dark)|((z>.47)&(z<.565)&(y<-.05)&(sm(dark.astype(float),30)>.42))
boot=(z<.283)|((z<.300)&dark)
K[belt|knee|patch|wallet]=8;K[boot&~pom]=8
K[fa&(T>.84)&~wr]=8;K[fing]=6;K[wr|nk]=1
ch=(z>1.375)&(ax<.10)&(hd<.5)&(K==3)&(y<.03)&(y>-.115)
# choker: the black band tight round the neck, inside the collar
rad=np.hypot(x/.062,(y+.018)/.066);chok=ch&(rad<1.12);K[chok]=8
# the choker's cone spikes were painted like the skin behind them: whatever stands proud of the neck there is steel
Nf=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);N=np.zeros_like(P);[np.add.at(N,I[:,i],Nf) for i in range(3)];N=sm(N,40);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;pr=((P-sm(P.copy(),160))*N).sum(1)
nz_=(z>1.362)&(z<1.445)&(ax<.078)&(y<.01)&(hd<.5)&(((K==1)|(K==8)|(K==3))&(np.hypot(x/.062,(y+.018)/.066)<1.55))
low=1.402+np.maximum(0,y+.06)*.3
K[nz_&(z>low)&(rad<1.27)&(K!=3)]=8;K[nz_&(z<=low)&(l>.10)&(K!=3)]=1
va=np.nonzero((K==3)&(ax<.12)&(z>1.33))[0]
from scipy.spatial import cKDTree as KT
dv=KT(P[va]).query(P)[0]if len(va) else np.full(len(P),9.)
spike=big(nz_&(pr>.0033)&(z>1.366)&(rad<1.27)&(dv>.006)&(z<np.where(ax<.0185,1.436,1.414))&(ax<.06)&((l>.13)|(rad>1.12)),15)&(K!=3);print('spikes',spike.sum())
# metal
gold=(r-bl>.07)&(l>.12)&(sat>.28)
bright=(sat<.24)&(l>.27)
chain=big((x<-.09)&(x>-.26)&(z>.765)&(z<.965)&leg&(sm(bright.astype(float),1)>.45),60)
buck=(ax<.040)&(z>.925)&(z<1.002)&(y<-.12)&(sm(bright.astype(float),1)>.45)
studb=(z>.94)&(z<.995)&~fa&(hd<.5)&(l>.26)&(sat<.3)&~fl&~pom
zipp=(x>.07)&(x<.19)&(z>.70)&(z<.955)&leg&(y<-.05)&bright&(r-g<.03)
bbuck=(z>.16)&(z<.29)&(y<-.05)&(l>.25)&(sat<.30)
neckl=fl&False
ring=(x<-.135)&(z>1.685)&(z<1.775)&(sat>.42)&(r-bl>.05)&(g-bl>.03)&(hd>.4)
vst=(K==3)&gold&(z>1.02)&~back&~((ax>.085)&(ax<.175)&(z>1.305)&(z<1.362)&(y<-.03))
glv=fa&(T>.86)&(K==8)&(l>.27)&(sat<.25)
spk=chok&(l>.30)
Km=chain|buck|studb|zipp|bbuck|vst|spk
K[hd>.5]=1;K[pom]=1;K[hair]=9;K[Km&(hd<=.5)&~hair&~pom]=4;K[spike]=4;K[big(ring,12)]=4
# prints and patches sewn on the vest keep their own colours
pat=(K==3)&back&(sm(cream,1)>.40);K[pat]=0
pf=(K==3)&(y<-.03)&(((r-g>.10)&(l>.14))|(l>.36)|((ax>.095)&(ax<.165)&(z>1.315)&(z<1.355)&(l>.13)))&(z>1.10);pf=sm(pf.astype(float),3)>.5;K[pf&(K==3)]=0
if __name__=='__main__':
    print('kinds',np.bincount(K.astype(int)));np.savez('kind.npz',K=K,fl=fl,shirt=shirt|hem,chain=Km,T=T,tip=fing,fr=wr|nk,stud=vst,bk=buck,belt=belt,back=back,nk=nk,spike=spike,pat=pat,red=red)
    pal=np.array([[90,110,220],[210,150,70],[255,255,255],[70,70,70],[60,255,120],[255,60,255],[255,150,0],[200,200,0],[150,60,160],[250,240,120]],float);c=pal[K.astype(int)];c[fl&(K==0)]=[220,30,30]
    np.savez('dbg.npz',P=P,I=I,C=c*(.45+.55*np.clip(C*2.2,0,1).mean(1))[:,None])
