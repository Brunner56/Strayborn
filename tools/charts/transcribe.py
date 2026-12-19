import sys,json,csv,numpy as np,librosa
sys.path.insert(0,'/tmp/chart');from grid import bands,fps,sr,H
s=sys.argv[1];G=json.load(open(f'/tmp/chart/{s}_grid.json'));b=np.array(G['beats']);dur=G['dur']
spb=np.median(np.diff(b));bpm=60/spb
# ---- grid helpers
SL=[];SB=[]
for i in range(len(b)-1):
  for q in range(4):SL.append(b[i]+(b[i+1]-b[i])*q/4);SB.append(i+q/4)
  for q in (1,2):SL.append(b[i]+(b[i+1]-b[i])*q/3);SB.append(i+q/3)
SL=np.array(SL);SB=np.array(SB);o=np.argsort(SL);SL=SL[o];SB=SB[o]
def snap(t,trip=False):
  i=np.searchsorted(SL,t);c=[j for j in (i-1,i) if 0<=j<len(SL)]
  if not trip:c=[j for j in c if abs(SB[j]*4-round(SB[j]*4))<1e-6] or c
  # nearest 16th, unless a triplet slot is much closer
  best=min(c,key=lambda j:abs(SL[j]-t));return SL[best],SB[best]
def snap16(t):
  k=np.interp(t,b,np.arange(len(b)));q=round(k*4)/4;return float(np.interp(q,np.arange(len(b)),b)),q
def beat_of(t):return float(np.interp(t,b,np.arange(len(b))))
def rel_norm(v,lo=.4):
  if not len(v):return v
  g=np.percentile(v,96);return np.clip(v/g,0,1)
# ---- onset picking on an envelope
def picks(env,thr_rel=.18,min_gap=.07,win=4.0):
  out=[];n=len(env);W=int(win*fps)
  cum=np.concatenate([[0],np.cumsum(env)])
  mx=np.percentile(env,99)
  for i in range(2,n-2):
    if env[i]<env[i-1] or env[i]<env[i+1] or env[i]<env[i-2] or env[i]<env[i+2]:continue
    a=max(0,i-W);c=min(n,i+W);av=(cum[c]-cum[a])/(c-a)
    if env[i]>av*1.4+mx*thr_rel:
      t=i/fps
      if out and t-out[-1][0]<min_gap:
        if env[i]>out[-1][1]:out[-1]=(t,env[i])
        continue
      out.append((t,env[i]))
  return out
Bd=bands(s)
from v2 import env,pk
slot=spb/4
# ================= DRUMS =================
Ed={'L':env('drums',s,30,110)[0],'M':env('drums',s,170,320)[0],'N':env('drums',s,1500,5000)[0],'Hh':env('drums',s,7000,11000)[0]}
_,cE=env('drums',s,4000,10000)
SLOTS=[(float(np.interp(q,np.arange(len(b)),b)),q) for q in np.arange(0,len(b)-1,.25)]
SLOTS=[x for x in SLOTS if 0<=x[0]<dur]
def at(e,t,w=.035):
  i0=max(0,int((t-w)*fps));q=e[i0:int((t+w)*fps)+1];return q.max() if len(q) else 0
F={k:np.array([at(e,t) for t,_ in SLOTS]) for k,e in Ed.items()}
for k in F:  # local normalisation over ~8 bars, with a floor from the whole song
  v=F[k];g=np.percentile(v,98);o=np.zeros_like(v)
  for i in range(len(v)):
    a_=max(0,i-64);c_=min(len(v),i+64);o[i]=v[i]/max(np.percentile(v[a_:c_],96),g*.4)
  F[k]=o
def sustain(t):
  i=int(t*fps);j=int((t+.3)*fps)
  if j>=len(cE):return 0
  return cE[j]-np.median(cE[max(0,i-int(4*fps)):i+1])
gC=np.percentile([sustain(t) for t,_ in SLOTS],97)
import librosa as _l0
_yd,_=_l0.load(f'/tmp/ms/out/{s}/drums.wav',sr=sr);_g=np.sqrt(np.mean(_yd**2))
def _de(q):
  t0=float(np.interp(int(q//4)*4,np.arange(len(b)),b));t1=float(np.interp(int(q//4)*4+4,np.arange(len(b)),b));a_=max(0,int(t0*sr));c_=max(a_+1,int(t1*sr));return np.sqrt(np.mean(_yd[a_:c_]**2))/_g if a_<len(_yd) else 0
DE={}
D=[]
for i,(T,q) in enumerate(SLOTS):
  bq=int(q//4)
  if bq not in DE:DE[bq]=_de(q)
  if DE[bq]<.2:continue
  L,M,N,Hh=F['L'][i],F['M'][i],F['N'][i],F['Hh'][i]
  kk=L>=.45 and (L>=1.25*M or (L>=1.0 and L>=.8*M))
  sn=M>=.45 and M>=.9*L and N>=.35
  cr=Hh>=.6 and sustain(T)>=gC*.75 and (q%1==0)
  if cr and any(e['k']==3 and T-e['t']<spb*2.1 for e in D[-12:]):cr=False  # a ride on the crash: chart it as a cymbal on the hat lane
  hh=(Hh>=.17 and (q*2)%1==0 or Hh>=.5) and not cr
  if kk:D.append({'t':T,'k':4,'s':float(min(1,L))})
  if sn:D.append({'t':T,'k':0,'s':float(min(1,M))})
  if cr:D.append({'t':T,'k':3,'s':float(min(1,Hh))})
  elif hh:D.append({'t':T,'k':1,'s':float(min(1,Hh)*.8)})
D.sort(key=lambda e:(e['t'],e['k']))
# ================= PITCHED (basic-pitch) =================
def bp(st):
  r=[]
  for row in csv.reader(open(f'/tmp/ms/bpout/{s}__{st}_basic_pitch.csv')):
    if row[0].startswith('start'):continue
    r.append((float(row[0]),float(row[1]),int(row[2]),int(row[3])/127))
  return sorted(r)
def onsets_stem(st,thr=.1,gap=.09):
  y,_=librosa.load(f'/tmp/ms/out/{s}/{st}.wav',sr=sr)
  S=np.abs(librosa.stft(y,n_fft=2048,hop_length=H));m=np.log1p(10*S)
  f=librosa.fft_frequencies(sr=sr,n_fft=2048)
  sel=(f>40)&(f<(300 if st=='bass' else 5000))
  d=np.maximum(0,np.diff(m[sel],axis=1,prepend=m[sel][:,:1])).mean(0)
  rms=librosa.feature.rms(y=y,frame_length=2048,hop_length=H)[0]
  return picks(d,thr,gap),rms
def active(notes,t,lo=-1,hi=999,pre=.04,post=.12):
  return [n for n in notes if n[0]-pre<=t<=n[1] and n[0]<=t+post and lo<=n[2]<=hi]
def near_start(notes,t,w=.07):return [n for n in notes if abs(n[0]-t)<=w]
def mk_events(st,lo,hi,thr):
  N=bp(st);P,rms=onsets_stem(st,thr)
  st_=rel_norm(np.array([p[1] for p in P])) if P else []
  ev={};
  for (t,_),v in zip(P,st_):
    T,q=snap16(t)
    if abs(T-t)>.075:continue
    A=near_start(N,t) or active(N,t)
    A=[n for n in A if lo<=n[2]<=hi and n[3]>.18]
    if not A:continue
    ps=sorted(set(n[2] for n in A))
    end=max(n[1] for n in A)
    if q in ev and ev[q]['s']>=v:continue
    ev[q]={'t':T,'q':q,'ps':ps,'s':float(v),'end':end}
  # also basic-pitch note starts that onset picking missed (legato lead lines)
  return N,ev
# ---- per-slot onset evidence, made steadier by the same spot in neighbouring bars of the riff
def slotfeat(e):
  v=np.array([at(e,t) for t,_ in SLOTS]);g=np.percentile(v,98);o=np.zeros_like(v)
  for i in range(len(v)):
    a_=max(0,i-48);c_=min(len(v),i+48);o[i]=v[i]/max(np.percentile(v[a_:c_],95),g*.35)
  return o
def steady(v):
  o=v.copy()
  for i in range(len(v)):
    g0=(i//64)*64;same=[v[j] for j in range(g0+i%16,min(len(v),g0+64),16) if j!=i]
    if same:o[i]=.55*v[i]+.45*np.median(same)
  return o
def choose(f,floor,rel=1.18,w=8):
  out=[]
  for i in range(len(f)):
    a_=max(0,i-w);c_=min(len(f),i+w+1);med=np.median(f[a_:c_])
    if f[i]>=floor and (f[i]>=rel*med or f[i]>=floor*1.6) and not(i and f[i]<f[i-1]*.6):out.append(i)
  return out
NB=bp('bass');NG=bp('other')
def starts(N,lo,hi,minv=.2):
  v=np.zeros(len(SLOTS))
  for n in N:
    if lo<=n[2]<=hi and n[3]>=minv:
      i=int(round(float(np.interp(n[0],b,np.arange(len(b))))*4))
      if 0<=i<len(v) and abs(SLOTS[i][0]-n[0])<.07:v[i]=max(v[i],n[3])
  return v
def pitch_at(N,t,lo,hi):
  A=[n for n in N if n[0]-.06<=t+.03<=n[1] and lo<=n[2]<=hi and n[3]>.15]
  if not A:A=[n for n in N if abs(n[0]-t)<.16 and lo<=n[2]<=hi]
  return A
eb1,_=env('bass',s,40,200,2048);eb2,_=env('bass',s,200,1200,2048)
fb=steady(slotfeat(eb1)*.55+slotfeat(eb2)*.45+starts(NB,24,60)*.8)
eg1,_=env('other',s,150,1200);eg2,_=env('other',s,1500,6000)
fg=steady(slotfeat(eg2)*.6+slotfeat(eg1)*.4+starts(NG,36,80)*.6)
# bass: the notes the pitch tracker heard, octave doubles merged, snapped to the grid
Bv=[];NBs=sorted([n for n in NB if n[3]>=.22 and n[1]-n[0]>=.06],key=lambda n:(n[0],n[2]))
for n in NBs:
  T,q=snap16(n[0])
  if abs(T-n[0])>slot*.5:continue
  p=n[2]
  # an octave (or fifth) above a note that is still ringing is a harmonic, not a new note
  ring=[m for m in NBs if m[0]<n[0]-.05 and m[1]>n[0]+.05 and (p-m[2])%12 in(0,7) and p>m[2]]
  if ring:continue
  while p>52:p-=12
  while p<28:p+=12
  if Bv and Bv[-1]['q']==q:
    if p<Bv[-1]['p']:Bv[-1]['p']=p
    Bv[-1]['end']=max(Bv[-1]['end'],n[1]);continue
  i=int(round(q*4));ev=fb[i] if i<len(fb) else .5
  Bv.append({'t':T,'p':p,'s':float(min(1,.3+.35*n[3]/.6+.3*ev)),'d':0,'q':q,'end':n[1]})
# fill long gaps where the bass plainly re-picks the same note on the beat
def pattern_pick(f,floor,energy):
  out=[]
  nb=len(f)//16+1
  for bar in range(nb):
    v=f[bar*16:bar*16+16]
    if len(v)<16 or energy[bar]<.18:continue
    e=v[0::2].mean();o=v[1::2].mean();m=v.mean()
    for j in range(16):
      x=v[j]
      if e<floor and m<floor:ok=x>=floor*1.5
      elif o>=.88*e:ok=x>=.8*m
      elif j%2==0:ok=x>=.68*e
      else:ok=x>=1.2*e
      if ok:out.append(bar*16+j)
  return out
import librosa as _lb
def bar_energy(st):
  y,_=_lb.load(f'/tmp/ms/out/{s}/{st}.wav',sr=sr);g=np.sqrt(np.mean(y**2));out=[]
  for bar in range(len(b)//4+1):
    t0=b[min(len(b)-1,bar*4)];t1=b[min(len(b)-1,bar*4+4)]
    a_=max(0,int(t0*sr));c_=max(a_+1,int(t1*sr));out.append(float(np.sqrt(np.mean(y[a_:c_]**2))/g) if c_<=len(y) else 0)
  return out
Eo=bar_energy('other')
Rv=[];last=52;lastc=1
for i in pattern_pick(fg,.5,Eo):
  if i>=len(SLOTS):continue
  T,q=SLOTS[i];A=pitch_at(NG,T,36,76)
  if A:ps=sorted(set(n[2] for n in A));root=ps[0];c=1 if len(set(p%12 for p in ps))>=2 else 0;end=max(n[1] for n in A)
  else:root=last;c=lastc;end=T+.1
  last,lastc=root,c
  Rv.append({'t':T,'p':root,'s':float(min(1,.35+.5*fg[i])),'c':c,'d':0,'q':q,'end':end})
# lead line: notes the pitch tracker hears well above the rhythm chord
for e in Rv:
  A=pitch_at(NG,e['t'],36,96);e['top']=max([n[2] for n in A],default=e['p'])
lead=[]
for n in NG:
  if n[3]<.33 or n[1]-n[0]<.07 or n[2]<64:continue
  T,q=snap16(n[0])
  if abs(T-n[0])>slot*.5:continue
  ring=[m for m in NG if m[0]-.06<=n[0]<=m[1] and m[2]<n[2]]
  low=min([m[2] for m in ring],default=0)
  if low and n[2]-low<10:continue   # chord tone of a strum, not a melody
  lead.append({'t':T,'q':q,'p':n[2],'s':float(.45+.55*min(1,n[3])),'end':n[1]})
L={}
for e in lead:
  if e['q'] not in L or L[e['q']]['p']<e['p']:L[e['q']]=e
lead=[L[k] for k in sorted(L)]
def finish(E,maxd=4):
  for i,e in enumerate(E):
    nx=E[i+1]['t'] if i+1<len(E) else dur
    d=min(e['end'],nx)-e['t'];e['d']=round(max(0,min(maxd,d)),3)
finish(Bv);finish(Rv);finish(lead)
cnt={}
for e in lead:cnt[int(e['q']//8)]=cnt.get(int(e['q']//8),0)+1
leadwin={w for w,n in cnt.items() if n>=7}
G_=[{**e,'lead':1} for e in lead if int(e['q']//8) in leadwin]
G_+=[{**e,'p':e['top'],'lead':1} for e in Rv if int(e['q']//8) not in leadwin]
G_.sort(key=lambda e:e['t'])
R_=Rv
# vocal line: the tune on top, held notes, phrased every couple of bars
cand=sorted(lead+[{**e,'p':e['top']} for e in Rv if int(e['q']//8) not in leadwin],key=lambda e:e['t'])
V=[]
for e in cand:
  p=e['p']
  while p>71:p-=12
  while p<52:p+=12
  if V and e['q']-V[-1]['q']<.5:continue
  if V and p==V[-1]['p'] and e['q']-V[-1]['q']<=1.01 and e['q']//8==V[-1]['q']//8:V[-1]['end']=e['t']+spb*.45;continue
  V.append({'t':e['t'],'q':e['q'],'p':p,'end':max(e['end'],e['t']+spb*.35)})
V=[v for v in V if v['end']-v['t']>=spb*.3]
out=[];ph=-1;pq=-99
for i,v in enumerate(V):
  nx=V[i+1]['t'] if i+1<len(V) else dur
  d=min(v['end'],nx-.06)-v['t']
  if d<spb*.25:continue
  if v['q']-pq>3 or v['q']//8!=pq//8:ph+=1
  pq=v['q'];out.append({'t':round(v['t'],3),'d':round(min(d,spb*3),3),'p':int(v['p']),'ph':ph})
V=out
def clean(E,keys):return [{k:(round(float(e[k]),3) if isinstance(e[k],(float,np.floating)) else int(e[k])) for k in keys if k in e} for e in E]
res={'bpm':round(bpm),'beats':[round(float(x),3) for x in b],'dur':round(dur,3),
 'ev':{'g':clean(G_,['t','p','s','d','c','lead']),'r':clean(R_,['t','p','s','d','c']),'b':clean(Bv,['t','p','s','d']),'d':clean(D,['t','s','k']),'v':V}}
res['ev']['d']=clean(D,['t','s','k']);json.dump(res,open(f'/tmp/chart/{s}_plan.json','w'))
print(s,'bpm',round(bpm,2),{k:len(v) for k,v in res['ev'].items()},'leadwins',sorted(leadwin)[:40])
import os
if os.environ.get('DBG'):
  a,n=map(int,os.environ['DBG'].split(','))
  for bar in range(a,a+n):
    i0=[i for i,(t,q) in enumerate(SLOTS) if q==bar*4]
    if not i0:continue
    i0=i0[0];print('bar',bar,'g',' '.join(f'{x:.1f}' for x in fg[i0:i0+16]));print('       b',' '.join(f'{x:.1f}' for x in fb[i0:i0+16]))
