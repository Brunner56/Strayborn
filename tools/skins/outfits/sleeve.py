# sleeve.py : which points are sleeve and which are jacket. Hems, belts and chains hang right beside the arms, so distance alone can't tell:
# cut the body in thin slices and keep the island of points that sits round the arm's line
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
def sleeve(P,S,E,H,r=.10):
  """0..1 per point: 1 on the arm that runs shoulder S, elbow E, wrist H"""
  sg=np.sign(H[0]);n=len(P);m=np.zeros(n);line=lambda y:np.array([np.interp(y,[H[1]-.15,H[1],E[1],S[1]],[H[0]+(H-E)[0]*.15/(E[1]-H[1]),H[0],E[0],S[0]]),np.interp(y,[H[1]-.15,H[1],E[1],S[1]],[H[2]+(H-E)[2]*.15/(E[1]-H[1]),H[2],E[2],S[2]])])
  st=.006;c=.006;ys=np.arange(H[1]-.13,S[1]+.02,st);near=np.nonzero((P[:,0]*sg>.05)&(P[:,1]>ys[0]-st)&(P[:,1]<ys[-1]+st))[0];Q=P[near];b=((Q[:,1]-ys[0])/st).astype(int);good={};late=[]
  for i in range(len(ys)):
    a=near[(b>=i-1)&(b<=i+1)];q=near[b==i]
    if len(q)<8:continue
    ce=line(ys[i]);o=P[a][:,[0,2]].min(0)-c*3;g=((P[a][:,[0,2]]-o)/c).astype(int);G=np.zeros(g.max(0)+4,bool);G[g[:,0],g[:,1]]=1;L,k=nd.label(G,np.ones((3,3)));gq=((P[q][:,[0,2]]-o)/c).astype(int);l=L[gq[:,0],gq[:,1]];d=np.hypot(*(P[q][:,[0,2]]-ce).T)
    # an island that reaches in to the middle is the body; one that sits round the line is sleeve, glove or cuff
    for j in range(1,k+1):
      s=l==j
      if not s.any():continue
      e=np.array([(g[L[g[:,0],g[:,1]]==j]*c+o)]).reshape(-1,2);inn=(e[:,0]*sg).min()<.10;md=np.hypot(*(e-ce).T)
      if not inn:m[q[s]]=1. if np.hypot(*((e.max(0)+e.min(0))/2-ce))<.075 or md.mean()<.10 else 0.
      elif md.min()<.07:late.append((i,q[s],d[s]))
      if not inn and m[q[s]].any():good[i]=max(good.get(i,0),np.percentile(d[s],97))
  # where arm and jacket touch, the arm is as thick there as it is just below
  k=sorted(good)
  for i,q,d in late:
    R=min(r,np.interp(i,k,[good[a] for a in k])+.004) if k and k[0]<i else r
    m[q]=np.clip((R-d)/.008+.5,0,1)*np.clip((P[q][:,0]*sg-.14)/.04,0,1)
  return m
