# puts the strands of hstr.npz into a body.glb as one extra block (extras.hair): python hput.py in.glb out.glb
import numpy as np,json,struct,sys
z=np.load('hstr.npz');g=lambda a:np.stack([a[:,0],a[:,2],-a[:,1]],1);P,N,t,s,o=g(z['P']),g(z['N']),z['t'],z['s'],z['o'];dy=z['d'];N=N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-9);lo=P.min(0);ex=P.max(0)-lo;n=len(o)-1;rg=np.random.default_rng(3);R=[]
for k in rg.permutation(n):
    a,b=o[k],o[k+1];i=np.r_[a,np.arange(a,b),b-1];r=int(rg.integers(128))*2;q=np.zeros(len(i),[('p','<u2',3),('w','<u2'),('n','i1',3),('s','i1')]);q['p']=np.round((P[i]-lo)/ex*65535);w=np.round(t[i]*254).astype(int);w[-1]=255;q['w']=w*256+r;q['n']=np.round(N[i]*127);q['s']=np.round(np.clip(s[i],.01,1)*127)*(-1 if dy[k] else 1);R.append(q)
D=np.concatenate(R).tobytes();f=open(sys.argv[1],'rb').read();jl=struct.unpack('<I',f[12:16])[0];J=json.loads(f[20:20+jl]);bl=struct.unpack('<I',f[20+jl:24+jl])[0];B=f[28+jl:28+jl+bl]
# the scalp and cheek at the edge of the head of hair, where no strand runs, is coat (kind -1)
from scipy.spatial import cKDTree as KT
at=J['meshes'][0]['primitives'][0]['attributes'];B=bytearray(B);acc=lambda a:np.frombuffer(B,'<f4',J['accessors'][a]['count']*(3 if J['accessors'][a]['type']=='VEC3' else 1),J['bufferViews'][J['accessors'][a]['bufferView']]['byteOffset']+J['accessors'][a].get('byteOffset',0))
assert J['accessors'][at['_KIND']]['componentType']==5126,J['accessors'][at['_KIND']];V=acc(at['POSITION']).reshape(-1,3);K=acc(at['_KIND']);h=np.round(K)==9;q=np.concatenate([P[:-1]*(1-f)+P[1:]*f for f in(0,.34,.67)])[np.tile(np.r_[t[:-1]<t[1:]],3)];Pl=np.load('heat2.npz')['P'].astype(float);Pu=np.load('heat2b.npz')['P'].astype(float);V0=g(Pu)[KT(g(Pl)).query(V[h])[1]];d=KT(q).query(V0)[0];K=K.copy()
# islands of coat inside the head of hair (a fold the material picker missed) belong to it
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
b=np.load('body.npz');kk=np.round(np.load('kindv.npy'));Pl=np.load('heat2.npz')['P'].astype(float);E=np.concatenate([b['I'][:,[0,1]],b['I'][:,[1,2]]]);E=E[(kk[E]!=9).all(1)];lb=cc(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(len(kk),)*2),directed=False)[1];sz=np.bincount(lb);isl=(kk!=9)&(sz[lb]<400)&(np.abs(KT(P).query(g(Pu))[0])<.008);print('islands',isl.sum());K[KT(g(Pl[isl])).query(V)[0]<1e-4]=9
kl=np.round(np.load('kindv.npy'));ct=KT(g(Pu[(kl==1)&(Pu[:,2]>1.40)])).query(V0)[0];w=np.nonzero(h)[0][(d>.0028)&(ct<.012)]  # not the tips of locks that hang free: those stay hair
K[w]=-1;print('coat again',len(w),'of',h.sum());v=J['bufferViews'][J['accessors'][at['_KIND']]['bufferView']]['byteOffset'];B[v:v+K.nbytes]=K.tobytes();B=bytes(B)
if 'hair' in J.get('extras',{}):v=J['bufferViews'].pop(J['extras']['hair']['view']);B=B[:v['byteOffset']]
B+=b'\0'*(-len(B)%4);J['bufferViews'].append({'buffer':0,'byteOffset':len(B),'byteLength':len(D)});J.setdefault('extras',{})['hair']={'view':len(J['bufferViews'])-1,'lo':[float(x) for x in lo],'ex':[float(x) for x in ex],'strands':n};B+=D;B+=b'\0'*(-len(B)%4);J['buffers'][0]['byteLength']=len(B)
j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-len(j)%4);O=b'glTF'+struct.pack('<II',2,28+len(j)+len(B))+struct.pack('<I',len(j))+b'JSON'+j+struct.pack('<I',len(B))+b'BIN\0'+B;open(sys.argv[2],'wb').write(O);print(len(O),'of 33554432',len(D))
