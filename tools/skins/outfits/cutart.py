# cutart.py in.png out.png : lift the drawing off its black card; thin cracks and the card's edge go
import sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
a=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float);l=a.max(2);H,W=l.shape;m=l>46;m[:14]=m[-14:]=0;m[:,:14]=m[:,-14:]=0
k=nd.binary_opening(m,np.ones((3,3)),iterations=2);k=nd.binary_dilation(k,iterations=6)&m;L,n=nd.label(nd.binary_dilation(k,iterations=4));s=nd.sum(k,L,range(1,n+1));ok=np.zeros(n+1,bool)
for i,o in enumerate(nd.find_objects(L)):
  cy,cx=(o[0].start+o[0].stop)/2,(o[1].start+o[1].stop)/2;big=s[i]>.02*H*W
  ok[i+1]=big
k&=ok[L];f=nd.binary_closing(k,iterations=5);f=nd.binary_fill_holes(f);f=nd.binary_dilation(f,iterations=2);al=np.clip(nd.gaussian_filter(f.astype(float),1.2)*1.6-.3,0,1);o=np.dstack([a,al*255]).astype('u1');ys,xs=np.nonzero(f);o=o[max(0,ys.min()-3):ys.max()+4,max(0,xs.min()-3):xs.max()+4];Image.fromarray(o).save(sys.argv[2]);print(o.shape)
