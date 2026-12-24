import numpy as np
u=np.load('uvc.npz');T=u['I'];uv=u['uv'];P=np.load('heat2b.npz')['P'];pos=np.load('pos.npy',mmap_mode='r');A=np.linalg.norm(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]),axis=1)/2
d=np.zeros(len(T))
for W in([.34,.33,.33],[.6,.2,.2],[.2,.6,.2],[.2,.2,.6]):
    W=np.array(W)[None,:,None];w=(uv*W).sum(1);c=(P[T]*W).sum(1);y=((1-w[:,1])*4096).astype(int).clip(0,4095);x=(w[:,0]*4096).astype(int).clip(0,4095);p=pos[y,x].astype('f4');e=np.linalg.norm(p-c,axis=1);e[p[:,2]==0]=0;d=np.maximum(d,e)
b=d>.004;print('overlapping faces',b.sum(),'of',len(T),'area %.2f%%'%(100*A[b].sum()/A.sum()),np.percentile(d[b],[10,50,90]) if b.any() else '');np.save('ovl.npy',b)
