import sys;sys.path.insert(0,'/tmp/sk')
from zoom import *
d,y=sys.argv[1],float(sys.argv[2]);z=np.load(f'/tmp/sk/{d}/cut.npz');P,N,C,I=[z[k] for k in'PNCI'];w=np.random.default_rng(0).dirichlet([1,1,1],14)
f=lambda A:np.einsum('ka,taj->tkj',w,A[I]).reshape(-1,3)
p_,n_,c_=f(P),f(N),f(C)*255;a=zoom(p_,n_,c_,y,y+.35,[0,45,90,180],(0,.12),S=1300,r=2,w=600)

b=zoom(p_,n_,c_,y-.42,y-.14,[0,60,180,-120],(0,.12),S=1000,r=2,w=600)
im=Image.new('RGB',(2400,a.height+b.height));im.paste(a,(0,0));im.paste(b,(0,a.height));im.save(f'/tmp/sk/{d}/cut.jpg')
