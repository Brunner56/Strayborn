// checks every hand in every performance stays joined to its arm: wrist bend within reach, hand on the end of the forearm, held things in the palm
const fs=require('fs');eval(['sculpt.js','rig.js','poses.js'].map(f=>fs.readFileSync(f,'utf8')).join('')+';globalThis.K=RIG();globalThis.PO=POSES(K)');
const k=globalThis.K,{nz,sub,dot,colm,ap,len}=k,HOLD=new Function(fs.readFileSync('gfx2.js','utf8').match(/HOLD=\{[^;]*\};/)[0]+'return HOLD')(),MAXB=+(process.argv[2]||46),deg=a=>Math.acos(Math.max(-1,Math.min(1,a)))*180/Math.PI;
let bad=0;const report=(name,fn)=>{let mb=0,gap=0,held=0;for(let bt=0;bt<16;bt+=.13){const{R,hold}=fn(bt);for(const s of[0,1]){const H=R.hands[s];if(!H)continue;const fa=nz(sub(R.wr[s],R.el[s]));mb=Math.max(mb,deg(dot(fa,nz(colm(H,1)))));gap=Math.max(gap,len(sub([H[12],H[13],H[14]],R.wr[s])))}for(const[s,p]of hold||[])held=Math.max(held,len(sub(ap(R.hands[s],[0,.1,.036]),p)))}
 const ok=mb<=MAXB&&gap<.002&&held<.012;if(!ok)bad++;console.log((ok?'ok  ':'FAIL'),name.padEnd(14),'wrist bend max',mb.toFixed(0)+'°','gap',(gap*1000).toFixed(0)+'mm','held',(held*1000).toFixed(0)+'mm')};
for(const kind of['g','b'])for(const st of[{},{on:1},{out:1},{jump:.5}])report(kind+JSON.stringify(st),bt=>{const r=PO.picker(kind,{bt,hy:1,...st,...HOLD,gz:.33,dir:Math.floor(bt*2)%2?1:-1,since:(bt*2%1)*.25,fx:.44+.34*((bt*.37)%1)});return{R:k.pose(r.p)}});
for(const st of[{},{o:.8},{ar:1},{on:1}])report('v'+JSON.stringify(st),bt=>{const r=PO.singer({bt,hy:1,st:{},dt:.016,...st});return{R:k.pose(r.p),hold:[[1,r.mic.c]]}});
const HITA={1:[-.78,1.0,-.42],3:[-.72,1.5,.12]},HITB={0:[-.16,.8,-.52],2:[.2,1.06,.0]};
report('d',bt=>{const u=bt%1,A={pt:HITA[bt%2<1?1:3],li:.3*Math.sin(Math.PI*u)},Z={pt:HITB[bt%4<2?0:2],li:.3*Math.sin(Math.PI*((u+.5)%1))},r=PO.drummer({bt,hy:1,A,Z,kp:0});return{R:k.pose(r.p)}});
process.exitCode=bad?1:0;console.log(bad?bad+' failing':'all hands joined')
