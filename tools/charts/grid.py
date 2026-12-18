import librosa,numpy as np,json
sr=22050;H=128;fps=sr/H
def beats_for(s):
  if s=='Rush_to_Victory':
    P=0.6;ph=0.092;b=np.arange(ph,140,P)
  else:
    b=np.array(json.load(open('/tmp/ms/msr_beats.json')))
    # smooth: local quadratic fit over +-6 beats
    k=np.arange(len(b));sm=b.copy()
    for i in range(len(b)):
      a=max(0,i-6);c=min(len(b),i+7);p=np.polyfit(k[a:c],b[a:c],2 if c-a>4 else 1);sm[i]=np.polyval(p,i)
    b=sm
  return b
def slots(b,div=4):
  out=[]
  for i in range(len(b)-1):
    for q in range(div):out.append(b[i]+(b[i+1]-b[i])*q/div)
  return np.array(out)
def bands(s):
  y,_=librosa.load(f'/tmp/ms/out/{s}/drums.wav',sr=sr)
  S=np.abs(librosa.stft(y,n_fft=1024,hop_length=H))
  f=librosa.fft_frequencies(sr=sr,n_fft=1024)
  def flux(lo,hi):
    m=np.log1p(10*S[(f>=lo)&(f<hi)]);d=np.maximum(0,np.diff(m,axis=1,prepend=m[:,:1]));return d.mean(0)
  def en(lo,hi):return np.log1p(10*S[(f>=lo)&(f<hi)]).mean(0)
  return dict(kick=flux(30,120),snare=flux(180,350)+flux(1500,4000)*.7,hat=flux(7000,11000),cym=flux(4000,9000),tom=flux(80,250),cymE=en(5000,10000),lowE=en(30,120),midE=en(150,400))
