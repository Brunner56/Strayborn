# posev.py out dir... : both arms lifted (to the side, then forward), close on the armpits
import sys;sys.path.insert(0,'/tmp/sk')
from zoom import *
from old import load
from cfg import CFG
o=[]
for d in sys.argv[2:]:
  z=np.load(d+'/bind.npz');P,I=z['P'].astype(float),z['I'];C=z['C']*255;w=np.load(d+'/wts2.npz');n=[str(x) for x in w['names']];F=w['F'];k=load(f"/home/user/Strayborn/src/models/{CFG[d]['animal']}_punk/body.glb");R=dict(zip(k['names'],k['rest']))
  for ax,an in(((0,0,1.),60),((1.,0,0),-65)):
    Q=P*0;tot=np.zeros(len(P));ax=np.array(ax)
    for sd in 'LR':
      S=R['upper_arm.'+sd];a=np.radians(an)*(np.sign(S[0]) if ax[2] else 1);wa=F[:,[i for i,x in enumerate(n) if x in('upper_arm.'+sd,'forearm.'+sd,'hand.'+sd)]].sum(1);v=P-S;v=v*np.cos(a)+np.cross(ax,v)*np.sin(a)+ax*(v@ax)[:,None]*(1-np.cos(a));Q+=(v+S)*wa[:,None];tot+=wa
    Q+=P*(1-tot)[:,None];fn=np.cross(Q[I[:,1]]-Q[I[:,0]],Q[I[:,2]]-Q[I[:,0]]);N=np.zeros_like(Q)
    for i in range(3):np.add.at(N,I[:,i],fn)
    N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12);c=Q[I].mean(1);J=I[(c[:,1]>.95)&(c[:,1]<1.5)];ar=np.linalg.norm(np.cross(Q[J[:,1]]-Q[J[:,0]],Q[J[:,2]]-Q[J[:,0]]),axis=1);J=np.repeat(J,np.clip((ar/ar.mean()*14).astype(int),6,400),0);u=np.random.default_rng(0).dirichlet([1,1,1],len(J));f=lambda A:(A[J]*u[...,None]).sum(1);g=C.copy();g=np.maximum(g,70)
    o.append(np.asarray(zoom(f(Q),f(N),f(g),.98,1.44,[25,-25,70,-70],(0,.12),S=1200,r=2,w=600)))
Image.fromarray(np.concatenate(o)).save(sys.argv[1])
