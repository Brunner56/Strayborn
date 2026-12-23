import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import {MeshoptSimplifier as S} from 'meshoptimizer';import fs from 'fs';
await S.ready;const d=await new NodeIO().registerExtensions(ALL_EXTENSIONS).read('dl/plain.glb');const p=d.getRoot().listMeshes()[0].listPrimitives()[0];
let node=d.getRoot().listNodes().find(n=>n.getMesh());console.log('node mtx',node.getWorldMatrix());
const M=node.getWorldMatrix(),q=p.getAttribute('POSITION').getArray(),idx=p.getIndices().getArray(),n=q.length/3;
// weld on quantised position
const lut=new Map(),rm=new Uint32Array(n),P=[];
for(let i=0;i<n;i++){const k=Math.round(q[i*3]*2e5)+','+Math.round(q[i*3+1]*2e5)+','+Math.round(q[i*3+2]*2e5);let j=lut.get(k);if(j===undefined){j=P.length/3;lut.set(k,j);const a=q[i*3],b=q[i*3+1],c=q[i*3+2];P.push(a*M[0]+b*M[4]+c*M[8]+M[12],a*M[1]+b*M[5]+c*M[9]+M[13],a*M[2]+b*M[6]+c*M[10]+M[14])}rm[i]=j}
const I=new Uint32Array(idx.length);let m=0;for(let t=0;t<idx.length;t+=3){const a=rm[idx[t]],b=rm[idx[t+1]],c=rm[idx[t+2]];if(a!==b&&b!==c&&a!==c){I[m++]=a;I[m++]=b;I[m++]=c}}
const V=new Float32Array(P);console.log('verts',n,'welded',V.length/3,'tris',m/3);
fs.writeFileSync('hi_p.f32',Buffer.from(V.buffer));fs.writeFileSync('hi_i.u32',Buffer.from(I.buffer,0,m*4));
for(const T of [330000]){const[o,e]=S.simplify(I.subarray(0,m),V,3,T*3,1,[]);console.log(T,o.length/3,'err',e);
fs.writeFileSync('lo_p.f32',Buffer.from(V.buffer));fs.writeFileSync('lo_i.u32',Buffer.from(o.buffer,o.byteOffset,o.byteLength))}
