# patch.py : the four jacket patches: the drawing under the band's name, on clear ground (the cloth is drawn by the game)
import sys,numpy as np;from PIL import Image
sys.path.insert(0,'/tmp/sk');exec(open('/tmp/sk/grade_common.py').read())
import os,subprocess
L=logo_()
for o,k in(('wolf','skull'),('moth','moth'),('horns','krampus'),('reaper','reaper')):
  s=f'/tmp/ai/ba_{k}.png'
  if not os.path.exists(s):s='/tmp/ai/ba_skull.png'
  B=np.asarray(Image.open(s).convert('RGB')).copy()
  if k=='skull':
    f=np.linspace(0,1,13)[:,None,None];q=B[379].astype(float)[None]*(1-f)+B[391].astype(float)[None]*f;keep=np.zeros(768,bool);keep[:243]=1;keep[527:]=1;B[379:392,keep]=q[:,keep].astype('u1')
  if k=='moth':B[:195,300:470]=0;B[:,384:]=B[:,:384][:,::-1]
  if k=='reaper':
    x=np.arange(768);rng=np.random.default_rng(4);e=np.interp(x,np.arange(0,769,9),700-rng.random(86)**2*85);
    for i in x:B[int(e[i]):,i]=0
  s='/tmp/ai/b_.png';Image.fromarray(B).save(s)
  subprocess.run([sys.executable,'/tmp/ai/cutart.py',s,'/tmp/ai/c_.png'],check=True);A=Image.open('/tmp/ai/c_.png');W,H=1000,1120;im=Image.new('RGBA',(W,H),(0,0,0,0));lw=820;l=L.resize((lw,int(L.height*lw/L.width)),3);top=85;h0=H-85-(top+l.height)+18;k_=min(h0/A.height,840/A.width);a=A.resize((int(A.width*k_),int(A.height*k_)),3)
  im.alpha_composite(a,((W-a.width)//2,top+l.height-18+(h0-a.height)//2));im.alpha_composite(l,((W-lw)//2,top));im.save(f'/home/user/Strayborn/src/backart/{o}.webp',quality=88,method=6);im.save(f'/tmp/ai/p_{o}.png')
