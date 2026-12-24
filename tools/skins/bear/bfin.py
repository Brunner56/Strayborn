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
u=np.load('uvc.npz');bd=np.load('body.npz');P0=np.load('heat2b.npz')['P'];X=np.load('pos.npy').astype('f4');ok=X[...,2]>0;yx=np.nonzero(ok);p=X[yx]
# what every texel is, from bkind.py
k=np.load('kind.npz');K=k['K'];d,kn=cKDTree(P0).query(p,4,workers=-1);w=1/(d+4e-4)**2;w/=w.sum(1,keepdims=True)
def tex(v,s=0):
    o=np.zeros(ok.shape,'f4');o[yx]=(v.astype('f4')[kn]*w).sum(1);return o
fl,shirt,chain,bk,stud=[tex(k[q]) for q in('fl','shirt','chain','bk','stud')];lea=tex(K==3);coat=tex(K==1);tip=tex(K>=5);cloth0=tex(K==0);cor=np.zeros(ok.shape,'f4')
# the armpit lining (mpit.py) has no sculpt behind it: black flannel shadow on the sleeve's side, vest leather on the other
lv=np.zeros(len(P0),bool);lv[bd['lin']]=True;fc=lv[u['I']].any(1);im=Image.new('L',(4096,4096));dr=ImageDraw.Draw(im)
for q in u['uv'][fc]*[4096,-4096]+[0,4096]:dr.polygon([tuple(v) for v in q],fill=255,outline=255)
lin=nd.gaussian_filter(np.asarray(im)/255.,1.0).astype('f4')
nr=np.nonzero(ok&(np.abs(X[...,0])>.17)&(np.abs(X[...,0])<.30)&(X[...,2]>1.10)&(X[...,2]<1.33));pf=X[nr]
wf=np.maximum(st(1.35-cKDTree(P0[bd['lin']]).query(pf,workers=-1)[0]/.013),st(1.4-cKDTree(bd['pit']).query(pf,workers=-1)[0]/.022));e_=np.zeros(ok.shape,'f4');e_[nr]=wf;lin=np.maximum(lin,e_)
sid=np.zeros(len(P0));sid[bd['side']==1]=1;I_=u['I']
# lining vertices take the side of the faces they hang from
from scipy.sparse import coo_matrix,diags
n=len(P0);E=np.concatenate([I_[:,[0,1]],I_[:,[1,2]],I_[:,[2,0]]]);E=np.concatenate([E,E[:,::-1]]);A=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)).tocsr();A.data[:]=1
flv=k['fl'].astype(float);un=lv.copy();val=np.where(un,np.nan,flv)
for _ in range(60):
    if not np.isnan(val).any():break
    v0=np.nan_to_num(val);c0=(~np.isnan(val)).astype(float);s_=A@v0;c_=A@c0;q=np.isnan(val)&(c_>0);val[q]=s_[q]/c_[q]
val=np.nan_to_num(val);np.save('linside.npy',val);sl=(tex(val)>.5).astype('f4');sl=nd.gaussian_filter(sl,1)
rg_=np.random.default_rng(3);g3=[nd.gaussian_filter(rg_.random((64,64,64)),s,mode='wrap') for s in(1.,.6)];g3=[(g-g.mean())/g.std() for g in g3]
no=np.zeros(ok.shape,'f4');no[yx]=nd.map_coordinates(g3[0],(p*110).T%64,order=1,mode='grid-wrap')*.05+nd.map_coordinates(g3[1],(p*420).T%64,order=1,mode='grid-wrap')*.035
# buffalo checks run on over the sleeve's lining
ua=np.zeros(ok.shape,'f4');ub=ua.copy();_ax=np.sign(X[...,0]);d3=np.stack([_ax*.35,0*_ax,-.94+0*_ax],-1);ua[ok]=(X[ok]*d3[ok]).sum(1);ub[ok]=X[...,1][ok];ck=lambda v:st((np.sin(v*np.pi/.030)+.12)/.24);chk=1-.42*(ck(ua)+ck(ub))
L_=lin[...,None];tone=(np.array([96,17,27],'f4')*chk[...,None]*sl[...,None]+np.array([34,33,32],'f4')*(1-sl[...,None]))*(1+no[...,None]);bc=(bc*(1-L_)+tone*L_).clip(0,255).astype('u1');nm=(nm*(1-L_)+flat*L_).astype('u1')
f=(bc/255.).astype('f4');x,y,h=X[...,0],X[...,1],X[...,2]
lum=lambda f:f@np.array([.3,.59,.11],'f4')
# black leather reads slightly green under the warm lights: take the cast out of anything dark and nearly grey; the shirt is plain black cotton
l=lum(f);mx=f.max(2);sat=(mx-f.min(2))/np.maximum(mx,.02);gc=lea*st((.42-sat)/.1)*(1-fl);f=f*(1-gc[...,None])+(l[...,None]+(f-l[...,None])*.35)*np.array([1.03,1.,.975],'f4')*gc[...,None]
sh=st((shirt-.35)/.3);tn=(.092+(l-.105)*.45)[...,None]*np.array([1.0,.97,1.0],'f4')*(1+no[...,None]*.8);f=f*(1-sh[...,None])+tn*sh[...,None]
# red cotton smeared onto the vest's side where the sleeve was cut free
sm_=ok*(np.abs(x)>.15)*(np.abs(x)<.29)*(h>1.10)*(h<1.33)*st((lea-.4)/.3)*st((f[...,0]-f[...,1]-.03)/.04);f=f*(1-sm_[...,None])+np.array([.135,.13,.125],'f4')*sm_[...,None]
# metal: chains, buckle, studs, zip teeth
l=lum(f);mx=f.max(2);sat=(mx-f.min(2))/np.maximum(mx,.02);tm=rm[...,2]/255.
metal=np.maximum.reduce([st((chain-.35)/.3)*st((l-.12)/.08),st((bk-.4)/.3)*st((l-.22)/.08),lea*(h>.93)*(h<1.52)*(np.abs(x)<.26)*(y<-.05)*st((l-.30)/.08)*st((.16-sat)/.05)*.9]);metal=nd.gaussian_filter(metal.astype('f4'),1.0)
f=f*(1-metal[...,None])+(l[...,None]*np.array([1.03,1.0,.95],'f4')*.95+.02)*metal[...,None]
# skin in the left knee's rip: the dark brown of his arms
r_,g_,b_=f[...,0],f[...,1],f[...,2]
knee=ok*st((h-.40)/.01)*st((.60-h)/.01)*(y<-.03)*(cloth0>.5)*st((r_-b_-.045)/.03)*st((r_/np.maximum(g_,.02)-1.12)/.08);tg=np.array([.26,.18,.12],'f4')*(.45+1.1*l[...,None]);f=f*(1-knee[...,None])+tg*knee[...,None]
bc=(f.clip(0,1)*255+.5).astype('u1')
# roughness: cotton and denim are matt, leather keeps a soft sheen
rm=rm.astype('f4');R=rm[...,1];soft=np.maximum.reduce([sh,st((fl-.35)/.3),cloth0*(1-st((chain-.2)/.3))]);soft=np.clip(soft,0,1)
R=np.clip(R,128,205);R=R*(1-soft)+np.maximum(R,222)*soft;R=R*(1-metal)+118*metal;fur=np.maximum(coat,tip);R=R*(1-fur)+np.maximum(R,186)*fur
R=R*(1-lin)+(222*sl+165*(1-sl))*lin
rm[...,1]=R;rm[...,2]=np.maximum(rm[...,2]*0,metal*225);rm=rm.clip(0,255).astype('u1')
ao=np.asarray(Image.open('b_ao.png').convert('L').resize((4096,4096),3));ao=(ao*(1-lin)+195*lin).astype('u1')
Image.fromarray(bc).save('c_basecolor.png',compress_level=1);Image.fromarray(nm).save('c_normal.png',compress_level=1);r=rm.copy();r[...,0]=ao;Image.fromarray(r).save('c_rm.png',compress_level=1)
sh_=lambda d,r:st(1.35-d/r);lin_v=np.where((np.abs(P0[:,0])>.17)&(np.abs(P0[:,0])<.30)&(P0[:,2]>1.10)&(P0[:,2]<1.33),sh_(cKDTree(P0[bd['lin']]).query(P0)[0],.016),0);kd=K.copy();kd[kd==5]=0;kd[lv]=5;kd[(lin_v>.55)&~lv]=5;
# buttons, pins and the name plate on the vest stay metal when the vest is dyed: [where, how big]
for c,r in [([0.1761, -0.1972, 1.3765], 0.0135), ([0.1191, -0.2189, 1.3601], 0.0145), ([-0.1483, -0.2294, 1.0555], 0.0125), ([-0.1325, -0.2407, 0.9684], 0.0105), ([0.1528, -0.2299, 1.0274], 0.0205), ([0.1244, -0.2475, 0.9652], 0.0105), ([0.1891, -0.1872, 0.9719], 0.0105), ([-0.1784, -0.1983, 1.3725], 0.0135), ([0.2179, -0.1413, 1.0117], 0.0085), ([0.2129, -0.1516, 1.0114], 0.0085), ([0.2232, -0.1282, 1.014], 0.0085)]:kd[(np.linalg.norm(P0-np.array(c),axis=1)<r)&(kd==3)]=4
from bseam import seam
kd=seam(kd,P0.astype(float),I_,bd['C']/255.,k['fl'])
np.save('kindv.npy',kd.astype('u1'));print('kinds',np.bincount(kd.astype(int)),'rough',np.percentile(rm[...,1][~bad],[5,50,95]))
