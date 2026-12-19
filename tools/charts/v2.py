import numpy as np,librosa
from grid import sr,H,fps
def env(st,s,lo,hi,nfft=1024,lag=1):
  y,_=librosa.load(f'/tmp/ms/out/{s}/{st}.wav',sr=sr)
  S=np.abs(librosa.stft(y,n_fft=nfft,hop_length=H));f=librosa.fft_frequencies(sr=sr,n_fft=nfft)
  m=np.log1p(20*S[(f>=lo)&(f<hi)])
  from scipy.ndimage import maximum_filter1d
  ref=maximum_filter1d(m,3,axis=0)  # superflux style
  d=np.zeros(m.shape[1]);d[lag:]=np.maximum(0,m[:,lag:]-ref[:,:-lag]).mean(0)
  return d,m.mean(0)
def pk(e,slot,delta=.08,avg=.6,mask_after=0,mask_ratio=.6):
  w=max(1,int(slot*.55*fps))
  e=e/np.percentile(e,99)
  P=librosa.util.peak_pick(e,pre_max=w,post_max=w,pre_avg=int(avg*fps),post_avg=int(avg*fps*.5),delta=delta,wait=w)
  out=[]
  for i in P:
    t=i/fps;v=e[i]
    if mask_after and out:
      pt,pv=out[-1]
      if t-pt<mask_after and v<pv*mask_ratio:continue
    out.append((t,v))
  return out
