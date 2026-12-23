# mkj.py outdir front left back right : four 2048 views at one height
import sys,numpy as np
from PIL import Image
D=sys.argv[1]+'/'
def bb(i):
  a=np.asarray(i.convert('L'))<215;r=np.flatnonzero(a.sum(1)>4);c=np.flatnonzero(a.sum(0)>4);return c[0],r[0],c[-1],r[-1]
f=Image.open(sys.argv[2]).convert('RGB');b0=bb(f);H=b0[3]-b0[1];S=[f];f.save(D+'j0.jpg',quality=97)
for k,n in enumerate(sys.argv[3:],1):
  i=Image.open(n).convert('RGB');b=bb(i);s=H/(b[3]-b[1]);i=i.resize((round(i.width*s),round(i.height*s)),3);b=bb(i);p=Image.new('RGB',(2048,2048),'white');p.paste(i,(1024-(b[0]+b[2])//2,b0[1]-b[1]));p.save(D+f'j{k}.jpg',quality=97);S.append(p)
o=Image.new('RGB',(2000,1000))
for i,p in enumerate(S):o.paste(p.resize((1000,1000),1).crop((250,0,750,1000)),(500*i,0))
o.save('/tmp/s.png')
