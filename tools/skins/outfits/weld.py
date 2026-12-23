import numpy as np,sys
D=sys.argv[1];z=np.load(D+'/game.npz');P=z['P'];I=z['I'].astype('i8');q=np.round(P*1e5).astype('i8')+(1<<20);k=(q[:,0]<<42)+(q[:,1]<<21)+q[:,2];_,f,inv=np.unique(k,return_index=True,return_inverse=True);J=inv.ravel()[I];g=(J[:,0]!=J[:,1])&(J[:,1]!=J[:,2])&(J[:,0]!=J[:,2]);J=J[g]
P[f].astype('f4').tofile(D+'/w_p.f32');J.astype('u4').tofile(D+'/w_i.u32');np.save(D+'/w_f.npy',f);print(D,len(f),len(J))
