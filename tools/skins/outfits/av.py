import sys;sys.path.insert(0,'/tmp/sk')
from zoom import *
d=sys.argv[1];z=np.load(f'/tmp/sk/{d}/bind.npz');print(z.files);P,I=z['P'].astype(float),z['I'];C=z['C'] if 'C' in z else np.full_like(P,.6)
fn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);N=np.zeros_like(P)
for i in range(3):np.add.at(N,I[:,i],fn)
N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
m=(P[I].mean(1)[:,1]>.95)&(P[I].mean(1)[:,1]<1.38)
W=np.load(f'/tmp/sk/{d}/wts2.npz');n=[str(x) for x in W['names']];aw=W['F'][:,[i for i,x in enumerate(n) if x[:9]=='upper_arm' or x[:7]=='forearm' or x[:4]=='hand']].sum(1);b=aw[I].mean(1)<.5
J=I[m&b];rng=np.random.default_rng(0);w=rng.dirichlet([1,1,1],40);f=lambda A:np.einsum('ka,taj->tkj',w,A[J]).reshape(-1,3)
zoom(f(P),f(N),np.full((len(J)*40,3),190.),.98,1.36,[90,60,-60,-90],(0,.12),S=1700,r=2,w=560).save('/tmp/av.png')
