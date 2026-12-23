import json,struct,numpy as np,io
from PIL import Image
b=open('dl/plain.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);o=28+n
def acc(i):
    a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];c={5126:'f4',5125:'u4',5123:'u2',5122:'i2',5121:'u1',5120:'i1'}[a['componentType']];k={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']];st=v.get('byteStride',0);off=o+v.get('byteOffset',0)+a.get('byteOffset',0);sz=np.dtype(c).itemsize*k
    if st and st!=sz:
        r=np.frombuffer(b,'u1',a['count']*st-(st-sz),off);r=np.lib.stride_tricks.as_strided(r,(a['count'],sz),(st,1));return np.ascontiguousarray(r).view(c).reshape(-1,k).copy()
    return np.frombuffer(b,c,a['count']*k,off).reshape(-1,k).copy()
acc0=acc
def acc(i):
    a=J['accessors'][i];r=acc0(i)
    return r.astype('f4')/{5123:65535,5122:32767,5121:255,5120:127}[a['componentType']] if a.get('normalized') else r
p=J['meshes'][0]['primitives'][0]
P,N,U,I=[acc(p['attributes'][k]) for k in('POSITION','NORMAL','TEXCOORD_0')]+[acc(p['indices']).reshape(-1,3)]
M=[x for x in J['nodes'] if 'mesh' in x][0];P+=np.array(M.get('translation',[0,0,0]),'f4');print(M)
S=float(np.load('S.npy')[0]);f=lambda V:np.stack([-V[:,2],-V[:,0],V[:,1]],1)
P=f(P)*S;P[:,2]-=P[:,2].min();P[:,0]-=.02;N=f(N)
for im in J['images']:
    v=J['bufferViews'][im['bufferView']];q=Image.open(io.BytesIO(b[o+v.get('byteOffset',0):][:v['byteLength']]));q.save('hi_'+im['name'].split('_')[-1]+'.png',compress_level=1)
print(P.min(0),P.max(0),J['materials']);np.savez('hi.npz',P=P,N=N,U=U,I=I)
C=np.asarray(Image.open('hi_basecolor.png').convert('RGB'));h,w=C.shape[:2]
from scipy.spatial import cKDTree
L=np.load('heat.npz')['P'];d,k=cKDTree(P).query(L,workers=-1);print('lo-hi dist',d.max())
u=U[k];np.save('lo_c.npy',C[(u[:,1]*h).astype(int).clip(0,h-1),(u[:,0]*w).astype(int).clip(0,w-1)])
