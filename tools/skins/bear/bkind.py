# bear: what every point of the mesh is. 0 cloth, 1 coat, 3 leather, 4 metal  -> kind.npy
import numpy as np
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import connected_components as cc
b=np.load('body.npz');P,I,C=np.load('heat2b.npz')['P'].astype(float),b['I'],b['C']/255.;n=len(P);hd=np.load('hd.npy');z_=np.load('wts2.npz');F=z_['F'];nm=[str(q) for q in z_['names']]
E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);E=np.concatenate([E,E[:,::-1]]);A=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)).tocsr();A.data[:]=1;A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def sm(X,it):
    for _ in range(it):X=X*.4+(A@X)*.6
    return X
st=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
S=sm(C.copy(),4);x,y,z=P.T;ax=np.abs(x);r,g,bl=S.T;l=S@[.3,.59,.11];mx=S.max(1);sat=(mx-S.min(1))/np.maximum(mx,.02)
arm=F[:,[i for i,q in enumerate(nm) if q.split('.')[0] in('forearm','hand')]].sum(1)
J=__import__('ast').literal_eval(open('joints.txt').read())
K=np.zeros(n);K[hd>.5]=1
T=np.zeros(n)
for sd in'LR':
    e,h=np.array(J['forearm.'+sd]),np.array(J['hand.'+sd]);q=(x>0)==(sd=='L');u=(h-e)/np.linalg.norm(h-e);T[q]=((P-e)@u)[q]/np.linalg.norm(h-e)
np.save('armt.npy',T)

fur_arm=(arm>.5)&(ax>.25);rg=r/np.maximum(g,.01)
# flannel: red threads spread over the black checks between them
red=((rg>1.75)&(r-bl>.05)&(r>.13)).astype(float);red[hd>.5]=0;red[(z>.5)&(z<.86)&(ax<.27)]=0;red[z<.5]=0;red[fur_arm&(T>.35)]=0
fl=sm(red,45)>.20;fl|=(b['side']==1)&~fur_arm;fl&=b['side']!=-1
np_=(ax>.19)&(z>1.1)&(z<1.34)&(y>-.11)&(y<.1);fl|=np_&(sm(fl.astype(float),14)>.45)&(b['side']!=-1)
fl&=~((hd>.5)|(fur_arm&(T>.35))|(z<.86)|((b['side']==-1)&(z>.985)))
shoulder=(ax>.2)&(z>1.08)
xl=np.interp(z,[.93,1.0,1.10,1.18,1.25,1.38,1.47],[-.098,-.098,-.09,-.074,-.071,-.076,-.098]);xr=np.interp(z,[.93,1.0,1.10,1.18,1.25,1.38,1.47],[.098,.096,.088,.070,.066,.070,.096])
shirt=(x>xl)&(x<xr)&(y<-.05)&(z>.965)&(hd<.5)&~fl
brown=(rg>1.2)&(rg<1.9)&(r-bl>.035)
fr=sm((brown&fur_arm&(T>-.1)&(T<1.0)).astype(float),6)>.5
tip=sm((brown&fur_arm&(T>1.05)).astype(float),6)>.5
belt=(z>.915)&(z<.985)&(ax<.13)&(y<-.05)&~shirt
# chains stand proud of the jeans and are bare grey
h2=((P-sm(P.copy(),40))*0).sum(1)
E0=np.unique(np.sort(I[:,[0,1]],1),axis=0)
bare=((sat<.13)&(l>.27)&(z>.5)&(z<.95)&(ax>.08)&(ax<.33)&~fur_arm&(bl>g*.955)).astype(float)
Q=sm(P.copy(),120);N=np.zeros_like(P);f=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);[np.add.at(N,I[:,i],f) for i in range(3)];N=sm(N,60);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;pr=((P-Q)*N).sum(1);R=np.load('trm.npz')['R'];M=np.load('trm.npz')['M']
jn=(z<.95)&(z>.12)&(ax<.33)&~fur_arm
_,L=cc(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)),directed=False);cn=np.bincount(L);print('pieces',np.sort(cn)[::-1][:30])
n1=f;vn=np.zeros_like(P);[np.add.at(vn,I[:,i],f) for i in range(3)];vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12;cu=sm(1-np.linalg.norm(sm(vn,4),axis=1),2)
ca=jn&(z>.5)&(ax>.08)&(y<.16)&(sm((((R<165)&(l>.2)&(sat<.22))|(bare>.5)).astype(float),2)>.45)&(cu>.2)&((z<.89)|(ax<.135))
m_=ca[E].all(1);_,Lc=cc(coo_matrix((np.ones(m_.sum()),(E[m_,0],E[m_,1])),shape=(n,n)),directed=False);chain=ca&(np.bincount(Lc)[Lc]>150)
from scipy.spatial import cKDTree
ok_=jn&(z>.5)&(l>.17)&((bl>g*.93)|(R<150))&(sat<.24)
for _ in range(2):chain|=ok_&(cKDTree(P[chain]).query(P)[0]<.0045)
bk=(ax<.062)&(z>.905)&(z<.99)&(y<-.2)&(l>.3)&(sat<.2)
boot=(z<.165)
stud=(z>.93)&(z<1.5)&~fur_arm&~fl&~shirt&(hd<.5)&(sm(((M>34)|((l>.36)&(sat<.2))).astype(float),2)>.5)&(y<-.05)
# fingers: fur with bare claws at the ends. Sculpted fur is rough, claws and glove leather are smooth
ro=sm(1-np.linalg.norm(sm(vn,3),axis=1),5)
from scipy.spatial import cKDTree
web=fur_arm&(T>1.0)&(T<1.5)&~tip&(sm(((rg>1.12)&(r-bl>.012)).astype(float),4)>.5)&(ro>.12);tip|=sm(web.astype(float),4)>.45
from scipy.sparse.csgraph import dijkstra
claw=np.zeros(n,bool);ew=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1)
for q in(x>0,x<0):
    v_=np.nonzero(fur_arm&q&(T>1.15))[0];mp=-np.ones(n,int);mp[v_]=np.arange(len(v_));e_=(mp[E]>=0).all(1);G=coo_matrix((ew[e_],(mp[E[e_,0]],mp[E[e_,1]])),shape=(len(v_),)*2).tocsr();src=np.nonzero(~tip[v_])[0];g_=dijkstra(G,indices=src,min_only=True);g_[~np.isfinite(g_)]=0;g_[~tip[v_]]=0
    CL=[(.328,-.15,.665),(.339,-.119,.669),(.285,-.155,.734),(.353,-.089,.69),(.367,-.058,.70)] if P[v_[0],0]>0 else [(-.352,-.061,.675),(-.354,-.025,.682),(-.351,-.105,.674),(-.374,0,.698),(-.299,-.121,.731)]
    pk=cKDTree(P[v_]).query(CL)[1]
    for a in pk[:5]:
        d_=dijkstra(G,indices=a);claw[v_[d_<.033]]=True
K[:]=0;K[(z>.90)&(z<1.6)&~fur_arm]=3;K[jn&(z<.908)]=0;K[jn&((bl-r>.03))]=0;K[belt]=3;K[shirt]=0;K[fl]=0;K[fur_arm&(T>.9)]=3;K[fr]=1;K[tip&~fr]=6;K[claw]=5;K[boot]=3;K[chain|bk]=4;K[hd>.5]=1
if __name__=='__main__':
    print('cu',np.percentile(cu[jn],[10,50,75,90,95,99]));print('ro',np.percentile(ro[tip],[5,25,50,75,95]),'claw',claw.sum());np.savez('kind.npz',K=K,claw=claw,ro=ro,fl=fl,shirt=shirt,chain=chain,T=T,tip=tip,fr=fr,jn=jn,stud=stud,bk=bk,belt=belt,L=L,cn=cn)
    pal=np.array([[90,110,220],[210,150,70],[255,255,255],[70,70,70],[60,255,120],[255,60,255],[255,150,0]],float);c=pal[K.astype(int)];c[shirt]=[20,200,220];c[fl]=[220,30,30]
    np.savez('dbg.npz',P=P,I=I,C=c)
