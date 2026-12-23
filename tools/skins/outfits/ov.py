# ov.py dir animal : new model (scaled to the game skin's height) with the old joints drawn on, front and side, plus the old skin beside it
import sys;sys.path.insert(0,'/tmp/sk')
import numpy as np
from old import load,dens
from PIL import Image,ImageDraw
Image.MAX_IMAGE_PIXELS=None
D,a=sys.argv[1:3];H={'fox':1.70,'wolf':1.85,'meerkat':1.70}[a];z=np.load(f'/tmp/sk/{D}/raw.npz');P=z['P'];N=z['N'];U=z['U'];C=np.asarray(Image.open(f'/tmp/sk/{D}/color.png'));c=C[np.clip((U[:,1]*4096).astype(int),0,4095),np.clip((U[:,0]*4096).astype(int),0,4095)].astype(float)
s=H/(P[:,1].max()-P[:,1].min());Q=np.stack([-P[:,2]*s,(P[:,1]-P[:,1].min())*s,P[:,0]*s],1);M=np.stack([-N[:,2],N[:,1],N[:,0]],1)
d=load(f'/home/user/Strayborn/src/models/{a}_punk/body.glb');p,n,k=dens(d['P'],d['N'],d['U'],d['I'],d['im'])
print('head front z old/new',p[p[:,1]>1.3][:,2].max(),Q[Q[:,1]>1.3][:,2].max(),'x mid',(p[p[:,1]<.1][:,0].min()+p[p[:,1]<.1][:,0].max())/2,(Q[Q[:,1]<.1][:,0].min()+Q[Q[:,1]<.1][:,0].max())/2)
S=620;W=560;HH=int(H*S)+40
def view(P,C,N,side):
  u,v,w=(P[:,0],P[:,1],P[:,2]) if not side else (-P[:,2],P[:,1],P[:,0]);nz=N[:,2] if not side else N[:,0];g=nz>0;x=(W/2+u[g]*S).astype(int).clip(0,W-1);y=(HH-20-v[g]*S).astype(int).clip(0,HH-1);o=np.argsort(w[g]);im=np.full((HH,W,3),40.);l=(.45+.55*nz[g])[:,None];im[y[o],x[o]]=(C[g]*l*1.3)[o];return Image.fromarray(im.clip(0,255).astype('u1'))
im=Image.new('RGB',(W*4,HH))
for i,(q,cc,m) in enumerate([(p,k,n),(Q,c,M)]):
  for side in(0,1):
    v=view(q,cc,m,side);dr=ImageDraw.Draw(v)
    for g in range(0,19):y=HH-20-g*.1*S;dr.line([(0,y),(W,y)],fill=(90,90,130) if g%5 else (200,200,90))
    for g in range(-4,5):x=W/2+g*.1*S;dr.line([(x,0),(x,HH)],fill=(90,90,130) if g else (200,200,90))
    for nm,r in zip(d['names'],d['rest']):
      if nm[:3] in('ear','jaw') or side and nm.endswith('.R'):continue
      x=W/2+(r[0] if not side else -r[2])*S;y=HH-20-r[1]*S;dr.ellipse([x-4,y-4,x+4,y+4],fill=(0,255,80))
    im.paste(v,((i+side*2)*W,0))
im.save(f'/tmp/sk/{D}/ov.png');np.savez(f'/tmp/sk/{D}/game.npz',P=Q.astype('f4'),N=M.astype('f4'),C=c.astype('u1'),U=U,I=z['I'])
