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

# the armpit lining (mpit.py) has no sculpt behind it: plain worn leather in the jacket's own tone
from PIL import ImageDraw
u=np.load('uvc.npz');bd=np.load('body.npz');lv=np.zeros(len(bd['P']),bool);lv[bd['lin']]=True;fl=lv[u['I']].any(1);im=Image.new('L',(4096,4096));dr=ImageDraw.Draw(im)
for p in u['uv'][fl]*[4096,-4096]+[0,4096]:dr.polygon([tuple(q) for q in p],fill=255,outline=255)
lin=nd.gaussian_filter(np.asarray(im)/255.,1.0).astype('f4')[...,None];rg_=np.random.default_rng(3);X=np.load('pos.npy',mmap_mode='r');
# the crease it was cut along was baked in deep shadow; fade the jacket into the same leather there so no dark shreds open up when the arm lifts
from scipy.spatial import cKDTree
Xf=np.asarray(X).astype('f4');nz_=np.nonzero((np.abs(Xf[...,0])>.09)&(np.abs(Xf[...,0])<.23)&(Xf[...,2]>1.10)&(Xf[...,2]<1.30));pf=Xf[nz_];sm_=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
wf=np.maximum(sm_(1.35-cKDTree(bd['P'][bd['lin']]).query(pf,workers=-1)[0]/.013),sm_(1.4-cKDTree(bd['pit']).query(pf,workers=-1)[0]/.022));c_=bc[nz_].astype('f4');wool=sm_((c_.min(1)-150)/20);wf*=1-wool
e_=np.zeros(bc.shape[:2],'f4');e_[nz_]=wf;lin=np.maximum(lin,e_[...,None]);g3=[nd.gaussian_filter(rg_.random((64,64,64)),s,mode='wrap') for s in(1.,.6)];g3=[(g-g.mean())/g.std() for g in g3]
yx=np.nonzero(lin[...,0]>.01);p=X[yx].astype('f4');no=nd.map_coordinates(g3[0],(p*110).T%64,order=1,mode='grid-wrap')*.05+nd.map_coordinates(g3[1],(p*420).T%64,order=1,mode='grid-wrap')*.035
tone=np.zeros(bc.shape,'f4');tone[yx]=np.array([139,101,66],'f4')*(1+no[:,None]);bc=(bc*(1-lin)+tone*lin).clip(0,255).astype('u1');nm=(nm*(1-lin)+flat*lin).astype('u1');rm=(rm*(1-lin)+np.array([255,158,0])*lin).astype('u1')

# finish by place and colour: every texel knows where it sits on the body
st=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
X=np.load('pos.npy').astype('f4');x,y,h=X[...,0],X[...,1],X[...,2];ok=h>0;bx=lambda v,a,b,e:st((v-a)/e)*st((b-v)/e)
f=(bc/255.).astype('f4');mx=f.max(2);mn=f.min(2);sat=(mx-mn)/np.maximum(mx,.02);l=f@np.array([.3,.59,.11],'f4');r_,g_,b_=f[...,0],f[...,1],f[...,2]
green=st((g_/np.maximum(r_,.02)-.93)/.06)*st((g_/np.maximum(b_,.02)-1.12)/.1)
# hip chains, belt buckle, zips and boot eyelets are metal
hip=ok*(h>.70)*(h<.93)*(np.abs(x)>.055)*(np.abs(x)<.235)
chain=hip*st((l-.26)/.10)*st((sat-.10)/.06)*st((.58-sat)/.06)*(y<.06)*(~((sat>.33)&(r_>g_*1.12)))
buck=ok*bx(x,-.027,.042,.004)*bx(h,.910,.985,.004)*(y<-.17)*st((g_/np.maximum(r_,.02)-.76)/.08)*st((l-.25)/.08)
metal=np.maximum(chain,buck);metal=nd.gaussian_filter(metal,1.2)
f=f*(1-metal[...,None])+(l[...,None]*np.array([1.16,1.0,.68],'f4')*1.12)*metal[...,None]
# the jacket is dusty sand in the design; the game's warm stage grade turns the raw tan to rust, so take that much out of it here
rg=r_/np.maximum(g_,.02);jk=ok*(h>.895)*(h<1.402+(y+.19)*.42)*(~((h<1.075)&(np.abs(x)>.19)))*st((1.62-rg)/.12)*st((rg-1.1)/.08)*st((sat-.2)/.12)
jk=np.maximum(jk,ok*(h>1.03)*(h<=1.075)*(np.abs(x)>.19)*st((1.62-rg)/.12)*st((rg-1.1)/.08)*st((sat-.2)/.12));jk=jk*(1-(y>.018)*(np.abs(x+.04)<.065)*(h<.914));jk=nd.gaussian_filter(jk.astype('f4'),1.5)
l2=(l**1.0)[...,None];f=f*(1-jk[...,None])+(l2+(f-l2)*.66)*1.1*jk[...,None]
# bare pink skin in the knee rips and between cuff and boot: the coat's own tan, so fur can grow there
knee=ok*bx(h,.40,.625,.01)*(y<-.09)*st((r_-g_-.07)/.05)*st((l-.16)/.06);tgt=np.array([.66,.55,.40],'f4')*(.55+.9*l[...,None]);f=f*(1-knee[...,None])+tgt*knee[...,None]
bc=(f.clip(0,1)*255+.5).astype('u1');np.save('knee.npy',knee>.5)
rm=rm.astype('f4');R=rm[...,1]
shirt=ok*(np.abs(x)<.13)*(y<-.10)*(h>.96)*(h<1.33)*st((.24-mx)/.06)
soft=np.maximum.reduce([shirt,green,ok*(h>np.where(y>-.05,1.27,1.2))*(h<1.47)*st((l-.55)/.1)*st((.62-sat)/.1)])
prn=ok*bx(x,-.08,.08,.006)*bx(h,1.05,1.29,.006)*(y<-.13)*st((.2-sat)/.05);soft=np.maximum(soft,prn)
R=np.clip(R,128,205);R=R*(1-soft)+np.maximum(R,222)*soft;R=R*(1-metal)+96*metal;fing=ok*(h<.93)*(np.abs(x)>.25)*(h>.68);R=R*(1-fing)+np.maximum(R,186)*fing   # skin of the fingers, not varnish
rm[...,1]=R;rm[...,2]=np.maximum(rm[...,2]*(1-soft),metal*225);rm=rm.clip(0,255).astype('u1')
# the prints lie flat on the cloth and leather
fl=ok*np.maximum(bx(x,-.085,.085,.012)*bx(h,1.05,1.295,.012)*(y<-.13)*np.maximum(shirt,prn),bx(x,-.13,.13,.012)*bx(h,.99,1.262,.012)*(y>-.04))[...] if 0 else ok*np.maximum(bx(x,-.085,.085,.012)*bx(h,1.05,1.295,.012)*(y<-.13)*st(np.maximum(shirt,prn)*1.5),bx(x,-.125,.125,.012)*bx(h,1.0,1.255,.012)*(y>-.04))
fl=nd.gaussian_filter(fl.astype('f4'),1)[...,None];v=nm/127.5-1;v[...,:2]*=1-.86*fl;v[...,2]=np.sqrt(np.clip(1-(v[...,:2]**2).sum(2),.05,1));nm=((v+1)*127.5).clip(0,255).astype('u1')
ao=np.asarray(Image.open('b_ao.png').convert('L').resize((4096,4096),3))
ao=(ao*(1-lin[...,0])+205*lin[...,0]).astype('u1')
np.save('bad.npy',bad)
Image.fromarray(bc).save('c_basecolor.png',compress_level=1);Image.fromarray(nm).save('c_normal.png',compress_level=1)
r=rm.copy();r[...,0]=ao[...]
Image.fromarray(r).save('c_rm.png',compress_level=1)
print('rough',np.percentile(rm[...,1][~bad],[5,50,95]),'metal',np.percentile(rm[...,2][~bad],[5,50,95]),'ao',np.percentile(ao[~bad],[5,50,95]))
