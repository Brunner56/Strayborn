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
    t=np.load('tailc.npz');u=np.load('uvc.npz');T=u['I'];n0=int(t['n0']);vc=t['vc'];q=np.nonzero(T.max(1)<n0)[0];uv=u['uv'][q];T=T[q];V=vc[T];e=1e9;c_=np.load('heat2.npz')['P'][T].mean(1)
    from scipy.spatial import cKDTree
    hp=np.load('hip.npz');tr=cKDTree(hp['V']);HC=hp['C'].astype('f4');PP=np.load('heat2.npz')['P']
    for w in([.6,.2,.2],[.2,.6,.2],[.2,.2,.6]):
        p=(uv*np.array(w)[None,:,None]).sum(1);S=bc[((1-p[:,1])*4096).astype(int).clip(0,4095),(p[:,0]*4096).astype(int).clip(0,4095)].astype('f4');kn=tr.query((PP[T]*np.array(w)[None,:,None]).sum(1),10,workers=-1)[1];K=HC[kn];e=np.minimum(e,np.maximum(K.min(1)-S,S-K.max(1)).max(1))
    e[(c_[:,1]>-.09)&(c_[:,2]>1.05)&(c_[:,2]<1.6)&(np.abs(c_[:,0])<.2)]=0;hw=np.load('wts2.npz')['F'][T][:,:,4].mean(1);e[hw>.5]=0;e[(c_[:,0]>.163)&(c_[:,0]<.235)&(c_[:,1]>-.16)&(c_[:,1]<-.08)&(c_[:,2]>.832)&(c_[:,2]<1.018)]=99;n=len(vc);k=np.clip((e-14)/12,0,1);vk=np.zeros(n);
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

# neutral greys: the delit texture leans mauve on black leather and pink on rubber and steel
f=(bc/255.).astype('f4');mx=f.max(2);mn=f.min(2);sat=(mx-mn)/np.maximum(mx,.02);l=f@np.array([.3,.59,.11],'f4')
mauve=np.clip((f[...,2]-f[...,1])/np.maximum(mx,.02)/.08,0,1)*np.clip((.5-sat)/.15,0,1)
pink=np.clip((.24-sat)/.08,0,1)*np.clip((l-.3)/.15,0,1)*.6
k=np.maximum(mauve*.8,pink)[...,None];f=f*(1-k)+(l[...,None]*np.array([1.02,1,.97],'f4'))*k
# edits placed by where each texel sits on the body
X=np.load('pos.npy').astype('f4');x,y,h=X[...,0],X[...,1],X[...,2];ok=h>0;bx=lambda v,a,b,e:np.clip((v-a)/e,0,1)*np.clip((b-v)/e,0,1)
L=lambda f:f@np.array([.3,.59,.11],'f4')
mx=f.max(2);st=(mx-f.min(2))/np.maximum(mx,.02);hue=(f[...,1]-f[...,2])/np.maximum(mx-f.min(2),.02)
# coat: greyer, as on the concept sheet, the ears most of all
head=ok&(h>1.50)&~((h<1.62)&(y>-.09));w=np.where(head,.32+.55*bx(h,1.70,9,.03)*(np.abs(x+.045)>.035),0);w=np.where(head&(y>-.23),np.maximum(w,.85*np.clip((st-.36)/.1,0,1)),w);w=np.where(ok&(np.abs(x)>.2)&(h>1.05)&(h<1.205),.72,w)
f=f*(1-w[...,None])+(L(f)[...,None]*np.array([1.03,1,.96],'f4'))*w[...,None]
# leather and rust lean pink: turn them to brown
rb=np.clip((.40-hue)/.2,0,1)*np.clip((st-.12)/.1,0,1)*(~head)*.75;g2=f[...,2]+(f[...,0]-f[...,2])*.46;f[...,1]=f[...,1]*(1-rb)+np.maximum(g2,f[...,1])*rb
# the shirt's neckline came out as a strip of bare skin
nk=ok*np.maximum(bx(h,1.435,1.485,.004)*bx(x,-.135,.105,.01)*(y<-.10),bx(h,1.435,1.505,.004)*bx(x,-.17,.14,.01)*(np.abs(x+.015)>.07)*(y<-.03))*np.clip((.62-hue)/.12,0,1)*np.clip((st-.1)/.08,0,1);f=f*(1-nk[...,None])+np.array([.10,.097,.098],'f4')*nk[...,None]
# rust stains on the back: collar studs and the scars beside the seams go neutral
rs=ok*(y>-.06)*np.maximum(bx(h,1.485,1.56,.004)*(h<1.56),bx(h,1.28,1.405,.006)*bx(np.abs(x+.01),.07,.165,.008))*np.clip((st-.25)/.1,0,1)*.85;f=f*(1-rs[...,None])+(L(f)[...,None]*.8)*rs[...,None]
nk=ok*bx(h,1.462,1.516,.004)*bx(x,.008,.085,.006)*(y<-.06)*np.clip((.62-hue)/.1,0,1)*np.clip((st-.34)/.08,0,1);f=f*(1-nk[...,None])+np.array([.10,.097,.098],'f4')*nk[...,None]
l=L(f);sm=ok*bx(x,.14,.235,.006)*bx(h,1.005,1.075,.006)*bx(y,-.21,-.05,.01)*np.clip((l-.30)/.1,0,1)*np.clip((.34-st)/.06,0,1);f=f*(1-sm[...,None])+np.array([.14,.125,.115],'f4')*sm[...,None]
# the glove's edge starts where the coat does: no bare pale band between them
gl_=ok*(np.abs(x)>.2)*bx(h,1.02,1.071,.004)*np.clip((L(f)-.24)/.08,0,1)*np.clip((.30-st)/.06,0,1);f=f*(1-gl_[...,None])+np.array([.13,.12,.115],'f4')*gl_[...,None]
# pale scraps in the armpits stretch into a tan web when an arm goes up: plain dark leather there
ax=np.abs(x+.015);l=L(f);ap=ok*bx(ax,.125,.245,.01)*bx(h,1.17,1.425,.01)*bx(y,-.165,.034,.01)*np.clip((l-.15)/.08,0,1);tg=np.array([.150,.143,.138],'f4')*(.8+.6*np.clip(l,0,.6))[...,None];f=f*(1-ap[...,None])+tg*ap[...,None]
bc=(f.clip(0,1)*255+.5).astype('u1')

# the rebuilt tail takes its colours from the ones measured round the sculpted tail
t=np.load('tailc.npz');RC=t['rm'];u=np.load('uvc.npz');T=u['I'];n0=int(t['n0']);q=T.min(1)>=n0;col=(t['col'].clip(0,1)**(1/2.2)*255);tm=np.zeros(bc.shape[:2],bool);bc=bc.copy();nm=nm.copy();rm=rm.copy()
for tri,vi in zip(u['uv'][q],T[q]-n0):
    p=tri*[4096,-4096]+[0,4096];lo=np.floor(p.min(0)-3).astype(int).clip(0);hi=np.ceil(p.max(0)+3).astype(int).clip(0,4095)
    X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5);d=(p[1,0]-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(p[1,1]-p[0,1])
    if abs(d)<1e-6:continue
    b=((X-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(Y-p[0,1]))/d;c=((p[1,0]-p[0,0])*(Y-p[0,1])-(X-p[0,0])*(p[1,1]-p[0,1]))/d;a=1-b-c
    e=3/max(1,np.sqrt(abs(d)));inn=(a>-1e-3)&(b>-1e-3)&(c>-1e-3);near=(a>-e)&(b>-e)&(c>-e);sl=np.s_[lo[1]:hi[1]+1,lo[0]:hi[0]+1]
    m=inn|(near&~tm[sl]);v=(a[...,None]*col[vi[0]]+b[...,None]*col[vi[1]]+c[...,None]*col[vi[2]]).clip(0,255).astype('u1')
    bc[sl][m]=v[m];nm[sl][m]=(128,128,255);rm[sl][m]=(a[...,None]*RC[vi[0]]+b[...,None]*RC[vi[1]]+c[...,None]*RC[vi[2]]).clip(0,255)[m];tm[sl]|=inn
ao=np.asarray(Image.open('b_ao.png').convert('L').resize((4096,4096),3))
np.save('bad.npy',bad)
Image.fromarray(bc).save('c_basecolor.png',compress_level=1);Image.fromarray(nm).save('c_normal.png',compress_level=1)
r=rm.copy();r[...,0]=ao[...]
Image.fromarray(r).save('c_rm.png',compress_level=1)
print('rough',np.percentile(rm[...,1][~bad],[5,50,95]),'metal',np.percentile(rm[...,2][~bad],[5,50,95]),'ao',np.percentile(ao[~bad],[5,50,95]))
