import numpy as np
from PIL import Image,ImageFilter
i=Image.open('vv/back.jpg').convert('RGB');a=np.asarray(i).astype(float);x0,x1,y0,y1=425,585,200,420
b=a[y0:y1,x0:x1];base=np.median(b.reshape(-1,3),0);hsv=np.asarray(i.convert('HSV')).astype(float)[y0:y1,x0:x1]
# denim: sand hue, mid saturation
den=(np.abs(b[...,0]-b[...,1]-18)<16)&(np.abs(b[...,1]-b[...,2]-30)<18)&(b.sum(2)>420);print(base,den.mean())
m=Image.fromarray((~den*255).astype('u1')).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.MaxFilter(7));m=np.asarray(m)>0
yy,xx=np.mgrid[:m.shape[0],:m.shape[1]];m&=(xx>8)&(xx<150)&(yy>12)&(yy<214)&((yy>20)|(np.abs(xx-42)<11)|(np.abs(xx-109)<11))
Image.fromarray((m*255).astype('u1')).save('/tmp/m.png')
f=b.copy();f[m]=b[~m&den].mean(0)
for _ in range(2500):
  q=(np.roll(f,1,0)+np.roll(f,-1,0)+np.roll(f,1,1)+np.roll(f,-1,1))/4;f[m]=q[m]
n=np.random.default_rng(2).normal(0,1,m.shape);n=(n+np.roll(n,1,0)+np.roll(n,2,0))*1.6;f[m]+=n[m][:,None];a[y0:y1,x0:x1]=f
Image.fromarray(a.clip(0,255).astype('u1')).save('vv/back2.png')
