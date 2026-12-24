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
    n=len(vc);k=np.clip((e-14)/12,0,1);vk=np.zeros(n);
    for i in range(3):np.maximum.at(vk,T[:,i],k)
    kq=np.load('kind.npz');no_=kq['jack']|kq['front']|(kq['K']==0)|kq['tail'];vk[no_]=0;ve=vk.copy();ve[:n0]*=1-t['mark'];vk[:n0]=np.maximum(vk[:n0],t['mark'])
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
u=dict(np.load('uvc.npz'));bd=np.load('body.npz');P0=np.load('heat2b.npz')['P'];X=np.load('pos.npy').astype('f4');ok=X[...,2]>0;yx=np.nonzero(ok);p=X[yx]
k=dict(np.load('kind.npz'))
# which side of the cut the new lining belongs to: ask its neighbours
sd_=bd['side'].astype(float);fr_=np.zeros(len(P0),bool);fr_[bd['lin']]=True;sd_[fr_]=0;e_=np.vstack([u['I'][:,[0,1]],u['I'][:,[1,2]],u['I'][:,[2,0]]]);e_=np.vstack([e_,e_[:,::-1]])
for _ in range(300):s_=np.bincount(e_[:,0],sd_[e_[:,1]],len(P0))/np.maximum(np.bincount(e_[:,0],np.abs(sd_[e_[:,1]])>1e-9,len(P0)),1);sd_[fr_]=s_[fr_]
k['armr']=k['armr']&~fr_|fr_&(sd_>0)
K=k['K'];K[(K==4)&k['armr'].astype(bool)&(np.abs(P0[:,0])>.25)&(P0[:,2]>.88)&(P0[:,2]<1.07)]=3;K[(K==3)&k['armr'].astype(bool)&k['jack'].astype(bool)&(P0[:,2]>1.12)&(np.abs(P0[:,0])>.262)]=14;n=len(P0);d,kn=cKDTree(P0).query(p,4,workers=-1);w=1/(d+4e-4)**2;w/=w.sum(1,keepdims=True)
def tex(v):
    o=np.zeros(ok.shape,'f4');o[yx]=(v.astype('f4')[kn]*w).sum(1);return o
sg=lambda v,a=.35,b=.3:st((v-a)/b);L3=lambda v:v[...,None];lum=lambda f:f@np.array([.3,.59,.11],'f4');A3=lambda *v:np.array(v,'f4')
G2=np.load('gear.npz');jack,front,chain,bk,claw,pock,head,tail,farm=[sg(tex(k[q])) for q in('jack','front','chain','bk','claw','pock','head','tail','farm')];front=front*(1-sg(tex(k['belt'])));lea=sg(tex(K==3));tip=sg(tex(K==6));old=sg(tex(G2['old']==1),.3,.25);trou=sg(tex(K==0))*(1-front)
f=(bc/255.).astype('f4');x,y,h=X[...,0],X[...,1],X[...,2]
rg_=np.random.default_rng(3);g3=[nd.gaussian_filter(rg_.random((64,64,64)),s,mode='wrap') for s in(1.,.6)];g3=[((g-g.mean())/g.std()).astype('f4') for g in g3]
def ns(fr,g=0):
    o=np.zeros(ok.shape,'f4');o[yx]=nd.map_coordinates(g3[g],((p*fr)%64).T,order=1,mode='grid-wrap');return o
no=ns(110)*.05+ns(420,1)*.035;n1=ns(14);n2=ns(45);n3=ns(160)
# the chest pockets' outline, to the point
from matplotlib.path import Path
pock[:]=0;q=np.nonzero(ok&(y<-.058)&(h>1.22)&(h<1.41)&(np.abs(x)<.262)&(jack>.3))
for pg in([(-.126,1.397),(-.262,1.394),(-.262,1.340),(-.224,1.335),(-.222,1.258),(-.187,1.232),(-.138,1.275),(-.136,1.350)],[(.112,1.395),(.262,1.394),(.262,1.338),(.224,1.335),(.224,1.255),(.181,1.230),(.134,1.258),(.127,1.345)]):pock[q]=np.maximum(pock[q],Path(pg).contains_points(np.c_[x[q],h[q]]))
# plain black cloth for a finger's width round each pocket: a light stripe that runs into its lifted, uneven edge comes out torn
pg_=np.zeros((400,700),bool);GH,GX=np.mgrid[0:400,0:700];GG=np.c_[(GX.ravel()-350)*.001,1.1+GH.ravel()*.001]
for pg in([(-.124,1.397),(-.262,1.397),(-.262,1.232),(-.130,1.232)],[(.112,1.397),(.262,1.397),(.262,1.232),(.126,1.232)]):pg_|=Path(pg).contains_points(GG).reshape(400,700)
dp_=nd.distance_transform_edt(~pg_);q=np.nonzero(ok&(y<-.02)&(h>1.15)&(h<1.45)&(np.abs(x)<.3));pmar=np.zeros(ok.shape,'f4');pmar[q]=nd.map_coordinates(dp_,[(h[q]-1.1)*1000,x[q]*1000+350],order=1,mode='nearest');pmar[q]=np.clip((11.5-pmar[q])/3+.5,0,1)
pock=nd.gaussian_filter(pock,.7);lea=np.maximum(lea*(1-jack*(h>1.2)),pock)
# ---- jacket: black and cream cotton
CR,BK=A3(.80,.768,.69),A3(.105,.10,.108)
def cotton(c):   # c: 0 black, 1 cream; washed and worn on tour, not new
    st_=np.clip((n1*.5+n2*.5-.75)/1.3,0,1);cr=CR*(1+L3(no*.55))*(1-L3(st_)*A3(.16,.24,.36));b=BK*(1+L3(no*1.3+n2*.05));return b*(1-L3(c))+cr*L3(c)
l=lum(f);J=np.load('armt.npy')
# where the jacket's cloth really lies once pexport.py has pressed it, eased a little more: stripes drawn by the raw bake come out ragged on the shoulders
from scipy.sparse import coo_matrix,diags
def rast(Q,ff,o):
    for z_ in ff:
        t_=u['uv'][z_]*[4096,-4096]+[0,4096];lo=np.floor(t_.min(0)-2).astype(int).clip(0);hi=np.ceil(t_.max(0)+2).astype(int).clip(0,4095);d_=(t_[1,0]-t_[0,0])*(t_[2,1]-t_[0,1])-(t_[2,0]-t_[0,0])*(t_[1,1]-t_[0,1])
        if abs(d_)<1e-6:continue
        gx=np.arange(lo[0],hi[0]+1)+.5-t_[0,0];gy=(np.arange(lo[1],hi[1]+1)+.5-t_[0,1])[:,None];B_=(gx*(t_[2,1]-t_[0,1])-(t_[2,0]-t_[0,0])*gy)/d_;C_=((t_[1,0]-t_[0,0])*gy-gx*(t_[1,1]-t_[0,1]))/d_;m_=(B_>-.03)&(C_>-.03)&(B_+C_<1.03)
        A=Q[u['I'][z_]];o[lo[1]:hi[1]+1,lo[0]:hi[0]+1][m_]=A[0]+B_[m_][:,None]*(A[1]-A[0])+C_[m_][:,None]*(A[2]-A[0])
    return o
T_=u['I'];E_=np.vstack([T_[:,[0,1]],T_[:,[1,2]],T_[:,[2,0]]]);E_=np.vstack([E_,E_[:,::-1]]);jv=k['jack'].astype(float);SA=coo_matrix((jv[E_[:,1]]+1e-3,(E_[:,0],E_[:,1])),shape=(n,n)).tocsr();SA=diags(1/np.asarray(SA.sum(1)).ravel())@SA
Pj=np.load('fin.npy').astype(float)

XJ=rast(Pj,np.nonzero(k['jack'][T_].any(1))[0],X.copy());xj,yj,hj=XJ[...,0],XJ[...,1],XJ[...,2]
# sleeves: the front and side pictures disagreed there and left smears, so the stripes are drawn afresh, ring by ring round the arm
Jt=eval(open('joints.txt').read());AR=rast(np.repeat(k['armr'].astype(float)[:,None],3,1),np.nonzero(k['jack'][T_].any(1))[0],np.repeat(tex(k['armr'])[...,None],3,2))[...,0].astype('f4');aw_=AR;armw={'L':aw_,'R':aw_}
lin=np.zeros(n,bool);lin[bd['lin']]=True;fc=lin[u['I']].any(1);im=Image.new('L',(4096,4096));dr=ImageDraw.Draw(im)
for q in u['uv'][fc]*[4096,-4096]+[0,4096]:dr.polygon([tuple(v) for v in q],fill=255,outline=255)
lt=nd.gaussian_filter(np.asarray(im)/255.,1.0).astype('f4');
cu=np.load('cuff.npz');slv=np.zeros(ok.shape,'f4');cr_=np.zeros(ok.shape,'f4')
for sd in'LR':
    s_=1 if sd=='L' else -1;q=np.nonzero(ok&((x*s_>.20)|((x*s_>.15)&(armw[sd]>.5)&(h<1.33)))&(h>1.02)&(h<1.52)&((jack>.02)|(lt>.02)));pp=XJ[q].astype(float);a_,e_,w_=[np.array(Jt[m+'.'+sd]) for m in('upper_arm','forearm','hand')]
    L1=np.linalg.norm(e_-a_);u1=(e_-a_)/L1;L2=np.linalg.norm(w_-e_);u2=(w_-e_)/L2;s1=(pp-a_)@u1;s2=(pp-e_)@u2;t=st((s2+s1-L1)/.10+.5);S=s1*(1-t)+(L1+s2)*t;r=pp-(a_*(1-t)[:,None]+e_*t[:,None]);r=r-(r*(u1*(1-t)[:,None]+u2*t[:,None])).sum(1)[:,None]*(u1*(1-t)[:,None]+u2*t[:,None]);an=np.arctan2(r[:,1],r[:,0]*s_)
    Xa=np.cross(u2,[0,1.,0]);Xa/=np.linalg.norm(Xa);Ya=np.cross(u2,Xa);T=s2/L2;lip=np.interp(np.arctan2((pp-e_)@Ya,(pp-e_)@Xa),cu['B'],np.clip(nd.median_filter(cu[sd],13,mode='wrap'),.36,.485))
    S2=S-.009*np.cos(an)+(n2[q]*.0009+n3[q]*.0004);e=.0030;band=lambda a,b:st((S2-a)/e+.5)*st((b-S2)/e+.5)
    c=band(-.2,.013)+band(.052,.086)+band(.120,.155)+band(.189,.224)+band(.258,.288)
    # the turned-up cuff shows the cream inside row, then a black edge
    ct=st((T-.075+.0*an)/.012+.5);cc=st(((lip-.175)-T+n2[q]*.003)/.006+.5);c=c*(1-ct)+cc*ct
    seam=np.interp(pp[:,2],[1.15,1.30,1.40,1.49,1.52],[.2145 if s_>0 else .208,.2145 if s_>0 else .209,.243,.262,.270]);k_=st((pp[:,0]*s_-seam-.002)/.004);aw=st((armw[sd][q]-.5)/.12+.5);ar_=aw*(1-st((pp[:,2]-1.30)/.02));tz=st((pp[:,2]-1.30)/.02);k_=k_*tz+aw*(1-tz);k_=k_*(1-st((-pp[:,1]-.056)/.008)*(pp[:,0]*s_<.252)*(pp[:,2]>1.2)*(1-ar_));pmar[q]*=(1-ar_)*(1-st((pp[:,0]*s_-.248)/.006));k_=np.maximum(k_,ar_);slv[q]=k_;cr_[q]=c.clip(0,1)
nr=np.nonzero(ok&(np.abs(x)>.13)&(np.abs(x)<.27)&(h>1.12)&(h<1.40));pf=X[nr];wf=np.maximum(st(1.35-cKDTree(P0[bd['lin']]).query(pf,workers=-1)[0]/.010),st(1.4-cKDTree(bd['pit']).query(pf,workers=-1)[0]/.018));e_=np.zeros(ok.shape,'f4');e_[nr]=wf;lt=np.maximum(lt,e_)
# body of the jacket: the picture's own stripes, made even: cream or black, with the painted light and shade taken out
# (seven light stripes, their heights measured from the sculpt all round the body and evened out)
SA_=[0,25,45,65,90,110,130,150,180];SB=np.array([[.942,.942,.948,.955,.960,.963,.965,.966,.968],[.957,.957,.965,.972,.977,.978,.979,.980,.980],[1.018,1.018,1.024,1.036,1.040,1.038,1.038,1.040,1.040],[1.046,1.046,1.052,1.062,1.067,1.067,1.068,1.069,1.071],
 [1.082,1.082,1.086,1.096,1.102,1.102,1.104,1.106,1.108],[1.112,1.112,1.115,1.124,1.130,1.130,1.133,1.136,1.136],[1.144,1.144,1.146,1.152,1.163,1.164,1.168,1.172,1.172],[1.174,1.174,1.176,1.180,1.193,1.194,1.200,1.204,1.204],[1.240,1.240,1.236,1.234,1.233,1.233,1.242,1.248,1.248],[1.281,1.281,1.278,1.270,1.266,1.265,1.276,1.284,1.284],
 [1.346,1.346,1.338,1.322,1.310,1.309,1.324,1.332,1.332],[1.374,1.374,1.368,1.352,1.340,1.339,1.357,1.364,1.364],[1.402,1.402,1.412,1.409,1.401,1.400,1.410,1.416,1.416],[1.432,1.432,1.441,1.443,1.435,1.436,1.450,1.452,1.452]])
from scipy.interpolate import PchipInterpolator
q=np.nonzero(((jack>.02)|(lt>.02)|(old>.02)|((front>.01)&(h<1.47)))&(slv<.99)&ok);an=np.degrees(np.abs(np.arctan2(xj[q],-(yj[q]-.02))));zz=hj[q]+n2[q]*.0008+n3[q]*.0004;c_=np.zeros(len(zz));gr=np.linspace(0,180,361)
for i in range(7):
    lo_,hi_=[np.interp(an,gr,nd.gaussian_filter1d(PchipInterpolator(SA_,SB[2*i+j])(gr),8,mode='nearest')) for j in(0,1)];c_=np.maximum(c_,st((zz-lo_)/.0030+.5)*st((hi_-zz)/.0030+.5))
cj=np.zeros(ok.shape,'f4');cj[q]=c_;grime=st((nd.gaussian_filter(l,3)-.12)/.12);c=(cj*(1-slv)+cr_*slv)*(1-pmar);jc=cotton(c);
# the shirt beside and behind the open front: whatever lies more than 9 mm behind the outermost cloth there is lining or shirt, plain black
q=np.nonzero(ok&(y<.0)&(h>.93)&(h<1.47)&(np.abs(x)<.2)&(jack>.02));gx=((x[q]+.2)/.002).astype(int);gz=((h[q]-.93)/.002).astype(int);a_=np.nonzero(ok&(y<.0)&(h>.93)&(h<1.47)&(np.abs(x)<.2));Dm=np.full((272,202),.1,'f4');np.minimum.at(Dm,(((h[a_]-.93)/.002).astype(int),((x[a_]+.2)/.002).astype(int)),y[a_]);Dm=nd.median_filter(Dm,11);bh=np.zeros(ok.shape,'f4');eg_=np.load('edg.npz')
opn=(x[q]<np.interp(h[q],eg_['zs'],eg_['L'])-.001)&(x[q]>-np.interp(h[q],eg_['zs'],eg_['R'])+.001);bh[q]=np.maximum(st((y[q]-Dm[gz,gx]-np.where((x[q]<np.interp(h[q],eg_['zs'],eg_['L'])+.010)&(x[q]>-np.interp(h[q],eg_['zs'],eg_['R'])-.010),.003,.010))/.003)*(np.where(x[q]>0,x[q]-np.interp(h[q],eg_['zs'],eg_['L']),-x[q]-np.interp(h[q],eg_['zs'],eg_['R']))<.045),opn);jc=jc*(1-L3(bh))+BK*(1+L3(no))*L3(bh)
# crumbs of shirt on the jacket's own edge
a_=np.nonzero((front>.01)&ok&(h>.93)&(h<1.47)&(np.abs(x)<.2)&(y<0));o_=np.where(x[a_]>0,x[a_]-np.interp(h[a_],eg_['zs'],eg_['L']),-x[a_]-np.interp(h[a_],eg_['zs'],eg_['R']))>.003
gx=((x[a_]+.2)/.002).astype(int);gz=((h[a_]-.93)/.002).astype(int);o_&=y[a_]<Dm[gz,gx]+.003;a_=tuple(v[o_] for v in a_);front[a_]=0;jack[a_]=1
JM=np.maximum(np.maximum(jack,old)*(1-pock),lt)*(1-chain);f=f*(1-L3(JM))+jc*L3(JM)
# ---- shirt: faded black cotton with the print drawn crisp and flat
pr=np.asarray(Image.open('print.png')).astype('f4')/255;q=np.nonzero(front>.02);pq=X[q];
# where the ironed shirt really lies, triangle by triangle (the baked positions still have the rope in them)
P2=G2['P'];Tf=u['I'];ff=np.nonzero(k['front'][Tf].any(1))[0];XF=X.copy()
for z_ in ff:
    t_=u['uv'][z_]*[4096,-4096]+[0,4096];lo=np.floor(t_.min(0)-2).astype(int).clip(0);hi=np.ceil(t_.max(0)+2).astype(int).clip(0,4095);GX,GY=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5);d_=(t_[1,0]-t_[0,0])*(t_[2,1]-t_[0,1])-(t_[2,0]-t_[0,0])*(t_[1,1]-t_[0,1])
    if abs(d_)<1e-6:continue
    B_=((GX-t_[0,0])*(t_[2,1]-t_[0,1])-(t_[2,0]-t_[0,0])*(GY-t_[0,1]))/d_;C_=((t_[1,0]-t_[0,0])*(GY-t_[0,1])-(GX-t_[0,0])*(t_[1,1]-t_[0,1]))/d_;m_=(B_>-.03)&(C_>-.03)&(B_+C_<1.03);XF[lo[1]:hi[1]+1,lo[0]:hi[0]+1][m_]=(np.stack([1-B_-C_,B_,C_],-1)@P2[Tf[z_]])[m_]
pq=XF[q];u_=pq[:,0]*1460+262;v_=(1.297-pq[:,2])*1423+182;al=nd.map_coordinates(pr,[v_,u_],order=1,mode='constant');al*=np.clip(1.05-.55*np.clip(n3[q]*.55+n2[q]*.5-.35,0,1),0,1)*(pq[:,1]<0)
sh=A3(.112,.106,.112)*(1+L3(no[q]*1.1+n1[q]*.035));sh=sh*(1-L3(al)*.92)+A3(.74,.72,.67)*(1+L3(no[q]*.5))*L3(al)*.92;f[q]=f[q]*(1-L3(front[q]))+sh*L3(front[q])
# ---- coat: grey, white and black kept; a touch cooler, blacks not dead
F_=np.maximum.reduce([head,tail,farm,tip]);l=lum(f);cf=f*(1+L3(st((.16-l)/.12)*.0));cf=np.maximum(cf,.036);cf=cf*(1-L3(farm)*.0)
f=f*(1-L3(F_))+cf*L3(F_)
# bare black fingertips, dark horn claws
f=f*(1-L3(tip))+np.clip(L3(lum(f))*.75,.045,.13)*A3(.98,.97,1.05)*L3(tip);f=f*(1-L3(claw))+L3(np.clip(.08+l*.5,.06,.3))*A3(1.06,1.,.93)*L3(claw)
# ---- leather: warm black; the hip pouch stays brown
# the chest pockets are black leather all over: pale smears the side pictures left on them go
q=np.nonzero(ok&(h>1.2)&(h<1.43)&(np.abs(x)>.10)&(np.abs(x)<.275)&(y<.01)&(JM<.98)&(front<.1)&(tex(k['armr'])<.5));l_=lum(f[q]);n_=np.where(l_>.13,.13+(l_-.13)*.12,l_);g_=np.maximum(1-JM[q],0)[:,None];f[q]=f[q]*(1-g_)+(n_[:,None]*A3(1.03,1.,.97))*g_
l=lum(f);po=sg(tex(k['pouch']));le=(L3(l)*.80+(f-L3(l))*(.15+.75*L3(po)))*A3(1.04,1.,.965);f=f*(1-L3(lea))+le*L3(lea)
# trousers: ticking stripes as painted, slightly warmer dirt
f=f*(1-L3(trou*.35))+(f*(1+L3(no*.8))*(1-L3(np.clip(n1*.4+n2*.4-.4,0,1))*A3(.05,.09,.15)))*L3(trou*.35)
# ---- metal
l0=lum((bc/255.).astype('f4'));mx=(bc/255.).max(2);s0=(mx-(bc/255.).min(2))/np.maximum(mx,.02)
metal=np.maximum.reduce([chain*st((l0-.10)/.08),bk*st((l0-.24)/.10),lea*st((l0-.42)/.09)*st((.14-s0)/.05)*(h>.1)*(1-pock)*(h<1.06)]).astype('f4');
# ragged upper lip of the glove strap: grey fur was painted on it, which the game takes for bare metal

q=np.nonzero((h>.93)&(h<1.07)&(np.abs(x)>.25)&(tex(k['T'])>.5));tq=tex(k['T'])[q];w_=st((.925-tq)/.012)*lea[q];metal[q]*=1-st((.925-tq)/.012);l_=lum(f[q]);cp=np.minimum(1.,.10/np.maximum(l_,1e-3));f[q]*=(1-w_*(1-cp))[:,None]
# the strap's buckle: one whole frame, drawn along the ridge the sculpt has for it (points: y, height), and no other metal on the strap
bfr=np.zeros(ok.shape,'f4')
for s,pg in((1,[(272,262),(402,278),(402,396),(248,360)]),(-1,[(229,234),(361,264),(350,378),(204,332)])):
    q=np.nonzero((h>.88)&(h<1.02)&(x*s>.345)&ok);p_=np.c_[y[q],h[q]];pg=np.array([(a/2400-.16,1.06-b/2600) for a,b in pg]);D=np.full(len(p_),9.)
    for i in range(4):
        a_,b_=pg[i],pg[(i+1)%4];w_=((p_-a_)@(b_-a_)/((b_-a_)@(b_-a_))).clip(0,1);D=np.minimum(D,np.linalg.norm(p_-a_-w_[:,None]*(b_-a_),axis=1)/(.0045 if i==3 else .0030))
    bfr[q]=st((1.-D)/.18+.5)
q=np.nonzero((h>.88)&(h<1.07)&(np.abs(x)>.25)&(tex(k['T'])>.5)&(tex(k['armr'])>.02));metal[q]=bfr[q];l0[q]=np.where(bfr[q]>.02,.62+no[q]*1.5,l0[q])
q=np.nonzero((h>.88)&(h<1.02)&(np.abs(x)>.33)&ok);metal[q]=np.maximum(bfr[q],metal[q]*0);l_=lum(f[q]);f[q]*=np.minimum(1.,.12/np.maximum(l_,1e-3))[:,None]*L3(lea[q])+1-L3(lea[q]);l0[q]=np.where(bfr[q]>.02,.62+no[q]*1.5,l0[q])
metal=nd.gaussian_filter(metal*(1-F_),.9)
f=f*(1-L3(metal))+(L3(l0)*A3(1.02,1.0,.97)*(.34+.10*(bfr>.02)*(np.abs(x)>.25)*(tex(k['T'])>.8))[...,None]+.06)*L3(metal)
bc2=(f.clip(0,1)*255+.5).astype('u1')
rm=rm.astype('f4');R=np.clip(rm[...,1],138,205);soft=np.maximum.reduce([JM,front,trou*(1-chain)]);R=R*(1-soft)+224*soft;R=R*(1-F_)+np.maximum(R,186)*F_;R=R*(1-claw)+88*claw;R=R*(1-metal)+(166+44*(bfr>.02))*metal;R=np.where(metal<.5,np.maximum(R,224*np.maximum(pock,st((h-.945)/.012)*(np.abs(x)>.25)*(h<1.07)*lea*(tex(k['T'])>.5))),R)
rm[...,1]=R;rm[...,2]=metal*228;rm=rm.clip(0,255).astype('u1');ao=np.asarray(Image.open('b_ao.png').convert('L').resize((4096,4096),3));ao=(ao*(1-lt)+195*lt).astype('u1')
# the sculpt put a deep groove along the edge of every painted stripe: printed cotton has none, so the relief is pressed flat there
hp=np.load('hip.npz');HV=hp['V'].astype('f4');Hl=(hp['C']/255.)@np.array([.3,.59,.11]);s_=(HV[:,2]>.90)&(HV[:,2]<1.56);HV=HV[s_];Hl=Hl[s_];tA,tB=cKDTree(HV[Hl>.36]),cKDTree(HV[Hl<=.30]);A_=HV[Hl>.36];gv=A_[tB.query(A_,distance_upper_bound=.0045,workers=-1)[0]<.0045];print('groove points',len(gv))
q=np.nonzero(ok&(JM>.05));dg=cKDTree(gv).query(X[q],distance_upper_bound=.03,workers=-1)[0];gr_=np.zeros(ok.shape,'f4');gr_[q]=st((.0135-dg)/.005);gr_*=JM
# creases baked into the pockets' edges and the ragged lip of the strap catch the lamps as pale chips
lip_=st((h-.955)/.010)*(np.abs(x)>.25)*(h<1.05)*lea*(1-bfr)
fl_=np.maximum.reduce([front,old,lt*.9,gr_*.95,pmar*(1-pock)*.9,pock*.45*(np.abs(x)<.21)+pock*.85*(np.abs(x)>=.21),lip_*.9])
sm_=np.stack([nd.gaussian_filter(nm[...,i].astype('f4'),6.) for i in range(3)],-1);b_=L3(front*(1-old));nm=(nm*(1-L3(fl_))+(sm_*.6*b_+flat*(1-.6*b_))*L3(fl_)).astype('u1');del sm_
r=rm.copy();r[...,0]=ao
bd_=nd.binary_dilation(np.asarray(Image.open('b_basecolor.png').convert('RGB')).max(2)<4,iterations=1);bd_=(nd.binary_opening(bd_,iterations=1)&(lt<.3)&(JM<.3)&(front<.3))|~ok;ix=nd.distance_transform_edt(bd_,return_distances=False,return_indices=True);bc2=bc2[ix[0],ix[1]];r=r[ix[0],ix[1]];nm=nm[ix[0],ix[1]]
a_,b_,c_=G2['sq'];h_=c_-6;sl=np.s_[a_-h_:a_+h_,b_-h_:b_+h_];bc2[sl]=(72,69,66);r[sl]=(235,112,228);nm[sl]=(128,128,255)
for q,i,g in(('basecolor',bc2,90),('rm',r,82),('normal',nm,88)):Image.fromarray(i).save(f'x_{q}.jpg',quality=g-7,subsampling=0)
kd=K.copy();kd[kd==5]=0;kd[lin]=14;kd[(G2['old']==1)&(kd==4)]=14
np.save('kindv.npy',kd.astype('u1'));print('kinds',np.bincount(kd.astype(int)),'metal',(metal>.5).mean())
import os
if os.environ.get('DBG'):np.savez('dbg.npz',**{a:(np.clip(b,0,1)*255).astype('u1') for a,b in dict(JM=JM,slv=slv,pmar=pmar,c=c,lt=lt,pock=pock,jack=jack,old=old,front=front,chain=chain,armr=tex(k['armr']),awL=armw['L'],awR=armw['R'],bh=bh).items()})
