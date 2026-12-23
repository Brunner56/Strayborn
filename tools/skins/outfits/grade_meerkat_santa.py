# red that bled into the white fleece goes back to white
import numpy as np
w=np.clip(kw[:,2]*1.6-.3,0,1)[:,None];l=cs@np.array([.3,.59,.11]);sat=(cs.max(1)-cs.min(1))/np.maximum(cs.max(1),6);t=w*np.clip((sat-.10)/.12,0,1)[:,None];cs=cs*(1-t)+np.maximum(l*1.25,178)[:,None]*np.array([1.0,.985,.96])*t
# cloth ironed flat under the arms keeps no crumples in its surface either
e=np.clip((np.abs(p[:,0])-.125)/.025,0,1)*np.clip((p[:,1]-1.0)/.05,0,1)*np.clip((1.27-p[:,1])/.05,0,1)*np.clip((.205-np.abs(p[:,0]))/.02,0,1)*(kw[:,0]>.5);e=(e*.85)[:,None];tn=tn*(1-e)+np.array([0,0,1.])*e;tn/=np.linalg.norm(tn,axis=1,keepdims=True)
# the notch of the left lapel had a pink smear
k=np.clip((p[:,1]-1.27)/.01,0,1)*np.clip((1.43-p[:,1])/.01,0,1)*np.clip((.175-np.abs(p[:,0]))/.01,0,1)*np.clip((np.abs(p[:,0])-.07)/.01,0,1)*(p[:,2]>.0);l=cs@np.array([.3,.59,.11]);k=(k*np.clip((l-62)/25,0,1)*np.clip(((cs[:,0]-cs[:,1])-14)/14,0,1)*np.clip(1-kw[:,1]*2,0,1))[:,None];cs=cs*(1-k)+np.array([205,200,192.])*k
