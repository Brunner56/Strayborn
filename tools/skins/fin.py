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
    for w in([.6,.2,.2],[.2,.6,.2],[.2,.2,.6],[1/3]*3):
        p=(uv*np.array(w)[None,:,None]).sum(1);S=bc[((1-p[:,1])*4096).astype(int).clip(0,4095),(p[:,0]*4096).astype(int).clip(0,4095)].astype(float);e=np.minimum(e,np.maximum(V.min(1)-S,S-V.max(1)).max(1))
    e[(c_[:,1]>-.09)&(c_[:,2]>1.05)&(np.abs(c_[:,0])<.2)]=0;n=len(vc);k=np.clip((e-14)/12,0,1);vk=np.zeros(n);
    for i in range(3):np.maximum.at(vk,T[:,i],k)
    # specks on the muzzle (whisker roots of spikes that were smoothed away)
    P=np.load('heat2.npz')['P'][:n0];C2=vc[:n0].copy();L=C2@[.3,.59,.11]
    from scipy.spatial import cKDTree
    m=np.nonzero((P[:,2]>1.462)&(P[:,2]<1.512)&(P[:,1]<-.24)&(np.abs(P[:,0]+.022)<.06)&~((np.hypot(P[:,0]+.033,P[:,2]-1.462)<.026)))[0]
    m=m[~((np.abs(P[m,2]-1.52)<.017)&(np.abs(np.abs(P[m,0]+.021)-.0405)<.026))];tr=cKDTree(P[m]);nb=tr.query_ball_point(P[m],.013);md=np.array([np.median(C2[m[j]],0) for j in nb]);s=L[m]<(md@[.3,.59,.11])*.86;hit=np.array([s[tr.query_ball_point(P[i],.003)].any() for i in m]);vc[m[hit]]=md[hit];vk[m[hit]]=1;print('muzzle specks',hit.sum())
    bc=bc.copy();G=np.zeros(bc.shape[:2],'f4');sel=np.nonzero(vk[T].max(1)>.02)[0];print('repainted faces',len(sel),'of',len(T))
    for z in sel:
        p=uv[z]*[4096,-4096]+[0,4096];vi=T[z];lo=np.floor(p.min(0)-2).astype(int).clip(0);hi=np.ceil(p.max(0)+2).astype(int).clip(0,4095);X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5);d=(p[1,0]-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(p[1,1]-p[0,1])
        if abs(d)<1e-6:continue
        b=((X-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(Y-p[0,1]))/d;c=((p[1,0]-p[0,0])*(Y-p[0,1])-(X-p[0,0])*(p[1,1]-p[0,1]))/d;a=1-b-c;m=(a>-.02)&(b>-.02)&(c>-.02);sl=np.s_[lo[1]:hi[1]+1,lo[0]:hi[0]+1]
        w=np.stack([a,b,c],-1).clip(0,1);g=(w@vk[vi])[...,None];g=g*g*(3-2*g);G[sl][m]=g[...,0][m];bc[sl][m]=(bc[sl]*(1-g)+(w@vc[vi])*g)[m].clip(0,255).astype('u1')
    return bc,G
bc,G=fix(bc);G=G[...,None];flat=np.array([128,128,255]);nm=(nm*(1-G)+flat*G).astype('u1');rr=rm.copy();rr[...,1]=np.maximum(rm[...,1],150);rr[...,2]=0;rm=(rm*(1-G)+rr*G).astype('u1')

# neutral greys: the delit texture leans mauve on black leather and pink on rubber and steel
f=(bc/255.).astype('f4');mx=f.max(2);mn=f.min(2);sat=(mx-mn)/np.maximum(mx,.02);l=f@np.array([.3,.59,.11],'f4')
mauve=np.clip((f[...,2]-f[...,1])/np.maximum(mx,.02)/.08,0,1)*np.clip((.5-sat)/.15,0,1)
pink=np.clip((.24-sat)/.08,0,1)*np.clip((l-.3)/.15,0,1)*.6
k=np.maximum(mauve*.8,pink)[...,None];f=f*(1-k)+(l[...,None]*np.array([1.02,1,.97],'f4'))*k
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
# the belt panel gets its own surface: colour, stitching, grain and worn edges, with the matching normals
import panel
C_,H_,R_=panel.paint();Hz,Hx=np.gradient(H_,panel.R0);P_=np.load('heat2.npz')['P'];p0,p1=int(t['p0']),int(t['p1']);q=(T.min(1)>=p0)&(T.max(1)<p1);pm=np.zeros(bc.shape[:2],bool)
for tri,vi in zip(u['uv'][q],T[q]):
    p=tri*[4096,-4096]+[0,4096];lo=np.floor(p.min(0)-3).astype(int).clip(0);hi=np.ceil(p.max(0)+3).astype(int).clip(0,4095);X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5);E=np.stack([p[1]-p[0],p[2]-p[0]],1);d=np.linalg.det(E)
    if abs(d)<1e-6:continue
    J=np.stack([P_[vi[1]]-P_[vi[0]],P_[vi[2]]-P_[vi[0]]],1)@np.linalg.inv(E);g=np.linalg.inv(E)@np.stack([X.ravel()-p[0,0],Y.ravel()-p[0,1]]);b,c=g;e=3/max(1,np.sqrt(abs(d)));inn=((b>-1e-3)&(c>-1e-3)&(b+c<1.001)).reshape(X.shape);near=((b>-e)&(c>-e)&(b+c<1+e)).reshape(X.shape);sl=np.s_[lo[1]:hi[1]+1,lo[0]:hi[0]+1];m=inn|(near&~pm[sl])
    W=P_[vi[0]][:,None]+J@np.stack([X.ravel()-p[0,0],Y.ravel()-p[0,1]]);W=W.reshape(3,*X.shape)[:,m];lx,ly=np.linalg.norm(J,axis=0);hx,hz=panel.at(Hx,W[0],W[2]),panel.at(Hz,W[0],W[2])
    n=np.stack([-(hx*J[0,0]+hz*J[2,0])/lx,(hx*J[0,1]+hz*J[2,1])/ly,np.ones(len(hx))],-1);n/=np.linalg.norm(n,axis=1,keepdims=True)
    bc[sl][m]=(panel.at(C_,W[0],W[2])**(1/2.2)*255).clip(0,255);nm[sl][m]=(n*127.5+127.5).round();rr=np.stack([0*hx+255,panel.at(R_,W[0],W[2]),0*hx],-1);rm[sl][m]=rr;pm[sl]|=inn
ao=np.asarray(Image.open('b_ao.png').convert('L').resize((4096,4096),3))
np.save('bad.npy',bad)
Image.fromarray(bc).save('c_basecolor.png',compress_level=1);Image.fromarray(nm).save('c_normal.png',compress_level=1)
r=rm.copy();r[...,0]=ao[...]
Image.fromarray(r).save('c_rm.png',compress_level=1)
print('rough',np.percentile(rm[...,1][~bad],[5,50,95]),'metal',np.percentile(rm[...,2][~bad],[5,50,95]),'ao',np.percentile(ao[~bad],[5,50,95]))
