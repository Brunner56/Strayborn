import numpy as np,sys
from PIL import Image,ImageDraw
z=np.load('hip.npz');V=z['V'];C=z['C']
def view(h,d,hs,vs,ax,lo,hi,s,flip=1):
    m=(V[:,ax[0]]>lo[0])&(V[:,ax[0]]<hi[0])&(V[:,2]>lo[1])&(V[:,2]<hi[1]);v=V[m];c=C[m]
    W=int((hi[0]-lo[0])*s);H=int((hi[1]-lo[1])*s);im=np.full((H,W,3),255,'u1');x=((v[:,ax[0]]-lo[0])*s).astype(int);y=((hi[1]-v[:,2])*s).astype(int);o=np.argsort(v[:,ax[1]]*d)
    y=y.clip(0,H-1);x=x.clip(0,W-1);im[y[o],x[o]]=c[o];im=Image.fromarray(im).resize((W*2,H*2));D=ImageDraw.Draw(im)
    for g in np.arange(np.ceil(lo[0]*20)/20,hi[0],.05):D.line([((g-lo[0])*s*2,0),((g-lo[0])*s*2,H*2)],fill=(255,0,0) if abs(g)<1e-6 else (120,160,255));D.text(((g-lo[0])*s*2+2,2),f'{g:.2f}',fill=(200,0,0))
    for g in np.arange(np.ceil(lo[1]*20)/20,hi[1],.05):D.line([(0,(hi[1]-g)*s*2),(W*2,(hi[1]-g)*s*2)],fill=(120,160,255));D.text((2,(hi[1]-g)*s*2+2),f'{g:.2f}',fill=(200,0,0))
    return im
a=view(0,-1,0,0,(0,1),(-.40,0),(.40,1.72),500);b=view(0,1,0,0,(1,0),(-.40,0),(.45,1.72),500)
s=Image.new('RGB',(a.width+b.width,a.height));s.paste(a,(0,0));s.paste(b,(a.width,0));s.crop((0,0,s.width,860)).save('o1.png');s.crop((0,860,s.width,1720)).save('o2.png')
