import numpy as np
b=dict(np.load('body_cut.npz'));I=b['I']
for _ in range(5):
    k=np.sort(I,1);u,inv,c=np.unique(k,axis=0,return_inverse=True,return_counts=True);inv=inv.ravel();m=c[inv]==2
    print('pairs',m.sum()//2)
    if not m.any():break
    I=I[~m]
E=np.sort(np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]),1);u,c=np.unique(E,axis=0,return_counts=True);print('nonman',(c>2).sum(),'open',(c==1).sum())
us=np.zeros(len(b['P']),bool);us[I]=1;r=np.cumsum(us)-1
for k in b:
    if k!='I' and len(np.shape(b[k])) and len(b[k])==len(us):b[k]=b[k][us]
b['I']=r[I].astype(b['I'].dtype);b['n0']=us.sum();np.savez('body0.npz',**b);print(us.sum(),len(I),{k:np.shape(v) for k,v in b.items()})
