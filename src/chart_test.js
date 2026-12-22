// Charts for every song, part, difficulty and layout: run `node chart_test.js` after build.sh.
// Checks: each level holds every note of the one below, notes are playable (spacing, frets, no tails over the next note),
// repeated bars are charted the same way, the tune's direction is followed, and chord or pitch changes move the hand.
const fs=require('fs'),vm=require('vm'),assert=require('assert'),s=fs.readFileSync(__dirname+'/t.js','utf8');
const cut=(a,b)=>{const i=s.indexOf(a);assert(i>=0,a);return s.slice(i,s.indexOf(b,i+a.length))};
const {SONGS,CHART}=vm.runInNewContext(`const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),MUSIC=[];`+s.match(/const rng=.*/)[0]+'\n'+cut('/* ---------- vocals: words','const SR=')+'const SR=44100;'+cut('function plan(s)','const hz=')+cut('const OST=',"/* ---------- Strayborn's own")+cut('/* ---------- events -> playable chart','/* ---------- audio ----------')+`
 for(const k in OST){const o=OST[k];SONGS.push({id:'ost-'+k.toLowerCase().replace(/[^a-z0-9]+/g,'-'),an:o.plan})}
 for(const s of SONGS)s.pl=s.an?Object.assign(s.an,{id:s.id,real:1}):plan(s);({SONGS,CHART})`,{console});
const GAP=[.33,.165,.09,.08,.05],PEAK=[2.8,4.1,6.6,8.6,9],tally={};
for(const{id,pl}of SONGS){const B=pl.beats,at=t=>{let i=0;while(i<B.length-2&&B[i+1]<=t+.002)i++;return Math.round((i+(t-B[i])/(B[i+1]-B[i]))*4)};
 for(const part of'grbd')for(const six of part==='d'?[false]:[false,true]){const src=part==='r'?CHART.rhythm(pl):pl.ev[part],bars={};for(const e of src){const q=at(e.t);(bars[q>>4]??=[]).push((q&15)+':'+(part==='d'?e.k:e.p))}let low=null;
  for(let d=0;d<5;d++){const N=CHART.make(pl,part,d,six),L=part==='d'?5:six?6:[3,4,5,5,5][d],w=`${id} ${part} ${six?'six':'five'} ${d}`,ts=N.map(n=>at(n.t)),T=tally[part+d]??={bar:0,same:0,up:0,upN:0,mv:0,mvN:0};
   assert(N.length>20,w+' is empty');if(low)assert(low.every(q=>ts.includes(q)),w+' drops a note of the level below');low=ts;
   N.forEach((n,i)=>{const x=N[i+1];assert(n.l.length&&new Set(n.l).size===n.l.length&&n.l.every(l=>Number.isInteger(l)&&l>=0&&l<L),w+' lanes '+n.l);if(x){assert(x.t-n.t>=GAP[d],`${w} notes ${(x.t-n.t).toFixed(3)}s apart at ${n.t.toFixed(2)}`);assert(n.t+n.d<=x.t,w+' tail runs over the next note')}
    let k=i;while(k<N.length&&N[k].t<n.t+4)k++;assert((k-i)/4<=PEAK[d],`${w} ${(k-i)/4} notes a second at ${n.t.toFixed(1)}`)});
   const got={},seen={};N.forEach((n,i)=>(got[ts[i]>>4]??=[]).push((ts[i]&15)+':'+n.l.join('')));for(const b in bars){const k=bars[b].join();if(k in seen){T.bar++;T.same+=seen[k]===(got[b]||[]).join()}else seen[k]=(got[b]||[]).join()}
   if(part!=='d'){let a=null;for(const n of N){const e=src.find(e=>e.t===n.t);if(!e)continue;if(a&&n.t-a.t<1.5&&(e.p-a.p)%12){T.mvN++;T.mv+=n.l.join()!==a.l.join();if(part!=='r'){const m=l=>l.reduce((x,y)=>x+(six?[0,2,4,1,3,5][y]:y),0)/l.length;T.upN++;T.up+=Math.sign(m(n.l)-m(a.l))===Math.sign(e.p-a.p)}}a={p:e.p,l:n.l,t:n.t}}}}}}
for(const k in tally){const T=tally[k],r=(a,b)=>b?Math.round(a/b*100):null,o={same:r(T.same,T.bar),direction:r(T.up,T.upN),moves:r(T.mv,T.mvN)};console.log(k,JSON.stringify(o));assert(o.same>=80,k+' repeated bars');if(o.direction!=null)assert(o.direction>=82,k+' direction');if(o.moves!=null)assert(o.moves>=88,k+' changes')}
console.log('charts ok');
