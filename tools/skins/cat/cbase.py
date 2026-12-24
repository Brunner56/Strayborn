# how far a point stands off the trousers: thin-plate surface through the cloth on both sides of the chain
import numpy as np
from scipy.interpolate import RBFInterpolator
class Base:
    def __init__(s,P,cloth):
        s.f={}
        for q in(1,-1):
            m=cloth&(P[:,0]*q>.0)&(P[:,2]>.72)&(P[:,2]<1.0);u,r=s.uv(P[m],q);ok=np.abs(u[:,0])<2.45;u,r=u[ok],r[ok];k=np.random.default_rng(1).permutation(len(u))[:2600];s.f[q]=RBFInterpolator(u[k]*[.10,1],r[k],smoothing=3e-6,kernel='thin_plate_spline',neighbors=70)
    def uv(s,P,q):
        d=(P[:,:2]-[.055*q,-.012])*[q,1];return np.c_[np.arctan2(d[:,1],d[:,0]),P[:,2]],np.hypot(*d.T)
    def h(s,P):
        o=np.zeros(len(P))
        for q in(1,-1):
            m=P[:,0]*q>.0
            if m.any():u,r=s.uv(P[m],q);o[m]=r-s.f[q](u*[.10,1])
        return o
