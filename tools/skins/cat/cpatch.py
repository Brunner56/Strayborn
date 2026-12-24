"""cat: the sewn patches on the vest came out of the generator as black smudges. Rub them out and sew clean ones on, each on its own plane."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
from scipy import ndimage as nd
from scipy.spatial import cKDTree
S=640;BONE=(214,205,182);INK=(22,20,23);PUR=(104,34,132);BLK=(27,25,29)
FONT=[q for q in('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Bold.ttf') if __import__('os').path.exists(q)]
#        centre x,z   width height turn  shape    art
LIST=[(.1245,1.349,.060,.048,-7,'rect','claw'),(.1210,1.150,.066,.034,5,'rect','fish'),(-.1330,1.353,.058,.027,6,'rect','nine'),(-.1360,1.229,.050,.058,-4,'shield','skull'),(-.1330,1.140,.040,.034,11,'rect','stripe')]
OLD=[(.086,.170,1.318,1.402),(.085,.182,1.112,1.186),(-.165,-.105,1.325,1.375),(-.168,-.098,1.185,1.258),(-.170,-.098,1.090,1.175)]
def art(kind,W,H):
    im=Image.new('RGB',(W,H),{'claw':PUR,'stripe':BLK}.get(kind,BLK));d=ImageDraw.Draw(im);cx,cy=W/2,H/2
    if kind=='claw':
        for i in(-1,0,1):
            x=cx+i*W*.17;t=[(x+.10*W,.13*H),(x+.055*W,.45*H),(x-.10*W,.88*H),(x-.015*W,.52*H)];d.polygon(t,fill=INK)
    if kind=='fish':
        d.line([(.27*W,cy),(.80*W,cy)],fill=BONE,width=int(.055*H))
        for i in range(5):
            x=(.36+.082*i)*W;l=(.27-.030*i)*H;d.line([(x+.035*W,cy-l),(x,cy),(x+.035*W,cy+l)],fill=BONE,width=int(.045*H))
        d.polygon([(.11*W,cy),(.20*W,cy-.24*H),(.295*W,cy-.20*H),(.295*W,cy+.20*H),(.20*W,cy+.24*H)],fill=BONE);d.ellipse([.185*W,cy-.12*H,.215*W+.02*H,cy+.02*H],fill=INK)
        d.polygon([(.785*W,cy),(.90*W,cy-.27*H),(.865*W,cy),(.90*W,cy+.27*H)],fill=BONE)
    if kind=='nine':
        f=ImageFont.truetype(FONT[0],int(H*.62)) if FONT else ImageFont.load_default();t='9 LIVES';b=d.textbbox((0,0),t,font=f);w=b[2]-b[0];q=Image.new('L',(w+8,b[3]-b[1]+8));ImageDraw.Draw(q).text((4-b[0],4-b[1]),t,font=f,fill=255);q=q.resize((int(W*.80),int(H*.52)));im.paste(BONE,(int(W*.10),int(H*.24)),q)
    if kind=='skull':
        E=lambda x,y,rx,ry,q:d.ellipse([(x-rx)*W,(y-ry)*H,(x+rx)*W,(y+ry)*H],fill=q)
        for s in(1,-1):d.polygon([(cx+s*.31*W,.12*H),(cx+s*.08*W,.23*H),(cx+s*.285*W,.34*H)],fill=BONE)
        E(.5,.40,.30,.205,BONE);d.rounded_rectangle([.36*W,.50*H,.64*W,.72*H],int(.05*W),fill=BONE)
        for s in(1,-1):d.polygon([(cx+s*.045*W,.44*H),(cx+s*.09*W,.36*H),(cx+s*.235*W,.33*H),(cx+s*.20*W,.45*H),(cx+s*.10*W,.475*H)],fill=INK)
        d.polygon([(cx,.565*H),(cx-.045*W,.515*H),(cx+.045*W,.515*H)],fill=INK)
        for i in(-2,-1,0,1,2):d.line([cx+i*.055*W,.615*H,cx+i*.055*W,.715*H],fill=INK,width=int(.014*W))
        for s in(1,-1):d.polygon([(cx+s*.105*W,.60*H),(cx+s*.065*W,.60*H),(cx+s*.082*W,.70*H)],fill=BONE)
    if kind=='stripe':
        for i in range(3):d.rectangle([0,(.12+.30*i)*H,W,(.27+.30*i)*H],fill=PUR)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(1.4))).astype('f4')/255.
def shape(sh,U,V,w,h):
    """distance inside the edge, in metres (U,V 0..1)"""
    e=np.minimum(np.minimum(U,1-U)*w,np.minimum(V,1-V)*h)
    if sh=='shield':  # round towards a point at the bottom
        half=.5*np.where(V<.45,1.,np.sqrt(np.clip(1-np.clip((V-.45)/.55,0,1)**2.2,0,1)));e=np.minimum(e,(half-np.abs(U-.5))*w*np.where(V<.45,1,.8))
    return e
def frames(P0,front):
    out=[];t=cKDTree(P0[front][:,[0,2]]);Q=P0[front]
    for cx,cz,w,h,a,sh,kind in LIST:
        j=t.query_ball_point([cx,cz],max(w,h)*.55);q=Q[j];c=q.mean(0);n=np.linalg.eigh(np.cov((q-c).T))[1][:,0];n=n if n[1]<0 else -n;i=np.argmin(np.hypot(q[:,0]-cx,q[:,2]-cz));c=q[i]
        up=np.array([0,0,1.])-n*n[2];up/=np.linalg.norm(up);rt=np.cross(up,n);rt=rt if rt[0]>0 else -rt;a=np.radians(a);out.append((c,rt*np.cos(a)+up*np.sin(a),-rt*np.sin(a)+up*np.cos(a),n,w,h,sh,kind))
    return out
def front_of(P0,K):   # the outer cloth of the vest's fronts
    ax=np.abs(P0[:,0]);m=(ax>.085)&(ax<.172)&(P0[:,2]>1.07)&(P0[:,2]<1.41)&(P0[:,1]<-.02);
    # outermost layer only: nothing further forward within a few mm
    i=np.nonzero(m)[0];t=cKDTree(P0[i][:,[0,2]]);o=np.zeros(len(P0),bool)
    for v,j in zip(i,t.query_ball_point(P0[i][:,[0,2]],.004)):o[v]=P0[v,1]<P0[i][j][:,1].min()+.006
    return o
def inside(P0,fr):
    o=np.zeros(len(P0),bool)
    for c,u,v,n,w,h,sh,kd in fr:
        q=P0-c;U=(q@u)/w+.5;V=.5-(q@v)/h;o|=(shape(sh,U,V,w,h)>.0005)&(np.abs(q@n)<.018)
    return o
def outer(P0,near,c,u,v,n,w,h):
    q=P0-c;a,b,e=q@u,q@v,q@n;m=near&(np.abs(a)<w*.75)&(np.abs(b)<h/2+.02)&(np.abs(e)<.022);i=np.nonzero(m)[0];t=cKDTree(np.c_[a,b][i]);o=[k for k,j in zip(i,t.query_ball_point(np.c_[a,b][i],.0035)) if e[k]>e[i][j].max()-.012];return cKDTree(P0[o])
def paint(f,X,ok,K,P0,vm):
    fr=frames(P0,front_of(P0,K));near=(np.isin(K,[0,12,13]))&(np.abs(P0[:,0])>.08)&(P0[:,1]<0);x,y,z=X[...,0],X[...,1],X[...,2];cov=np.zeros(ok.shape,'f4');rg=np.random.default_rng(4);cloth=np.array([.69,.675,.64],'f4')
    tn=cKDTree(P0[near])
    for a,b,lo,hi in OLD:
        m=ok&(x>a-.012)&(x<b+.012)&(z>lo-.012)&(z<hi+.012)&(y<-.02);q=np.nonzero(m);on=tn.query(X[q])[0]<.009;q=(q[0][on],q[1][on]);p=X[q];bx=np.minimum(np.minimum(p[:,0]-a,b-p[:,0]),np.minimum(p[:,2]-lo,hi-p[:,2]));k=np.clip(bx/.006+.8,0,1)
        c=f[q];l=c@np.array([.3,.59,.11],'f4');mx=c.max(1);sat=(mx-c.min(1))/np.maximum(mx,.03);bad=np.zeros(ok.shape,'f4');bad[q]=(((l<.36)|(sat>.30))*k);bad=nd.gaussian_filter(nd.maximum_filter(bad,9),1.6)[q][:,None]
        nz=nd.gaussian_filter(rg.random(ok.shape).astype('f4'),1.2)[q];f[q]=c*(1-bad)+cloth*(.88+.24*nz)[:,None]*bad;cov[q]=np.maximum(cov[q],bad[:,0])
    for c,u,v,n,w,h,sh,kd in fr:
        W=S;H=int(S*h/w);im=art(kd,W,H);r=np.random.default_rng(hash(kd)%99+3 if False else len(kd));nn=lambda s:(lambda q:(q-q.mean())/q.std())(nd.gaussian_filter(r.random((H,W)),s))
        Vg,Ug=np.mgrid[0:H,0:W];Ug=(Ug+.5)/W;Vg=(Vg+.5)/H;e=shape(sh,Ug,Vg,w,h);tw=1+.09*np.sin((Ug*w+Vg*h)*2*np.pi/.0011);wear=np.clip((nn(4)+nn(24)*.9-1.35)/.8,0,1);im=im*(tw*(1+.05*nn(2)+.09*nn(40)))[...,None];im=im*(1-.45*wear[...,None])+np.array([.30,.28,.26])*.45*wear[...,None]
        ang=np.arctan2((Vg-.5)*h,(Ug-.5)*w);arc=np.where(np.minimum(Ug,1-Ug)*w<np.minimum(Vg,1-Vg)*h,Vg*h,Ug*w);st=(np.abs(e-.0030)<.00055)&((arc%.0042)<.0027);im[st]=np.array([.80,.77,.70]) if kd!='claw' else np.array([.10,.09,.11])
        al=np.clip((e+.0004*nn(5))/.0005,0,1);sd=np.clip(1+e/.0022,0,1)
        m=ok&(np.abs(x-c[0])<w)&(np.abs(z-c[2])<h+.01)&(y<-.02);q=np.nonzero(m);p=X[q];on=outer(P0,near,c,u,v,n,w,h).query(p)[0]<.012;q=(q[0][on],q[1][on]);p=X[q]-c;U=(p@u)/w+.5;V=.5-(p@v)/h;ins=(np.abs(U-.5)*w<w/2+.014)&(np.abs(V-.5)*h<h/2+.014);q=(q[0][ins],q[1][ins]);U,V=U[ins],V[ins]
        # what is left of the old smudge around the patch
        lq=f[q]@np.array([.3,.59,.11],'f4');mq=f[q].max(1);sq=(mq-f[q].min(1))/np.maximum(mq,.03);rb=np.zeros(ok.shape,'f4');rb[q]=(lq<.42)|(sq>.3);rb=nd.gaussian_filter(nd.maximum_filter(rb,5),1.)[q]*np.clip((.014-np.maximum(np.abs(U-.5)*w-w/2,np.abs(V-.5)*h-h/2))/.003,0,1);f[q]=f[q]*(1-rb)[:,None]+cloth*.97*rb[:,None]
        # a soft shade round the edge, where the patch stands off the denim
        ed=shape(sh,U,V,w,h);f[q]*=(1-.35*np.clip(1+ed/.0028,0,1)*(ed<=0))[:,None]
        co=np.array([V*H-.5,U*W-.5]);col=np.stack([nd.map_coordinates(im[...,i],co,order=1,mode='nearest') for i in range(3)],1);a=nd.map_coordinates(al,co,order=1,mode='constant')[:,None];f[q]=f[q]*(1-a)+col*a;cov[q]=np.maximum(cov[q],a[:,0]);print('patch',kd,c.round(3),'n',n.round(2),'texels',len(U))
    return f,cov
if __name__=='__main__':
    o=Image.new('RGB',(1700,360),(170,165,155));x=10
    for c in LIST:W=320;H=int(W*c[3]/c[2]);o.paste(Image.fromarray((art(c[6],640,int(640*c[3]/c[2]))*255).astype('u1')).resize((W,H)),(x,10));x+=335
    o.save('/tmp/w/pt.png')
