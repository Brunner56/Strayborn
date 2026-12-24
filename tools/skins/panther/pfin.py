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
# what every texel is, from pkind.py
k=np.load('kind.npz');K=k['K'];n=len(P0);d,kn=cKDTree(P0).query(p,4,workers=-1);w=1/(d+4e-4)**2;w/=w.sum(1,keepdims=True)
def tex(v):
    o=np.zeros(ok.shape,'f4');o[yx]=(v.astype('f4')[kn]*w).sum(1);return o
vel,cuff,shirt,chain,bk,btn,claw=[tex(k[q]) for q in('vel','cuff','shirt','chain','bk','btn','claw')];lea=tex(K==3);coat=tex(K==1);tip=tex(K==6);cloth0=tex(K==0)
sg=lambda v,a=.35,b=.3:st((v-a)/b);L3=lambda v:v[...,None]
f=(bc/255.).astype('f4');x,y,h=X[...,0],X[...,1],X[...,2];lum=lambda f:f@np.array([.3,.59,.11],'f4')
def cols():
    l=lum(f);mx=f.max(2);return l,(mx-f.min(2))/np.maximum(mx,.02),(f[...,0]-np.maximum(f[...,1],f[...,2]))/np.maximum(mx,.02)
l,sat,red=cols()
rg_=np.random.default_rng(3);g3=[nd.gaussian_filter(rg_.random((64,64,64)),s,mode='wrap') for s in(1.,.6)];g3=[(g-g.mean())/g.std() for g in g3]
no=np.zeros(ok.shape,'f4');no[yx]=nd.map_coordinates(g3[0],(p*110).T%64,order=1,mode='grid-wrap')*.05+nd.map_coordinates(g3[1],(p*420).T%64,order=1,mode='grid-wrap')*.035
# the lining cut into each armpit, and the deep fold it was cut along, take the velvet's own colour
lv=np.zeros(n,bool);lv[bd['lin']]=True;fc=lv[u['I']].any(1);im=Image.new('L',(4096,4096));dr=ImageDraw.Draw(im)
for q in u['uv'][fc]*[4096,-4096]+[0,4096]:dr.polygon([tuple(v) for v in q],fill=255,outline=255)
lin=nd.gaussian_filter(np.asarray(im)/255.,1.0).astype('f4');nr=np.nonzero(ok&(np.abs(x)>.13)&(np.abs(x)<.27)&(h>1.24)&(h<1.42));pf=X[nr]
wf=np.maximum(st(1.35-cKDTree(P0[bd['lin']]).query(pf,workers=-1)[0]/.013),st(1.4-cKDTree(bd['pit']).query(pf,workers=-1)[0]/.022));e_=np.zeros(ok.shape,'f4');e_[nr]=wf;lin=np.maximum(lin,e_)
f=f*(1-L3(lin))+np.array([.20,.046,.071],'f4')*(1+L3(no))*L3(lin);nm=(nm*(1-L3(lin))+flat*L3(lin)).astype('u1')
l,sat,red=cols()
# velvet: one deep crimson, the painted-on sheen pressed down (the game adds its own); the braid is black cord, the buttons bright metal
V=sg(vel);rs=nd.gaussian_filter(np.where(ok,red,.6).astype('f4'),1.3);grey=st((.34-rs)/.16)
bv=np.nonzero(k['btn'])[0];nb_=np.nonzero(V>.2);bt=np.zeros(ok.shape,'f4');bt[nb_]=st((.0045-cKDTree(P0[bv]).query(X[nb_],workers=-1)[0])/.002);but=nd.gaussian_filter(bt*grey*st((l-.17)/.08),.8);cord=V*grey*(1-lin)*(1-but)
# the buttons, the necklace and the fang are modelled apart (gear2.py): what the sculpt had there is painted over as plain velvet and shirt
G2=np.load('gear2.npz');o1=sg(tex((G2['old']==1).astype(float)),.30,.25);o2=sg(tex((G2['old']==2).astype(float)),.30,.25);cord=cord*(1-o1);but=but*0
# an even edge for the braid: the painted one is ragged
# (evened out in space, not on the picture, so it also runs true across the cuts of the atlas; crumbs away from any braid go)
q_=np.nonzero(V>.2);H_=.0016;Xq=X[q_];g0=Xq.min(0)-.02;Gi=((Xq-g0)/H_);sh3=tuple(np.ceil(Gi.max(0)+12).astype(int));J_=np.ravel_multi_index(np.round(Gi).astype(int).T,sh3);ct=np.bincount(J_,minlength=np.prod(sh3)).reshape(sh3).astype('f4');cs_=np.bincount(J_,cord[q_],np.prod(sh3)).reshape(sh3).astype('f4');cs_/=np.maximum(ct,1);ct=(ct>0).astype('f4')
nu_=nd.gaussian_filter(cs_*ct,2.1);nu_/=np.maximum(nd.gaussian_filter(ct,2.1),1e-4);lb_,nl_=nd.label(nu_*(nd.binary_dilation(ct>0,iterations=1))>.42);sz_=np.bincount(lb_.ravel());sz_[0]=0;nu_*=np.where(nd.grey_dilation(sz_[lb_],size=3)>1500,1,0);cord[:]=0;cord[q_]=st((nd.map_coordinates(nu_,Gi.T,order=1)-.36)/.14);cord*=1-o1
lp=.115*(np.maximum(l,.01)/.115)**.62;tv=L3(lp)*np.array([1.62,.35,.54],'f4')*(1+L3(no)*.6);tc=L3(np.minimum(.028+.26*l,.105))*np.array([1.0,.97,1.0],'f4')
tv=tv*(1-L3(o1))+np.array([1.62,.35,.54],'f4')*(.128+.03*no[...,None])*L3(o1)
f=f*(1-L3(V))+(tv*(1-L3(cord))+tc*L3(cord))*L3(V)
# coat: true black, no blue and no jacket red in it; a little life left in its rosettes
F_=np.maximum(sg(coat),sg(tip));l=lum(f);lf=.026+.72*l*(np.maximum(l,.01)/.24)**.55;f=f*(1-L3(F_))+np.clip(L3(lf),.036,.40)*np.array([.86,.93,1.12],'f4')*L3(F_)
# plain cloth: black cotton shirt, faded black denim, a grey satin lining on the turned-up cuffs
S_=np.maximum(sg(shirt)*(1-sg(chain)),o2);l=l*(1-o2)+.13*o2;f=f*(1-L3(S_))+(L3(.10+(l-.13)*.45))*np.array([1.0,.975,1.0],'f4')*(1+L3(no)*.8)*L3(S_)
C_=sg(cuff);f=f*(1-L3(C_))+L3(np.clip(.27+(l-.36)*.55,.06,.5))*np.array([1.02,.99,.97],'f4')*(1+L3(no)*.5)*L3(C_)
D_=sg(cloth0)*(1-S_)*(1-C_)*(1-V);f=f*(1-L3(D_))+(L3(l)+(f-L3(l))*.35)*np.array([1.01,1.,1.0],'f4')*L3(D_)
# black leather reads slightly green or blue under the stage lights: take the cast out
Le_=sg(lea);f=f*(1-L3(Le_))+(L3(l)*.80+(f-L3(l))*.15)*np.array([1.03,1.,.975],'f4')*L3(Le_)
# the armpit lining is velvet all over, also where it runs close by the shirt
S_=S_*(1-lin);D_=D_*(1-lin);f=f*(1-L3(lin))+np.array([.16,.036,.056],'f4')*(1+L3(no)*.6)*L3(lin)
# claws: dark polished horn
Cw=sg(claw,.45,.2);f=f*(1-L3(Cw))+L3(np.clip(.07+l*.55,.05,.3))*np.array([1.06,1.,.93],'f4')*L3(Cw)
# metal: chains, buckles, buttons, pendant, eyelets
l0=lum((bc/255.).astype('f4'));mx=(bc/255.).max(2);s0=(mx-(bc/255.).min(2))/np.maximum(mx,.02)
metal=np.maximum.reduce([sg(chain)*st((l0-.20)/.10),sg(bk,.3)*st((l0-.24)/.10),but,Le_*st((l0-.40)/.09)*st((.22-s0)/.06)*(h>.1)]).astype('f4');metal=nd.gaussian_filter(metal,.9)*(1-np.maximum(o1,o2))
f=f*(1-L3(metal))+(L3(l0)*np.array([1.02,1.0,.97],'f4')*.50+.05)*L3(metal)
bc=(f.clip(0,1)*255+.5).astype('u1')
# roughness: cloth and fur are matt, leather keeps a soft sheen, claws shine
rm=rm.astype('f4');R=np.clip(rm[...,1],138,205)
soft=np.maximum.reduce([S_,D_*(1-sg(chain)),V]);R=R*(1-soft)+np.maximum(R,222)*soft;R=R*(1-C_)+168*C_;R=R*(1-cord)+176*cord;R=R*(1-F_)+np.maximum(R,186)*F_;R=R*(1-Cw)+88*Cw;R=R*(1-metal)+128*metal
rm[...,1]=R;rm[...,2]=metal*228;rm=rm.clip(0,255).astype('u1')
ao=np.asarray(Image.open('b_ao.png').convert('L').resize((4096,4096),3));ao=(ao*(1-lin)+195*lin).astype('u1')
# velvet hides its crumbs: only broad folds stay in its relief
nb_=np.stack([nd.gaussian_filter(nm[...,i].astype('f4'),3.) for i in range(3)],-1);v3=L3(V*(1-cord)*(1-lin)*.8);nm=(nm*(1-v3)+(nb_*.55+np.array([128,128,255])*.45)*v3).astype('u1');del nb_
fl_=np.maximum(o1,o2)[...,None];nm=(nm*(1-fl_)+np.array([128,128,255])*fl_).astype('u1');ao=(ao*(1-fl_[...,0])+210*fl_[...,0]).astype('u1');r=rm.copy();r[...,0]=ao
# the finished colours, not the raw ones, run on past the edge of every scrap: from a few steps away the picture is read at a coarser size and would pick up what lies between them
bd_=nd.binary_dilation(np.asarray(Image.open('b_basecolor.png').convert('RGB')).max(2)<4,iterations=1);bd_=(nd.binary_opening(bd_,iterations=1)&(lin<.3))|~ok;ix=nd.distance_transform_edt(bd_,return_distances=False,return_indices=True);bc=bc[ix[0],ix[1]];r=r[ix[0],ix[1]];nm=nm[ix[0],ix[1]]
a_,b_,c_=G2['sq'];h_=c_-6;sl=np.s_[a_-h_:a_+h_,b_-h_:b_+h_];bc[sl]=(118,117,115);r[sl]=(235,74,228);nm[sl]=(128,128,255)
for q,i,g in(('basecolor',bc,91),('rm',r,88),('normal',nm,90)):Image.fromarray(i).save(f'x_{q}.jpg',quality=g,subsampling=0)
kd=K.copy();sh_=lambda d,r:st(1.35-d/r);lz=(np.abs(P0[:,0])>.13)&(np.abs(P0[:,0])<.27)&(P0[:,2]>1.24)&(P0[:,2]<1.42)
kd[kd==5]=0;kd[(sh_(cKDTree(P0[bd['lin']]).query(P0)[0],.012)*lz>.55)|lv]=11;kd[G2['old']==1]=10;kd[G2['old']==2]=0   # 11: velvet deep inside the armpit
np.save('kindv.npy',kd.astype('u1'));print('kinds',np.bincount(kd.astype(int)),'metal',(metal>.5).mean())
