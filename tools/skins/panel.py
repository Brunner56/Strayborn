# the seat and belt behind the tail: shape on a grid that follows the belt, and its surface painted at .25 mm
import numpy as np
from scipy import ndimage as nd
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
box=lambda x,a,b,e:S(a-e,a+e,x)*S(b+e,b-e,x)
UX=lambda x:np.where(x>.003,(x-.003)/1.20,(.003-x)/1.30)
ZC=lambda x:.916-.10*(x-.003)                           # centre line of the belt
HW=.0195;ST=[.003+.026*k for k in range(-3,4)]
def shape(x,z):
    u=UX(x);q=z-ZC(x);be=box(q,-HW,HW,.0016)*S(.108,.100,u);lp=box(u,.083,.101,.0016)*box(q,-.030,.036,.0016)
    y=-.047-100*u**4-.026*S(.90,.834,z)+.008*S(.06,.1,u)*(x>0)-.06*S(.1005,.109,u)-14*np.clip(x-.095,0,1)**2-14*np.clip(-x-.08,0,1)**2
    k=S(.952,.984,z);y=y*(1-k)+np.minimum(y,-.055-3.0*x*x-.06*S(.1005,.109,u))*k   # up to the waist it follows the body
    return y+be*(.0115-.0025*(q/HW)**2)+lp*np.where(be>.5,.0045,.015),be,lp
def mesh():
    gx=np.arange(-.139,.1361,.002);gq=np.r_[np.arange(.092,HW+.004,-.002),np.arange(HW+.003,HW-.0035,-.001),np.arange(HW-.004,-HW+.0035,-.0025),np.arange(-HW+.003,-HW-.0035,-.001),np.arange(-HW-.004,-.078,-.002)]
    X,q=np.meshgrid(gx,gq);Z=q+ZC(X);Y,_,_=shape(X,Z);h,w=X.shape;a=(np.arange(h-1)[:,None]*w+np.arange(w-1)).ravel()
    V=np.stack([X,Y,Z],-1).reshape(-1,3);f=np.concatenate([np.c_[a,a+1,a+w],np.c_[a+1,a+w+1,a+w]]);n=np.cross(V[f[0,1]]-V[f[0,0]],V[f[0,2]]-V[f[0,0]]);return V,f if n[1]>0 else f[:,::-1]
def studs():
    V=[];F=[];M=16;prof=[(1.12,-.35),(1.08,.12),(.98,.42),(.8,.68),(.52,.88),(.22,.98)]
    for x in ST:
        z=ZC(x);e=1e-3;y=shape(np.array(x),np.array(z))[0];n=np.array([-(shape(np.array(x+e),np.array(z))[0]-y)/e,1,0.]);n/=np.linalg.norm(n);t=np.cross(n,[0,0,1.]);b=np.cross(t,n);c=np.array([x,float(y),z]);o=len(V);r=.0056
        for R,H in prof:
            for k in range(M):a=k/M*2*np.pi;V.append(c+(t*np.cos(a)+b*np.sin(a))*r*R+n*r*.8*H)
        V.append(c+n*r*.8);L=len(prof)
        for i in range(L-1):
            for k in range(M):p=o+i*M+k;q=o+i*M+(k+1)%M;F+=[(p,q,p+M),(q,q+M,p+M)]
        for k in range(M):F.append((o+(L-1)*M+k,o+(L-1)*M+(k+1)%M,o+L*M))
    V=np.array(V);F=np.array(F);N=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);return V,F if N[-1,1]>0 else F[:,::-1]
# images over x -.12...14, z .80...1.02: linear colour, height (m), roughness
R0=.00025;X0,Z0=-.145,.80   # the seat turns away steeply past the loops: plain there, or the grain would smear
def paint():
    x=np.arange(X0,.165,R0);z=np.arange(Z0,1.02,R0);X,Z=np.meshgrid(x,z);u=UX(X);q=Z-ZC(X);rg=np.random.default_rng(5);N=lambda s:(lambda a:a/a.std())(nd.gaussian_filter(rg.normal(size=X.shape),s))
    be=box(q,-HW,HW,.0004)*(u<.106);lp=box(u,.083,.101,.0004)*box(q,-.030,.036,.0004);le=np.maximum(be*(lp<.5),lp)
    fine,mid,big=N(1.1),N(4),N(40);pore=np.clip(N((1.6,2.2))-.9,0,2)
    tw=np.sin((X*.8+Z)*2*np.pi/.0021)
    c=np.array([.024,.0168,.0148])*(1+.16*tw+.10*fine+.16*big)[...,None].clip(.4,2);h=.00006*tw+.00004*fine;r=200+8*fine
    dash=lambda t:S(-.1,.1,np.sin(t*2*np.pi/.0048)+.35)
    def line(d,t,m,w=.00045):
        nonlocal c,h
        k=np.exp(-(d/w)**2)*dash(t)*m;g=np.exp(-(d/.0011)**2)*m;c=c*(1-.45*g[...,None]);h=h-.00012*g+.0003*k;c=c*(1-k[...,None])+np.array([.085,.066,.05])*k[...,None]
    cl=(1-le)*(q<0);s=np.exp(-((X-.003)/.0008)**2)*cl;h=h-.0005*s;c=c*(1-.6*s[...,None]);line(X-.0072,Z,cl)
    L=np.array([.0135,.0112,.0106])*(1+.12*mid+.18*big)[...,None].clip(.4,2)*(1-.25*pore[...,None]);c=c*(1-le[...,None])+L*le[...,None];h=h*(1-le)+le*(.00006*fine+.00009*mid-.00012*pore);r=r*(1-le)+le*(122+9*mid+14*big+10*pore)
    b_=be*(lp<.5);line(q-(HW-.0042),X,b_);line(q+(HW-.0042),X,b_);line(u-.0862,Z,lp);line(u-.0978,Z,lp)
    # worn edges pale, and a soft shadow where one piece lies over another
    for m,a in((be>.5,1-(lp>.5)),(lp>.5,1)):
        di=nd.distance_transform_edt(m)*R0;do=nd.distance_transform_edt(~m)*R0;w=np.where(m,np.exp(-((di-.0006)/.0007)**2),0)*np.clip(.6+.35*mid,0,1.3)*a;c=c+np.array([.05,.04,.034])*w[...,None];r=r-22*w;c=c*np.where(m,1,1-.6*np.exp(-do/.0022)*(a if np.ndim(a) else 1))[...,None]
    for k in ST:c=c*(1-.6*np.exp(-(np.maximum(0,np.hypot(X-k,Z-ZC(k))-.0060)/.0012)))[...,None]
    k=S(.0995,.1012,u)*(1-lp);c=c*(1-k[...,None])+np.array([.012,.0095,.0088])*k[...,None];h=h*(1-k)
    return c.clip(0,1),h,r.clip(60,255)
def at(im,x,z):
    p=[(z-Z0)/R0,(x-X0)/R0];f=lambda a:nd.map_coordinates(a,p,order=1,mode='nearest');return np.stack([f(im[...,k]) for k in range(im.shape[-1])],-1) if im.ndim==3 else f(im)
