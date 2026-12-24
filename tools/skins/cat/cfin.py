import numpy as np
from PIL import Image
from scipy import ndimage as nd
import os
flat=np.array([128,128,255])
if os.path.exists('bf.npz') and os.path.getmtime('bf.npz')>max(os.path.getmtime('b_basecolor.png'),os.path.getmtime('b_normal.png')):
    _z=np.load('bf.npz');bc,nm,rm=_z['bc'],_z['nm'],_z['rm']
else:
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
        hw=np.load('wts2.npz')['F'][T][:,:,4].mean(1);e[hw>.5]=0;e[np.load('body.npz')['claw'][T].any(1)]=0;n=len(vc);k=np.clip((e-14)/12,0,1);vk=np.zeros(n);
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
    np.savez('bf.npz',bc=bc,nm=nm,rm=rm)
st=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
from scipy.spatial import cKDTree
from cbase import Base
from cpatch import paint
u=np.load('uvc.npz');bd=np.load('body.npz');P0=np.load('heat2b.npz')['P'].astype(float);X=np.load('pos.npy').astype('f4');ok=X[...,2]>0;yx=np.nonzero(ok);p=X[yx];I_=u['I']
k=np.load('kind.npz');K=k['K'];
if os.path.exists('knn.npz') and os.path.getmtime('knn.npz')>max(os.path.getmtime('pos.npy'),os.path.getmtime('heat2b.npz')):_q=np.load('knn.npz');d,kn=_q['d'],_q['kn']
else:d,kn=cKDTree(P0).query(p,4,workers=-1);d=d.astype('f4');kn=kn.astype('i4');np.savez('knn.npz',d=d,kn=kn)
w=1/(d+4e-4)**2;w/=w.sum(1,keepdims=True)
def tex(v):
    o=np.zeros(ok.shape,'f4');o[yx]=(v.astype('f4')[kn]*w).sum(1);return o
lum=lambda f:f@np.array([.3,.59,.11],'f4')
vest,coat,hand,claw,hair,cloth,lea,wool,face,neck,chainz,spk,buck,ring,lin,arm=[tex(q) for q in(K>=12,K==1,K==6,K==5,K==9,K==0,K==8,K==2,k['face'],k['fur_n'],k['zone'],k['spk'],k['buck'],k['ring'],k['lin'],k['arm'])]
f=(bc/255.).astype('f4');x,y,h=X[...,0],X[...,1],X[...,2];g_=lambda a,s:nd.gaussian_filter(a.astype('f4'),s)
rg=np.random.default_rng(3);g3=[nd.gaussian_filter(rg.random((64,64,64)),s,mode='wrap') for s in(1.,.6)];g3=[(g-g.mean())/g.std() for g in g3]
def noise(fr,i=0):
    o=np.zeros(ok.shape,'f4');o[yx]=nd.map_coordinates(g3[i],(p*fr).T%64,order=1,mode='grid-wrap');return o
def to(f,m,c):return f*(1-m[...,None])+np.asarray(c,'f4')*m[...,None]
def chroma(f):
    mx=f.max(2);mn=f.min(2);return (mx-mn)/np.maximum(mx,.03)
pur=lambda f:st((np.minimum(f[...,0],f[...,2])/np.maximum(f[...,1],.02)-1.35)/.35)
# ---- black fur and hair: the generator left green and brown casts in it. One cool black, with the light and dark of the sculpt kept
l=lum(f);fur=np.clip(coat+hair+arm*(1-cloth)*(1-hand)*(1-claw),0,1)
eye=face*st((np.minimum(f[...,0],f[...,1])/np.maximum(f[...,2],.02)-1.5)/.4)*st((l-.12)/.08);pink=face*st((f[...,0]/np.maximum(f[...,1],.02)-1.12)/.12)*st((l-.13)/.08);dark=st((.42-l)/.14);pu=pur(f)
b=fur*dark*(1-eye)*(1-pink)*(1-np.where(hair>.5,pu,0));l2=.105+.62*l
f=f*(1-b[...,None])+(l2[...,None]*np.array([.955,.965,1.10],'f4'))*b[...,None]
# white fur stays white, not blue or grey
wf=np.clip(fur+hand,0,1)*st((l-.42)/.14)*(1-eye)*(1-pink)*(1-pu);l3=np.minimum(.30+.60*l,.86);f=f*(1-wf[...,None])+(l3[...,None]*np.array([1.012,1.,.975],'f4'))*wf[...,None]
# the throat below the choker: a white bib with soft edges in black fur (the generator had drawn a pleated collar there)
bib=st(((.040+(h-1.372)*.24)-np.abs(x+.002)+noise(150)*.0035)/.010);nk=st((neck-.35)/.4);sh=(.93+.05*noise(300,1))
f=f*(1-nk[...,None])+((np.array([.83,.82,.80],'f4')*bib[...,None]+np.array([.150,.152,.172],'f4')*(1-bib[...,None]))*sh[...,None])*nk[...,None]
# the white brows are grown hair by hair in the game (GROOMS brow): the blurred painted ones go
m=face*st((h-1.588)/.004)*st((1.622-h)/.004)*(y<-.05)*(np.abs(x)<.085)*(hair<.5)*(1-pink)*st((lum(f)-.16)/.06)*(np.hypot((x+.0395)/.024,(h-1.577)/.012)>1)*(np.hypot((x-.0445)/.024,(h-1.5735)/.012)>1);f=to(f,np.asarray(m,'f4'),[.125,.124,.138])
# round the eyes: no iris colour on the fur, and a dark rim
for ex,ez,ew,eh,et in((-.0395,1.5775,.0180,.0080,-.29),(.0445,1.5740,.0180,.0080,.27)):
    m=ok&(y<-.06)&(np.abs(x-ex)<.035)&(np.abs(h-ez)<.026)&(hair<.5);q=np.nonzero(m);cs,sn=np.cos(et),np.sin(et);X_=x[q]-ex;Y_=h[q]-ez;r_=np.hypot((X_*cs+Y_*sn)/ew,(Y_*cs-X_*sn)/eh);c_=f[q];yl=st((np.minimum(c_[:,0],c_[:,1])/np.maximum(c_[:,2],.02)-1.15)/.2)*st((r_-1.0)/.08);li=st((r_-1.0)/.08)*st((1.42-r_)/.2)*.8;k_=np.maximum(yl,li)[:,None];f[q]=c_*(1-k_)+np.array([.115,.112,.125],'f4')*k_
# fingers: white all the way to the tip (the old claws were black smudges), the new claws black
l=lum(f);hm=st((hand-.4)/.3);sm_=hm*st((.60-l)/.12);wh=np.array([.80,.79,.765],'f4')*(.95+.05*noise(300,1))[...,None];f=f*(1-sm_[...,None])+wh*sm_[...,None]
cm=st((claw-.3)/.3);f=to(f,cm,[.115,.112,.12])
# ---- vest: matt white denim
vm=st((vest-.35)/.3);l=lum(f)
# at the vest's front edges the points are far apart: the paint itself says where the shirt ends (purple or black, and wider than a seam)
sz=ok&(y<0)&(np.abs(x)<.105)&(h>1.045)&(h<1.40);ts0=cKDTree(P0[(K==0)&(np.abs(P0[:,0])<.10)&(P0[:,1]<0)&(k['patch']==0)&(P0[:,2]>1.04)&(P0[:,2]<1.40)]);q=np.nonzero(sz&(vest>.02));nr=np.zeros(ok.shape,bool);nr[q]=ts0.query(X[q])[0]<.016;sm_=nr&((l<.34)|(pur(f)>.5));sm_=nd.binary_opening(sm_|(sz&(vest<=.02)),np.ones((5,5)))&nr;sm_=g_(sm_,.7);vm=vm*(1-sm_);cloth=np.maximum(cloth,sm_);print('shirt under the edge',(sm_>.5).sum())
stain=pu*vm;f=f*(1-stain[...,None])+(np.array([.72,.70,.66],'f4'))*stain[...,None]
l=lum(f);v_=np.array([1.0,.982,.945],'f4')*(.055+.80*l)[...,None];f=f*(1-.8*vm[...,None])+v_*.8*vm[...,None]
# broad black smudges out, seams (thin lines) and the paw on the back kept
l=lum(f);cl=nd.grey_closing(l,6);cl=g_(cl,1.5);paw=(y>0)&(np.abs(x)<.088)&(h>1.135)&(h<1.305);k_=vm*(~paw)*.93;l2=l+(np.maximum(cl,.76)-cl)*k_;f=f*(1-k_[...,None])+(f*(l2/np.maximum(l,.04))[...,None]*.35+l2[...,None]*np.array([1.012,1.0,.965],'f4')*.65)*k_[...,None]
# shreds of white vest painted on the shirt: the shirt's own stripes at that height
sv=np.nonzero((K==0)&(np.abs(P0[:,0])<.15)&(P0[:,2]<1.40)&(P0[:,2]>1.04)&(k['patch']==0))[0];cv=bd['C'][sv].astype('f4');cv=cv/255. if cv.max()>1.5 else cv;gd=lum(cv)<.36;ts=cKDTree(P0[sv][gd]*[1,1,5.])
q=np.nonzero(ok&(cloth>.5)&(np.abs(x)<.15)&(h<1.40)&(h>1.04)&(lum(f)>.33)&(chroma(f)<.45));j=ts.query(X[q]*[1,1,5.],4)[1];f[q]=cv[gd][j].mean(1);print('shirt cleaned',len(q[0]))
# the shirt's neck: one clean curve with a knitted band
zn=1.3745+4.6*x**2;nz_=ok&(y<0)&(np.abs(x)<.078)&(np.abs(h-zn)<.018)&(vm<.4);dn=(h-zn)+noise(260,1)*.0003;fu=st(dn/.0008+.5)*nz_;f=f*(1-fu[...,None])+(np.array([.83,.82,.80],'f4')*bib[...,None]+np.array([.150,.152,.172],'f4')*(1-bib[...,None]))*fu[...,None]
bd_=st(-dn/.0008+.5)*st((dn+.0068)/.0008)*nz_;rib=.80+.30*np.sin(np.arctan2(x,.09)*2*np.pi*.09/.0021);edge=1-.55*np.exp(-((dn+.0066)/.0007)**2);f=f*(1-bd_[...,None])+np.array([.31,.09,.40],'f4')*(rib*edge)[...,None]*bd_[...,None]
q=np.nonzero((nz_)&(dn<-.0066)&(lum(f)>.33)&(vm<.4));f[q]=cv[gd][ts.query(X[q]*[1,1,5.],4)[1]].mean(1)
f,pc=paint(f,X,ok,K,P0,vm)
# ---- leather: neutral black, not grey
lm=st((lea-.4)/.3)*(1-pu);l=lum(f);f=f*(1-lm[...,None])+((.085+.62*l)[...,None]*np.array([1.0,.985,.985],'f4'))*lm[...,None]
wl=st((wool-.4)/.3);f=f*(1-wl[...,None])+((.07+.6*lum(f))[...,None]*np.array([1.02,1.0,.98],'f4'))*wl[...,None]
# ---- metal, texel by texel
met=np.zeros(ok.shape,'f4');z=np.load('cloth.npz');bs=Base(z['P'].astype(float),z['c']);zq=(chainz>.05)&ok;q=X[zq].astype(float);ht=bs.h(q);m=np.zeros(ok.shape,'f4');m[zq]=st((ht-.0022)/.0012)*(~((q[:,1]<0)&(q[:,2]>.957)&(np.abs(q[:,0])<.099)));hk=(np.abs(x)>.075)&(np.abs(x)<.12)&(h>.93)&(h<1.0)&(y>0)&(chainz+lea>.3);l=lum(bc/255.);m=np.maximum(m,np.where(hk,st((l-.42)/.1),0));zc=np.interp(np.abs(x),[.095,.115,.15,.185,.205],[.965,.935,.877,.832,.80]);m*=((np.abs(h-zc)<.047)|hk)
met=np.maximum(met,m);met=np.maximum(met,st((spk-.3)/.3)*st((.62-l)/.1));met=np.maximum(met,st((np.maximum(buck,ring)-.25)/.3)*st((l-np.where(ring>.2,.40,.44))/.08))
belt=(h>.985)&(h<1.047)&(lea>.3);met=np.maximum(met,np.where(belt,st((l-.50)/.1)*st((.35-chroma(bc/255.))/.1),0));met=g_(met,.8)
steel=np.array([1.0,.985,.965],'f4')*(.40+.42*np.clip((l-.2)/.6,0,1)+.03*noise(420,1))[...,None];spc=np.where(spk>.3,.80,1.)[...,None];f=f*(1-met[...,None])+steel*spc*met[...,None]
# ---- creases between the toes of her paws (pressed in by cpaw.py): dark at the bottom
import json as _j
_t=open('/home/user/Strayborn/src/headfit.js').read();_H=_j.loads(_t[_t.index('{'):_t.rindex('}')+1])['cat_punk']['hd']
hq=np.nonzero(ok&(np.abs(x)>.24)&(h>.70)&(h<1.02)&(vm<.4)&(lea<.3)&(wool<.3));_G=np.stack([x[hq],h[hq],-y[hq]],1).astype(float)
for q_,hem_ in zip(_H,(.080,.086)):
    _X=((_G-np.array(q_['o']))*[q_['q'],1,1])@np.array(q_['R']);wq_=(np.abs(_X-[-.02,.11,0])<[.075,.05,.075]).all(1)*st((_X[:,1]-hem_)/.008)*st((_X[:,0]+.062)/.012);cq_=np.zeros(len(_X))
    for z0 in(-.016,.0055,.028):cq_=np.maximum(cq_,np.exp(-((_X[:,2]-z0)/.0024)**2))
    f[hq]*=(1-.80*cq_*wq_)[:,None]
# ---- armpit lining: black fur on the arm's side, vest in shade on the other
lv=bd['lin'];fv=np.zeros(len(P0),bool);fv[lv]=True;fc=fv[I_].any(1);im=Image.new('L',(4096,4096));from PIL import ImageDraw
dr=ImageDraw.Draw(im)
for q in u['uv'][fc]*[4096,-4096]+[0,4096]:dr.polygon([tuple(t) for t in q],fill=255,outline=255)
L_=np.asarray(im)/255.;L_=g_(L_,1.);sa=tex((bd['side']==1)|k['arm']);sa=st((sa-.3)/.4)
f=f*(1-L_[...,None])+(np.array([.165,.167,.19],'f4')*sa[...,None]+np.array([.60,.585,.55],'f4')*(1-sa[...,None]))*L_[...,None]
nm=(nm*(1-np.maximum(L_,np.maximum(cm,nk*.8))[...,None])+flat*np.maximum(L_,np.maximum(cm,nk*.8))[...,None]).astype('u1');nm=(nm*(1-.7*pc[...,None])+flat*.7*pc[...,None]).astype('u1')
bc=(f.clip(0,1)*255+.5).astype('u1')
rm=rm.astype('f4');R=np.clip(rm[...,1],110,215);R=R*(1-lm)+np.clip(R,125,185)*lm;R=R*(1-np.maximum(vm,cloth))+np.maximum(R,226)*np.maximum(vm,cloth);fr=np.clip(fur+hand,0,1);R=R*(1-fr)+np.maximum(R,190)*fr;R=R*(1-hair)+np.clip(R,150,190)*hair;R=R*(1-met)+112*met;R=R*(1-cm)+105*cm
rm[...,1]=R;rm[...,2]=met*235;rm=rm.clip(0,255).astype('u1')
ao=np.asarray(Image.open('b_ao.png').convert('L').resize((4096,4096),3)).astype('f4');ao=(ao*(1-L_)+190*L_).astype('u1')
Image.fromarray(bc).save('c_basecolor.png',compress_level=1);Image.fromarray(nm).save('c_normal.png',compress_level=1);r=rm.copy();r[...,0]=ao;Image.fromarray(r).save('c_rm.png',compress_level=1)
kd=K.copy();np.save('kindv.npy',kd.astype('u1'));print('kinds',np.bincount(kd.astype(int)),'metal',met.mean())
