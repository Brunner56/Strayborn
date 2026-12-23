# colour work done while baking (exec'd by bake.py): cs colour 0-255, p place, n normal, os_ roughness, tn normal map, kw material shares
import numpy as np
from PIL import Image
def step(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def neutral(cs,k=.8,s0=.35,s1=.6):
  """take a colour cast off dark leather and cloth; lining, patches and brass are colourful enough to be left alone"""
  l=cs@np.array([.3,.59,.11]);mx=cs.max(1);sat=(mx-cs.min(1))/np.maximum(mx,6);w=(k*(1-step(s0,s1,sat))*(1-step(90,140,l)))[:,None];return cs*(1-w)+l[:,None]*np.array([1.015,.995,.99])*w
def backprint(cs,os_,tn,p,n,art,logo,x0,y0,y1,w,clean,wear=.35,dark=0,light=60):
  """print a drawing with the band's name over it on the outermost layer of the back. y0..y1 its height, w the name's width, clean (half width, from y, to y) what is wiped first"""
  hw,a_,b_=clean;m=(np.abs(p[:,0]-x0)<hw+.02)&(p[:,1]>a_-.02)&(p[:,1]<b_+.02)&(n[:,2]<-.15);i=np.nonzero(m)[0];q=p[i];gx=((q[:,0]+.4)/.006).astype(int);gy=(q[:,1]/.006).astype(int);k=gy*200+gx;mn=np.full(k.max()+1,9.);np.minimum.at(mn,k,q[:,2]);o=q[:,2]<mn[k]+.02;i=i[o];q=q[o]
  l=cs[i]@np.array([.3,.59,.11]);base=np.median(cs[i][(l>=dark)&(l<light)],0);e=step(hw,hw-.015,np.abs(q[:,0]-x0))*step(a_,a_+.015,q[:,1])*step(b_,b_-.015,q[:,1]);br=np.clip(l/np.median(l),.75,1.15) if dark else np.clip(l,0,34)/34*.5+.65;cs[i]=cs[i]*(1-e)[:,None]+base*br[:,None]*e[:,None];f=(e*.75)[:,None];tn[i]=tn[i]*(1-f)+np.array([0,0,1.])*f;tn[i]/=np.linalg.norm(tn[i],axis=1,keepdims=True);os_[i,1]=os_[i,1]*(1-e)+150*e
  def put(im,cx,top,wd):
    A=np.asarray(im).astype('f8');H,W=A.shape[:2];h=wd*H/W;u=(-(q[:,0]-cx)/wd+.5)*W-.5;v=(top-q[:,1])/h*H-.5;g=(u>0)&(u<W-1)&(v>0)&(v<H-1);j=i[g];u,v=u[g],v[g];U,V=u.astype(int),v.astype(int);fu,fv=(u-U)[:,None],(v-V)[:,None];s=A[V,U]*(1-fu)*(1-fv)+A[V,U+1]*fu*(1-fv)+A[V+1,U]*(1-fu)*fv+A[V+1,U+1]*fu*fv;z=p[j]*900;nz_=np.sin(z[:,0]*.31+np.sin(z[:,1]*.23)*2)*np.sin(z[:,1]*.27+np.sin(z[:,0]*.19)*2);cr=1-wear*step(.55,.95,nz_);al=(s[:,3]/255*cr*.96)[:,None];cs[j]=cs[j]*(1-al)+s[:,:3]*.80*al;return h
  hl=put(logo,x0,y1,w);put(art,x0,y1-hl*.98,(y1-y0-hl)*art.width/art.height)
def logo_():
  a=np.asarray(Image.open('/tmp/ai/logo.png').convert('RGB')).astype(int);al=np.clip(a.max(2)*1.3,0,255);ys,xs=np.nonzero(al>40);o=np.dstack([a,al])[ys.min():ys.max()+1,xs.min():xs.max()+1];return Image.fromarray(o.astype('u1'))
def iron(tn,p,k):
  """cloth ironed flat under the arms keeps no crumples in its surface either. k: how much of it each point takes"""
  e=np.clip((np.abs(p[:,0])-.125)/.025,0,1)*np.clip((p[:,1]-1.0)/.05,0,1)*np.clip((1.27-p[:,1])/.05,0,1)*np.clip((.205-np.abs(p[:,0]))/.02,0,1)*k;e=(e*.9)[:,None];tn=tn*(1-e)+np.array([0,0,1.])*e;return tn/np.linalg.norm(tn,axis=1,keepdims=True)
