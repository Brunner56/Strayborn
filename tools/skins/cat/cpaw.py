# cat: her fingers came out as one slab on the back of the hand: press grooves between them, so the paw reads as four toes. Also lowers the crown a little for caps. Run once after cround.py (heat2.npz)
import json,numpy as np
t=open('/home/user/Strayborn/src/headfit.js').read();H=json.loads(t[t.index('{'):t.rindex('}')+1])['cat_punk']
z=np.load('heat2.npz');P=z['P'].astype(float);P0=P.copy();K=np.round(np.load('kindv.npy'));I=np.load('body.npz')['I'];h=np.load('hair.npy');st=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
G=np.stack([P[:,0],P[:,2],-P[:,1]],1);fn=np.cross(G[I[:,1]]-G[I[:,0]],G[I[:,2]]-G[I[:,0]]);N=np.zeros_like(G);[np.add.at(N,I[:,a],fn) for a in range(3)]
E=np.concatenate([I[:,:2],I[:,1:],I[:,[2,0]]]);
for _ in range(6):M=N.copy();np.add.at(M,E[:,0],N[E[:,1]]);np.add.at(M,E[:,1],N[E[:,0]]);N=M/(np.linalg.norm(M,axis=1)[:,None]+1e-12)
for i,(q,hem) in enumerate(zip(H['hd'],(.078,.084))):
  R=np.array(q['R']);o=np.array(q['o']);f=[q['q'],1,1];X=((G-o)*f)@R;n=(N*f)@R
  m=(np.abs(X-[-.02,.11,0])<[.06,.05,.075]).all(1)&~np.isin(K,[0,3,5,8]);w=st((X[:,1]-hem)/.014)*st((n@[.6,.8,0]+.05)/.35)*m;d=np.zeros(len(P))
  for c in(-.016,.0055,.028):d+=-.0095*np.exp(-((X[:,2]-c)/.0040)**2)
  for c in(-.026,-.006,.017,.038):d+=.0016*np.exp(-((X[:,2]-c)/.006)**2)
  X+=n*(d*w)[:,None];G=np.where((w>0)[:,None],(X@R.T)*f+o,G);print('hand',(w>.1).sum(),(d*w).min())
P=np.stack([G[:,0],-G[:,2],G[:,1]],1);m=h&(P[:,2]>1.668)&(P[:,1]>-.10);P[m,2]=1.668+(P[m,2]-1.668)*.4;print('crown',m.sum(),P[h][:,2].max(),np.abs(P-P0).max());np.savez('heat2.npz',P=P.astype('f4'))
