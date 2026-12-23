exec(open('/tmp/sk/grade_common.py').read())
# the band's name and the scorpion in dark ink on the sand denim of the back
backprint(cs,os_,tn,p,n,Image.open('/tmp/ai/scorp_ink.png'),Image.open('/tmp/ai/logo_ink.png'),0,1.06,1.355,.235,(.125,1.05,1.365),.45,60,255)
# under the arm the generator left a torn line between denim and sleeve. Redraw it where the cloth starts to follow the arm, as one clean edge
from scipy.spatial import cKDTree
z_=np.load('/tmp/sk/mv/bind.npz');w_=np.load('/tmp/sk/mv/wts2.npz');nm_=[str(x) for x in w_['names']];aw_=w_['F'][:,[i for i,x in enumerate(nm_) if x[:9]=='upper_arm' or x[:8] in('forearm.','hand.L','hand.R')]].sum(1)
i=np.nonzero((np.abs(p[:,0])>.12)&(np.abs(p[:,0])<.26)&(p[:,1]>1.0)&(p[:,1]<1.30))[0];q=p[i];dd,kk=cKDTree(z_['P']).query(q,k=6,workers=-1);g_=1/(dd+1e-3)**2;aw=(aw_[kk]*g_).sum(1)/g_.sum(1)
in_=step(1.0,1.03,q[:,1])*step(1.275,1.25,q[:,1])*step(.12,.135,np.abs(q[:,0]));l=cs[i]@np.array([.3,.59,.11]);sl=step(.44,.47,aw)
pale=np.median(cs[i][(l>110)&(aw<.3)],0);blk=np.median(cs[i][(l<45)&(aw>.8)],0);print('sleeve',blk.round(),'denim',pale.round())
a_=(in_*sl*step(45,75,l))[:,None];b_=(in_*(1-sl)*step(75,45,l)*step(.15,.25,aw))[:,None];hem=(in_*np.exp(-((aw-.40)/.025)**2)*.45)[:,None]
cs[i]=(cs[i]*(1-a_)+blk*a_)*(1-b_)+pale*b_;cs[i]=cs[i]*(1-hem*(1-sl[:,None]));f_=np.maximum(a_,b_)*.9;tn[i]=tn[i]*(1-f_)+np.array([0,0,1.])*f_;tn[i]/=np.linalg.norm(tn[i],axis=1,keepdims=True)
