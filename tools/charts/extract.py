import sys,json,csv,numpy as np,librosa
sys.path.insert(0,'/tmp/chart');from grid import *
s=sys.argv[1];dur=librosa.get_duration(path=f'/tmp/ms/in/{s}.mp3')
b=beats_for(s);b=b[b<dur+1]
B=bands(s)
def at(x,t,w=.03):
  i0=int((t-w)*fps);i1=int((t+w)*fps)+1;q=x[max(0,i0):max(0,i1)];return q.max() if len(q) else 0
def norm(v,win=128):  # rolling 95th pct over ~8 bars of 16ths, with global floor
  g=np.percentile(v,97);out=np.zeros_like(v)
  for i in range(len(v)):
    a=max(0,i-win//2);c=min(len(v),i+win//2);loc=np.percentile(v[a:c],95)
    out[i]=v[i]/max(loc,g*.45)
  return out
# half-beat phase: kicks should land on beats more than off-beats
sl=slots(b,4)
K=np.array([at(B['kick'],t) for t in sl]);Sn=np.array([at(B['snare'],t) for t in sl])
on=K[0::4].mean()+K[2::4].mean()*0;off=K[2::4].mean()
print('kick on/off beat',round(K[0::4].mean(),3),round(K[2::4].mean(),3),'snare',round(Sn[0::4].mean(),3),round(Sn[2::4].mean(),3))
if K[2::4].mean()>K[0::4].mean()*1.15 and Sn[0::4].mean()>Sn[2::4].mean():
  mid=(b[:-1]+b[1:])/2;b=np.concatenate([[b[0]-(b[1]-b[0])/2],mid]);print('shifted half beat')
  sl=slots(b,4);K=np.array([at(B['kick'],t) for t in sl]);Sn=np.array([at(B['snare'],t) for t in sl])
# bar phase: kick on 1 & 3, snare on 2 & 4, cymbal crash on 1
C=np.array([at(B['cym'],t) for t in sl])
sc=[]
for p in range(4):
  idx=np.arange(p,len(b)-1,1)
  bi=(np.arange(len(b)-1)-p)%4
  kb=K[0::4];sb=Sn[0::4];cb=C[0::4]
  v=kb[bi==0].mean()+kb[bi==2].mean()-kb[bi==1].mean()-kb[bi==3].mean()+sb[bi==1].mean()+sb[bi==3].mean()-sb[bi==0].mean()-sb[bi==2].mean()+cb[bi==0].mean()-cb[bi!=0].mean()
  sc.append(v)
p=int(np.argmax(sc));print('bar phase scores',np.round(sc,3),'->',p)
# make beats start at a downbeat: prepend beats so index 0 is a downbeat (may be negative time -> drop to keep >=0 by prepending fewer)
P0=b[1]-b[0]
pre=(4-p)%4
nb=list(b)
for i in range(pre):nb.insert(0,nb[0]-P0)
b=np.array(nb)
while b[0]>0: b=np.concatenate([b[0]-P0*np.arange(4,0,-1),b])
# extend to end
while b[-1]<dur+4*P0: b=np.append(b,b[-1]+(b[-1]-b[-2]))
json.dump({'beats':[round(float(x),4) for x in b],'dur':dur},open(f'/tmp/chart/{s}_grid.json','w'))
print('first beats',b[:5],'n',len(b))
