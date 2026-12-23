// plays each performance frame by frame through a made-up song and looks for what reads as robotic or broken: joints that jump between frames, planted feet that slide, feet through the floor, players who hardly vary
const fs=require('fs');eval(['sculpt.js','rig.js','poses.js'].map(f=>fs.readFileSync(f,'utf8')).join('')+';globalThis.K=RIG();globalThis.PO=POSES(K)');
const k=globalThis.K,HOLD=new Function(fs.readFileSync('gfx2.js','utf8').match(/HOLD=\{[^;]*\};/)[0]+'return HOLD')(),len=k.len,sub=k.sub;let bad=0;
const HITA={1:[-.78,1.0,-.42],3:[-.72,1.5,.12]},HITB={0:[-.16,.8,-.52],2:[.2,1.06,.0]};
for(const bpm of process.argv[2]?[+process.argv[2]]:[92,128,176]){const sp=60/bpm,beats=Array.from({length:257},(_,i)=>i*sp),dens=[2,.5,1,.25,4,0,1,3],ev=[];for(let b=0;b<256;b++){const d=dens[Math.floor(b/8)%8];if(d)for(let q=0;q<Math.max(1,d);q++)if(d>=1||b%(1/d)===0)ev.push({t:(b+q/d*(d>1?1:0))*sp,d:d<1?sp/d*.9:.1,k:q&1})}
 for(const kind of'gbvd'){const ch=PO.choreo(kind,ev,beats,5),st={},fps=60,used=new Set(ch.out.map(o=>o.m));let prev=null,jump=0,jw='',slide=0,sw='',floor=0,miss=0;
  for(let t=0;t<beats[255];t+=1/fps){const bt=t/sp,c={bt,hy:.9,ch,...HOLD,gz:.33,st,dt:1/fps,since:9,free:0};let p;const u=bt%1,cyc=(bt/16)%1,fr=Math.max(0,Math.sin(cyc*Math.PI*2))**.5;
   if(kind==='d')p=PO.drummer({...c,rest:PO.sm(0,1,fr),A:{pt:HITA[1],li:.3*Math.sin(Math.PI*u)},Z:{pt:HITB[0],li:.3*Math.sin(Math.PI*((u+.5)%1))}}).p;else if(kind==='v')p=PO.singer({...c,o:cyc>.6?.5:0,down:PO.sm(0,1,fr)}).p;else p=PO.picker(kind,{...c,free:PO.sm(0,1,fr)}).p;
   const R=k.pose(p),J={head:k.ap(R.M[3],[0,1.7,.1]),rh:R.wr[0],lh:R.wr[1],re:R.el[0],le:R.el[1],rk:R.kn[0],lk:R.kn[1],pel:p.pel};miss=Math.max(miss,R.miss);
   const feet=[0,1].map(s=>{const M=R.M[s?12:15];return[k.ap(M,[s?.14:-.14,.0,.1]),k.ap(M,[s?.14:-.14,.0,-.06])]});for(const f of feet)for(const q of f)floor=Math.max(floor,-q[1]);
   if(prev){for(const n in J){const v=sub(J[n],prev.J[n]);if(prev.v){const a=len(sub(v,prev.v[n]))*(n[1]==='k'?.55:1); // a stomp stops a knee dead, as it should
     if(a>jump){jump=a;jw=n+' '+(+v[0].toFixed(2))+','+(+v[1].toFixed(2))+','+(+v[2].toFixed(2))+' at beat '+bt.toFixed(1)+' in '+ch.out[Math.floor(bt*ch.rate/8)].m}}(prev.nv||={})[n]=v}
    if(kind!=='d')for(const s of[0,1]){const a=feet[s],b=prev.feet[s],q=a[0][1]<a[1][1]?0:1;if(a[q][1]<.004&&b[q][1]<.004){const d=Math.hypot(a[q][0]-b[q][0],a[q][2]-b[q][2])*fps;if(d>slide){slide=d;sw=(s?'left':'right')+' at beat '+bt.toFixed(1)+' in '+ch.out[Math.floor(bt*ch.rate/8)].m}}}}
   prev={J,feet,v:prev?.nv}}
  const ok=jump<.03&&slide<.12&&floor<.012&&used.size>=(kind==='d'?3:5)&&miss<.03;if(!ok)bad++;console.log(ok?'ok  ':'FAIL',bpm,kind,'jerk',(jump*1000).toFixed(0)+'mm',jw,'| slide',(slide*100).toFixed(0)+'cm/s',sw,'| floor',(floor*1000).toFixed(0)+'mm | reach',(miss*1000).toFixed(0)+'mm |',[...used].join(' '))}}
process.exitCode=bad?1:0;console.log(bad?bad+' failing':'all smooth')
