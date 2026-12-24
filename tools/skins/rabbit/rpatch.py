"""rabbit: the two sewn patches on the chest came out of the generator as smudges. Paint clean ones over them: a skull each, on the patch's own plane."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as nd
def art(kind,S=1024):
    """a woven skull patch: field, stitched border, skull, wear"""
    field,edge,bone,ink=((26,23,23),(128,24,24),(205,194,166),(20,17,17)) if kind==0 else ((122,24,25),(24,21,21),(206,196,170),(20,17,17))
    im=Image.new('RGB',(S,S),edge);d=ImageDraw.Draw(im);b=S*.085;d.rectangle([b,b,S-b,S-b],fill=field);c=S/2
    E=lambda x,y,rx,ry,q:d.ellipse([c+(x-rx)*S,(y-ry)*S,c+(x+rx)*S,(y+ry)*S],fill=q)
    if kind==0: # crossed bones behind
        for s in(1,-1):
            d.line([c-s*.30*S,.80*S,c+s*.30*S,.52*S],fill=bone,width=int(.062*S))
            for t in(1,-1):
                for o in(.032,-.032):E(-s*t*.305+o*.7,(.80 if t>0 else .52)+s*0+o,.042,.042,bone)
    E(0,.40,.255,.235,bone);d.rounded_rectangle([c-.155*S,.52*S,c+.155*S,.755*S],int(.05*S),fill=bone)
    for s in(1,-1):
        E(s*.108,.435,.076,.073,ink);d.polygon([(c+s*.02*S,.40*S),(c+s*.19*S,.33*S),(c+s*.19*S,.375*S)],fill=bone)
    d.polygon([(c,.505*S),(c-.036*S,.575*S),(c+.036*S,.575*S)],fill=ink)
    for i in(-2,-1,0,1,2):d.line([c+i*.055*S,.635*S,c+i*.055*S,.75*S],fill=ink,width=int(.013*S))
    d.line([c-.13*S,.635*S,c+.13*S,.635*S],fill=ink,width=int(.013*S))
    d.line([(c+.05*S,.175*S),(c+.085*S,.24*S),(c+.06*S,.28*S),(c+.10*S,.335*S)],fill=ink,width=int(.010*S))
    a=np.asarray(im.filter(ImageFilter.GaussianBlur(S*.0025))).astype('f4')/255.;r=np.random.default_rng(5+kind)
    # border stitches run across the edge, the field is twill, and the whole thing has seen a few tours
    Y,X=np.mgrid[0:S,0:S]/S;e=np.minimum(np.minimum(X,1-X),np.minimum(Y,1-Y));along=np.where(np.minimum(X,1-X)<np.minimum(Y,1-Y),Y,X)
    tw=np.where(e<.085,.80+.30*(.5+.5*np.sin(along*2*np.pi*62)),.93+.10*np.sin((X+Y)*2*np.pi*70))
    n=lambda s:(lambda q:(q-q.mean())/q.std())(nd.gaussian_filter(r.random((S,S)),s))
    w=np.clip((n(5)+n(26)*.9-1.25)/.8,0,1);a=a*(tw*(1+.05*n(2)+.10*n(40)))[...,None];a=a*(1-.55*w[...,None])+np.array([.10,.085,.07])*.55*w[...,None]
    j=.012*n(14)+.004*n(3);al=np.clip((e-.012+j)/.008,0,1);return np.clip(a,0,1).astype('f4'),al.astype('f4')
def paint(f,X,ok,lea):
    """f: base colour (0..1), X: where every texel lies on the body. Returns the new colour and what the patches cover"""
    x,y,z=X[...,0],X[...,1],X[...,2];cov=np.zeros(ok.shape,'f4')
    for kind,sg in((0,-1),(1,1)):
        near=ok&(x*sg>.06)&(x*sg<.19)&(z>1.27)&(z<1.375)&(y<-.02);r,g,b=f[...,0],f[...,1],f[...,2]
        old=near&(((r-g>.07)&(r>.16))|(f.min(2)>.38));old=nd.binary_opening(old,iterations=2);p=X[old]
        c=np.median(p,0);k=np.linalg.norm(p-c,axis=1)<.05;p=p[k];c=(np.percentile(p,2,0)+np.percentile(p,98,0))/2
        w,v=np.linalg.eigh(np.cov((p-p.mean(0)).T));n=v[:,0];n=n if n[1]<0 else -n;up=np.array([0,0,1.])-n*n[2];up/=np.linalg.norm(up);rt=np.cross(up,n);rt=rt if rt[0]>0 else -rt
        # turned the way the old one was sewn on
        best=None
        for a in np.radians(np.arange(-24,25,2)):
            u=rt*np.cos(a)+up*np.sin(a);t=-rt*np.sin(a)+up*np.cos(a);U,V=(p-c)@u,(p-c)@t;lo=[np.percentile(q,1.5) for q in(U,V)];hi=[np.percentile(q,98.5) for q in(U,V)];A=(hi[0]-lo[0])*(hi[1]-lo[1])
            if best is None or A<best[0]:best=(A,u,t,lo,hi,a)
        A,u,t,lo,hi,a=best;print('patch',kind,'centre',c.round(3),'size',np.subtract(hi,lo).round(4),'turn',np.degrees(a).round(),'normal',n.round(2))
        G=.0025;q=X-c;U=((q@u)-lo[0]+G)/(hi[0]-lo[0]+2*G);V=1-((q@t)-lo[1]+G)/(hi[1]-lo[1]+2*G);D=np.abs(q@n);on=near&(U>-.02)&(U<1.02)&(V>-.02)&(V<1.02)&(D<.03)
        # what is left of the old patch around the new one becomes vest again
        dl=nd.binary_dilation(old,iterations=7)&near&~on;vest=np.median(f[near&~nd.binary_dilation(old,iterations=25)],0);sh=.8+.4*nd.gaussian_filter(np.random.default_rng(2).random(ok.shape).astype('f4'),1.5);f[dl]=(vest*sh[...,None])[dl]
        im,al=art(kind);S=len(al);co=np.array([np.clip(V[on],0,1)*(S-1),np.clip(U[on],0,1)*(S-1)]);im=nd.gaussian_filter(im,(1.6,1.6,0));col=np.stack([nd.map_coordinates(im[...,i],co,order=1) for i in range(3)],1);m=nd.map_coordinates(al,co,order=1)
        m=m*((U[on]>=0)&(U[on]<=1)&(V[on]>=0)&(V[on]<=1));base=f[on];ob=old[on]|nd.binary_dilation(old,iterations=7)[on];base[ob]=vest;f[on]=base*(1-m[:,None])+col*m[:,None];cov[on]=np.maximum(cov[on],m)
    return f,cov
if __name__=='__main__':
    for k in(0,1):Image.fromarray((art(k)[0]*255).astype('u1')).resize((512,512)).save(f'pt{k}.png')
