import json,numpy as np,base64
from PIL import Image,ImageDraw
t=open('/home/user/Strayborn/src/headfit.js').read();H=json.loads(t[t.index('{'):t.rindex('}')+1])['panther_punk']
d=json.load(open('dp.json'))['panther_punk'];f=lambda n,t='f4':np.frombuffer(base64.b64decode(d[n]),t)
P=f('pos').reshape(-1,3).astype(float);I=f('idx',np.uint32).reshape(-1,3)
im=Image.new('RGB',(1880,1000));dr=ImageDraw.Draw(im);S=2200;c_=['red','lime','cyan','yellow','magenta']
for i,q in enumerate(H['hd']):
  s=q.get('s',1);X=((P-np.array(q['o']))*[q['q'],1,1])@np.array(q['R'])/s
  T=I[(np.abs(X[I].mean(1)-[-.03,.1,0])<[.1,.1,.08]).all(1)];n=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;n*=q['q']
  for k,sg in enumerate((1,-1)):
    x0=i*940+k*470+235;xy=lambda v:(x0-sg*v[2]*S*s,60+v[1]*S*1.7*s)
    for j in np.argsort(sg*X[T].mean(1)[:,0]):c=int(40+170*max(0,n[j]@np.array([sg*.75,-.1,.65])));dr.polygon([xy(X[v]) for v in T[j]],fill=(c,c,c))
    for j,l in enumerate(q['fg']):
      dr.line([xy(v) for v in l],fill=c_[j],width=4);dr.ellipse([xy(l[0])[0]-5,xy(l[0])[1]-5,xy(l[0])[0]+5,xy(l[0])[1]+5],fill=c_[j])
im.save('t.jpg',quality=92)
