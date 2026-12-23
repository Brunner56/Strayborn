# load.py dir : decode plain.glb -> raw.npz (P,N,U,I, y up, facing +z), textures
import numpy as np,json,struct,io,sys
from PIL import Image
D=sys.argv[1];b=open(D+'/plain.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);o=28+n
def acc(i):
  a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];c={5126:'f4',5125:'u4',5123:'u2',5122:'i2',5121:'u1',5120:'i1'}[a['componentType']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];st=v.get('byteStride',0);off=o+v.get('byteOffset',0)+a.get('byteOffset',0);sz=np.dtype(c).itemsize*k
  if st and st!=sz:
    r=np.frombuffer(b,'u1',a['count']*st-(st-sz),off);r=np.lib.stride_tricks.as_strided(r,(a['count'],sz),(st,1));r=np.ascontiguousarray(r).view(c).reshape(-1,k)
  else:r=np.frombuffer(b,c,a['count']*k,off).reshape(-1,k)
  return r.astype('f4')/{5123:65535,5122:32767,5121:255,5120:127}[a['componentType']] if a.get('normalized') else r.copy()
p=J['meshes'][0]['primitives'][0];P,N,U,I=[acc(p['attributes'][k]) for k in('POSITION','NORMAL','TEXCOORD_0')]+[acc(p['indices']).reshape(-1,3)]
nd=[x for x in J['nodes'] if 'mesh' in x][0];print({k:v for k,v in nd.items() if k!='mesh'},P.min(0),P.max(0),len(P),len(I))
for im,nm in zip(J['images'],[i['name'].split('_')[0] for i in J['images']]):
  v=J['bufferViews'][im['bufferView']];Image.open(io.BytesIO(b[o+v.get('byteOffset',0):][:v['byteLength']])).convert('RGB').save(D+'/'+{'Color':'color','ORM':'orm','NormalGL':'nm'}[nm]+'.png',compress_level=1)
np.savez(D+'/raw.npz',P=P,N=N,U=U,I=I)
