# fur between trouser leg and boot becomes a thick dark sock
import sys,numpy as np
from PIL import Image,ImageFilter
i=Image.open(sys.argv[1]).convert('RGB');a=np.asarray(i).astype(float);l=a@[.3,.59,.11];H=l.shape[0];y=np.arange(H)[:,None]
fur=(l>75)&(l<236)&(a[...,0]-a[...,2]>14)&(y>1064)&(y<1128);x=np.arange(l.shape[1])[None];fur&=((x>205)&(x<312))|((x>495)&(x<592))
m=Image.fromarray((fur*255).astype('u1')).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.2));m=np.asarray(m)[...,None]/255.
rows=(y>1062)&(y<1130);pg=((l>238)&(np.asarray(i.convert('HSV'))[...,1]<14))[...,None];m=m*rows[...,None]*np.where(pg,.0,1)
b=np.asarray(Image.fromarray(np.where(fur,l,150).astype('u1')).filter(ImageFilter.GaussianBlur(7))).astype(float);cx=np.where(x<400,250,548);sh=1-.55*np.clip(np.abs(x-cx)/46,0,1)**2.2;t=((b/150)**.6*sh*(1+.13*np.sin(x*2*np.pi/5.2)))[...,None]*np.array([46,46,38.]);o=a*(1-m)+t*m;Image.fromarray(o.clip(0,255).astype('u1')).save(sys.argv[2])
