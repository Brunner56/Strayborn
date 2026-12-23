// simp.mjs dir tris : weld game.bin (f32 positions, u32 triangles) and simplify it
import {MeshoptSimplifier as S} from './js/node_modules/meshoptimizer/index.js';import fs from 'fs';
await S.ready;const D=process.argv[2],T=+process.argv[3],f=n=>{const b=fs.readFileSync(D+'/'+n);return b.buffer.slice(b.byteOffset,b.byteOffset+b.length)};
const V=new Float32Array(f('w_p.f32')),I=new Uint32Array(f('w_i.u32'));const[o,e]=S.simplify(I,V,3,T*3,1,[]);console.log(D,I.length/3,'->',o.length/3,'err',e);fs.writeFileSync(D+'/lo_i.u32',Buffer.from(o.buffer,o.byteOffset,o.byteLength));
