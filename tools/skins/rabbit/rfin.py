import numpy as np
from PIL import Image
from scipy import ndimage as nd
rd=lambda n:np.asarray(Image.open(f'b_{n}.png').convert('RGB'))
bc,rm,nm=rd('basecolor'),rd('rm'),rd('normal')
bad=(bc.max(2)<4)
# ignore the ragged rim of every hole too, but not of the outer margin
bad=nd.binary_dilation(bad,iterations=1)
ix=nd.distance_transform_edt(bad,return_distances=False,return_indices=True)
bc=bc[ix[0],ix[1]];rm=rm[ix[0],ix[1]]
n=nm.astype('f4')/127.5-1;bn=bad|(n[...,2]<.3)
ix=nd.distance_transform_edt(bn,return_distances=False,return_indices=True);nm=nm[ix[0],ix[1]]

# where a bake ray hit the layer behind (shirt through scarf, lining through strap), the colour measured on the source mesh is right: paint that in
def fix(bc):
    t=np.load('tailc.npz');u=np.load('uvc.npz');T=u['I'];n0=int(t['n0']);vc=t['vc'];q=np.nonzero(T.max(1)<n0)[0];uv=u['uv'][q];T=T[q];V=vc[T];e=1e9;c_=np.load('heat2b.npz')['P'][T].mean(1)
    from scipy.spatial import cKDTree
    hp=np.load('hip.npz');tr=cKDTree(hp['V']);HC=hp['C'].astype('f4');PP=np.load('heat2b.npz')['P']
    for w in([.6,.2,.2],[.2,.6,.2],[.2,.2,.6]):
        p=(uv*np.array(w)[None,:,None]).sum(1);S=bc[((1-p[:,1])*4096).astype(int).clip(0,4095),(p[:,0]*4096).astype(int).clip(0,4095)].astype('f4');kn=tr.query((PP[T]*np.array(w)[None,:,None]).sum(1),10,workers=-1)[1];K=HC[kn];e=np.minimum(e,np.maximum(K.min(1)-S,S-K.max(1)).max(1))
    hw=np.load('wts2.npz')['F'][T][:,:,4].mean(1);e[hw>.5]=0;n=len(vc);k=np.clip((e-14)/12,0,1);vk=np.zeros(n);
    for i in range(3):np.maximum.at(vk,T[:,i],k)
    ve=vk.copy();ve[:n0]*=1-t['mark'];vk[:n0]=np.maximum(vk[:n0],t['mark'])
    bc=bc.copy();G=np.zeros(bc.shape[:2],'f4');GE=G.copy();b0=bc.copy();sel=np.nonzero(vk[T].max(1)>.02)[0];print('repainted faces',len(sel),'of',len(T))
    for z in sel:
        p=uv[z]*[4096,-4096]+[0,4096];vi=T[z];lo=np.floor(p.min(0)-2).astype(int).clip(0);hi=np.ceil(p.max(0)+2).astype(int).clip(0,4095);X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5);d=(p[1,0]-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(p[1,1]-p[0,1])
        if abs(d)<1e-6:continue
        b=((X-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(Y-p[0,1]))/d;c=((p[1,0]-p[0,0])*(Y-p[0,1])-(X-p[0,0])*(p[1,1]-p[0,1]))/d;a=1-b-c;m=(a>-.02)&(b>-.02)&(c>-.02);sl=np.s_[lo[1]:hi[1]+1,lo[0]:hi[0]+1]
        w=np.stack([a,b,c],-1).clip(0,1);g=(w@vk[vi])[...,None];g=g*g*(3-2*g);G[sl][m]=g[...,0][m];ge=w@ve[vi];GE[sl][m]=(ge*ge*(3-2*ge))[m];bc[sl][m]=(bc[sl]*(1-g)+(w@vc[vi])*g)[m].clip(0,255).astype('u1')
    # texel by texel from the nearest point of the full-detail sculpt, so a repaired patch keeps its seams and wear
    q=np.nonzero(GE>.02);X=np.load('pos.npy',mmap_mode='r')[q].astype('f4');o=X[:,2]>0;q=(q[0][o],q[1][o]);d,kn=tr.query(X[o],3,workers=-1);w=1/(d+2e-4)**2;w/=w.sum(1,keepdims=True);c=(HC[kn]*w[...,None]).sum(1);g=GE[q][:,None];bc[q]=(b0[q]*(1-g)+c*g).clip(0,255);print('texels from sculpt',len(c),'dist mm',np.percentile(d[:,0],[50,95])*1e3)
    return bc,G
bc,G=fix(bc);G=G[...,None];flat=np.array([128,128,255]);nm=(nm*(1-G)+flat*G).astype('u1');rr=rm.copy();rr[...,1]=np.maximum(rm[...,1],150);rr[...,2]=0;rm=(rm*(1-G)+rr*G).astype('u1')


st=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
from scipy.spatial import cKDTree
from PIL import ImageDraw
u=np.load('uvc.npz');bd=np.load('body.npz');P0=np.load('heat2b.npz')['P'];X=np.load('pos.npy').astype('f4');ok=X[...,2]>0;yx=np.nonzero(ok);p=X[yx];I_=u['I']
# what every texel is, from rkind.py
k=np.load('kind.npz');K=k['K'];d,kn=cKDTree(P0).query(p,4,workers=-1);w=1/(d+4e-4)**2;w/=w.sum(1,keepdims=True)
def tex(v):
    o=np.zeros(ok.shape,'f4');o[yx]=(v.astype('f4')[kn]*w).sum(1);return o
vest,lea,coat,tip,cloth,met,hair,own,spk,bigm=[tex(q) for q in(K==3,(K==3)|(K==8),K==1,K==6,K==0,K==4,K==9,k['fr']|k['tip'],k['spike'],k['bk']|(K==4)&(P0[:,2]<1.01))]
# the armpit lining has no sculpt behind it: stripes running on over the sleeve's side, vest black on the other
lv=np.zeros(len(P0),bool);lv[bd['lin']]=True;fc=lv[I_].any(1);im=Image.new('L',(4096,4096));dr=ImageDraw.Draw(im)
for q in u['uv'][fc]*[4096,-4096]+[0,4096]:dr.polygon([tuple(v) for v in q],fill=255,outline=255)
lin=nd.gaussian_filter(np.asarray(im)/255.,1.0).astype('f4')
nr=np.nonzero(ok&(np.abs(X[...,0])>.115)&(np.abs(X[...,0])<.19)&(X[...,2]>1.13)&(X[...,2]<1.27));pf=X[nr]
wf=np.maximum(st(1.35-cKDTree(P0[bd['lin']]).query(pf,workers=-1)[0]/.007),st(1.4-cKDTree(bd['pit']).query(pf,workers=-1)[0]/.012));e_=np.zeros(ok.shape,'f4');e_[nr]=wf;lin=np.maximum(lin,e_)
from scipy.sparse import coo_matrix
n=len(P0);E=np.concatenate([I_[:,[0,1]],I_[:,[1,2]],I_[:,[2,0]]]);E=np.concatenate([E,E[:,::-1]]);A=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)).tocsr();A.data[:]=1
sv=np.where(bd['side']==1,1.,0);sv[(bd['side']==0)]=k['fl'][bd['side']==0];val=np.where(lv,np.nan,sv)
for _ in range(60):
    if not np.isnan(val).any():break
    v0=np.nan_to_num(val);c0=(~np.isnan(val)).astype(float);s_=A@v0;c_=A@c0;q=np.isnan(val)&(c_>0);val[q]=s_[q]/c_[q]
val=np.nan_to_num(val);sl=nd.gaussian_filter((tex(val)>.5).astype('f4'),1)
# sleeve stripes: colour of the sleeve at the same place along the arm
J=__import__('ast').literal_eval(open('joints.txt').read());hp=np.load('hip.npz');HV,HC=hp['V'],hp['C'].astype('f4');tone=np.zeros(bc.shape,'f4')
lq=np.nonzero((lin>.01)&ok)
for sd,sg in(('L',1),('R',-1)):
    a,b_=np.array(J['upper_arm.'+sd]),np.array(J['forearm.'+sd]);ax_=(b_-a)/np.linalg.norm(b_-a);M_=np.eye(3)*.3+.7*np.outer(ax_,ax_)
    sl_v=np.nonzero((bd['side']==1)&(P0[:,0]*sg>.15)&~lv&(P0[:,2]>1.05)&(P0[:,2]<1.24))[0];near_=(HV[:,0]*sg>.13)&(HV[:,2]>1.05)&(HV[:,2]<1.32);hv,hc=HV[near_],HC[near_];o=(cKDTree(P0[sl_v]).query(hv)[0]<.004)&(cKDTree(P0[bd['lin']]).query(hv)[0]>.012);hv,hc=hv[o],hc[o]
    m=X[lq][:,0]*sg>0;q=(lq[0][m],lq[1][m]);kk=cKDTree(hv@M_).query(X[q]@M_,12,workers=-1)[1];tone[q]=hc[kk].mean(1)*.8
rg_=np.random.default_rng(3);g3=[nd.gaussian_filter(rg_.random((64,64,64)),s,mode='wrap') for s in(1.,.6)];g3=[(g-g.mean())/g.std() for g in g3]
no=np.zeros(ok.shape,'f4');no[yx]=nd.map_coordinates(g3[0],(p*110).T%64,order=1,mode='grid-wrap')*.05+nd.map_coordinates(g3[1],(p*420).T%64,order=1,mode='grid-wrap')*.035
L_=lin[...,None];tn_=(tone*sl[...,None]+np.array([34,33,32],'f4')*(1-sl[...,None]))*(1+no[...,None]);bc=(bc*(1-L_)+tn_*L_).clip(0,255).astype('u1');nm=(nm*(1-L_)+flat*L_).astype('u1')
f=(bc/255.).astype('f4');x,y,h=X[...,0],X[...,1],X[...,2]
lum=lambda f:f@np.array([.3,.59,.11],'f4')
def pull(f,m,t,s):   # towards one hue t, keeping light and dark; s = how much of the old colour stays
    l=lum(f)[...,None];return f*(1-m[...,None])+(l*np.array(t,'f4')+(f-l)*s)*m[...,None]
l=lum(f);mx=f.max(2);sat=(mx-f.min(2))/np.maximum(mx,.02)
f=pull(f,lea*st((.45-sat)/.1)*st((.30-l)/.08),[1.03,1.,.975],.3)
# wrists, neck and fingers came out brown and pink: the same cool grey as the head
f=pull(f,st((own-.3)/.4),[1.0,.985,1.02],.12)
# backs of the ears and head: a brown cast there too
f=pull(f,coat*st((h-1.44)/.02)*st((.34-sat)/.08)*st((lum(f)-.03)/.05),[1.0,.985,1.015],.35)
# metal
l=lum(f);metal=nd.gaussian_filter((st((met-.35)/.3)*st((l-.13)/.08)).astype('f4'),1.0);gm=metal*bigm;f=f*(1-gm[...,None])+(l[...,None]*np.array([1.03,1.0,.95],'f4')*.50+.02)*gm[...,None]
s_=st((spk-.3)/.4)[...,None];f=f*(1-s_)+np.array([.50,.49,.47],'f4')*(.55+1.6*l[...,None])*s_;metal=np.maximum(metal,s_[...,0])
from rpatch import paint
f,pc=paint(f,X,ok,lea);metal=metal*(1-pc);nm=(nm*(1-.6*pc[...,None])+flat*.6*pc[...,None]).astype('u1')
bc=(f.clip(0,1)*255+.5).astype('u1')
rm=rm.astype('f4');R=rm[...,1];soft=np.clip(cloth,0,1);R=np.clip(R,128,205);R=R*(1-soft)+np.maximum(R,222)*soft;R=R*(1-vest)+np.clip(R,172,212)*vest;R=R*(1-metal)+158*metal;fur=np.clip(coat+tip,0,1);R=R*(1-fur)+np.maximum(R,186)*fur;R=R*(1-hair)+np.clip(R,150,190)*hair;R=R*(1-lin)+(222*sl+185*(1-sl))*lin
rm[...,1]=R;rm[...,2]=metal*225;rm=rm.clip(0,255).astype('u1')
ao=np.asarray(Image.open('b_ao.png').convert('L').resize((4096,4096),3));ao=(ao*(1-lin)+195*lin).astype('u1')
Image.fromarray(bc).save('c_basecolor.png',compress_level=1);Image.fromarray(nm).save('c_normal.png',compress_level=1);r=rm.copy();r[...,0]=ao;Image.fromarray(r).save('c_rm.png',compress_level=1)
kd=K.copy();kd[lv]=5
from rseam import seam
kd=seam(kd,P0.astype(float),I_,bd['C']/255.,k['fl'])
np.save('kindv.npy',kd.astype('u1'));print('kinds',np.bincount(kd.astype(int)),'rough',np.percentile(rm[...,1][~bad],[5,50,95]))
