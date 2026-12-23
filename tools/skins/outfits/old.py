import numpy as np,json,struct,io,sys
from PIL import Image
sys.path.insert(0,'/tmp/sk')
def load(f):
  b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);o=28+n
  def acc(i):
    a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];c={5126:'f4',5125:'u4',5123:'u2',5121:'u1'}[a['componentType']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];r=np.frombuffer(b,c,a['count']*k,o+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
    return r/{'u1':255,'u2':65535}[c] if a.get('normalized') else r
  p=J['meshes'][0]['primitives'][0];A=p['attributes'];s=J['skins'][0];nm=[J['nodes'][i]['name'] for i in s['joints']];ib=acc(s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);rest=np.linalg.inv(ib)[:,:3,3]
  g=J['images'][J['textures'][J['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']];v=J['bufferViews'][g['bufferView']];im=np.asarray(Image.open(io.BytesIO(b[o+v.get('byteOffset',0):][:v['byteLength']])).convert('RGB'))
  return dict(P=acc(A['POSITION']),N=acc(A['NORMAL']),U=acc(A['TEXCOORD_0']),J=acc(A['JOINTS_0']).astype(int),W=acc(A['WEIGHTS_0']),I=acc(p['indices']).reshape(-1,3).astype(int),names=nm,rest=rest,im=im,ibm=ib,json=J)
def dens(P,N,U,I,im,k=3):
  w=np.array([[1/3]*3,[.6,.2,.2],[.2,.6,.2],[.2,.2,.6],[.45,.45,.1],[.45,.1,.45],[.1,.45,.45]]);f=lambda A:np.einsum('ka,taj->tkj',w,A[I]).reshape(-1,A.shape[1]);p,n,u=f(P),f(N),f(U);h=im.shape[0];return p,n,im[np.clip((u[:,1]*h).astype(int),0,h-1),np.clip((u[:,0]*h).astype(int),0,h-1)].astype(float)
