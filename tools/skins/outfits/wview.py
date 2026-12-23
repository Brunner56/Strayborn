import sys;sys.path.insert(0,'/tmp/sk')
import numpy as np
from PIL import Image
from zoom import zoom
o=[]
for d in sys.argv[2:]:
  b=np.load(d+'/bind.npz');w=np.load(d+'/wts2.npz');P=b['P'];I=b['I'];n=[str(x) for x in w['names']];F=w['F'];fn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);N=np.zeros_like(P)
  for i in range(3):np.add.at(N,I[:,i],fn)
  N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-15)
  rng=np.random.default_rng(0);C=rng.uniform(60,255,(len(n),3));C=F@C
  u=rng.random((len(I),4,2));u[u.sum(-1)>1]=1-u[u.sum(-1)>1];q=lambda A:(A[I[:,0]][:,None]*(1-u.sum(-1))[...,None]+A[I[:,1]][:,None]*u[...,:1]+A[I[:,2]][:,None]*u[...,1:]).reshape(-1,3)
  o.append(np.asarray(zoom(q(P),q(N),q(C),.25,1.6,[0,60,180,-60],(0,.12),S=560,r=2,w=480)))
Image.fromarray(np.concatenate(o,0)).save(sys.argv[1])
