/* ---------- charts: from what each instrument plays to what the player plays ----------
   A chart is built in three steps, and the same steps run for every instrument, song and difficulty.
   1. read()   puts the part on the bar grid and works out what matters in it: accents, pushes, chord changes, the start,
               peak and end of a phrase. Bars that repeat a riff share one reading, so a riff is charted the same way each time.
   2. thin()   picks the notes for a difficulty. Each level contains every note of the level below. Quiet songs keep nearly
               everything; busy ones are cut to the notes that carry the part, wherever in the bar those fall.
   3. frets    melodies follow the tune up and down the neck; chords get one shape per chord for the whole song, with palm
               mutes on the low finger of that shape; drums keep each limb's own pattern. */
const CHART=(()=>{
 // what gives each house song its feel. dens: busier or sparser than usual; push: weight of off-beat hits; ring: how long a chord (in beats) has
 // to ring to be a chord on Medium; burst: weight of quick runs into a beat (gallops); hard: closest notes allowed on Hard; big: level where long chords get a third finger
 const FEEL={
  s1:{ring:.7},                      // garage rock: chugs under loud open chords
  s2:{ring:.7,push:1.15},            // power pop: the pushed chord before the bar turns
  s3:{dens:1.15,push:1.3,ring:.7},   // slow blues: lazy off-beat stabs and long bends
  s4:{push:1.5,ring:.45},            // dance punk: up-strokes between the kicks
  s5:{ring:.7,big:3,burst:1.2},      // doom: huge chords left to ring
  s6:{dens:1.15,ring:.5},            // street punk: all down-strokes, no rest
  s7:{ring:.9},                      // ballad: picked notes, then wide open chords
  s8:{burst:1.8,hard:.095,ring:.45}, // speed metal: the gallop
  'ost-menu-screen-rock':{ring:.6},'ost-rush-to-victory':{dens:1.1,ring:.45}};
 const DEF={dens:1,push:1,ring:.7,burst:1,big:4,hard:.115};
 //        notes a second before thinning starts, share kept beyond that, closest two notes (seconds)
 const LV=[[1.15,.07,.4],[1.85,.2,.255],[2.9,.5,.115],[4.6,.75,.085],[99,1,.05]];
 const mem=new WeakMap(),memo=(o,k,f)=>{let m=mem.get(o);if(!m)mem.set(o,m={});return m[k]??=f()};
 const mod=(a,n)=>(a%n+n)%n,sum=a=>a.reduce((x,y)=>x+y,0);
 const med=a=>a.length?[...a].sort((x,y)=>x-y)[a.length>>1]:0;

 // which beat starts the bar: 0 for songs with a written grid. For uploads, kicks and crashes fall on it, snares don't, and the bass changes note there
 function bar0(pl){return memo(pl,'b0',()=>{if(!pl.up)return 0;const B=pl.beats,v=[0,0,0,0],at=beatAt(B);for(const e of pl.ev.d){const b=at(e.t),i=Math.round(b);if(Math.abs(b-i)>.14)continue;const q=mod(i,4);if(e.k===4){v[q]+=e.s;v[(q+2)%4]+=e.s*.7}else if(e.k===0){v[(q+3)%4]+=e.s;v[(q+1)%4]+=e.s}else if(e.k===3)v[q]+=e.s*2}
   let pp=null;for(const e of pl.ev.b){const b=at(e.t),i=Math.round(b);if(pp!=null&&Math.abs(e.p-pp)>.8&&Math.abs(b-i)<.14)v[mod(i,4)]+=.6*e.s;pp=e.p}return v.indexOf(Math.max(...v))})}
 const beatAt=B=>{let i=0;return t=>{while(i<B.length-2&&B[i+1]<=t)i++;while(i>0&&B[i]>t)i--;return i+(t-B[i])/(B[i+1]-B[i]||.5)}};

 // how strong each 16th of a bar is on its own
 const MET=[1,.1,.38,.12,.66,.1,.4,.14,.84,.1,.38,.12,.66,.1,.42,.16];

 // rhythm guitar: the house band has its own part; for uploads it's the steady chords that sit on the beat, moving with the bass
 function rhythm(pl){const E=pl.ev;if(E.r?.length)return[...E.r,...E.g.filter(e=>!e.lead)].sort((a,b)=>a.t-b.t);const at=beatAt(pl.beats);let j=0;const out=[];
  for(const e of E.g){while(j<E.b.length-1&&E.b[j+1].t<=e.t+.04)j++;const b=at(e.t),f=b-Math.floor(b),q=Math.min(f,Math.abs(f-.5),1-f);if(q<.13)out.push({...e,p:e.r??E.b[j]?.p??e.p,c:e.s>.3?1:0,s:Math.min(1,e.s+.2)})}return out.length>20?out:E.g}

 function grid(pl,src){const at=beatAt(pl.beats),b0=bar0(pl),out=[];for(const e of src){const b=at(e.t)-b0,s=Math.round(b*4),l=out.at(-1);if(l&&e.t-l.t<.035){if(e.s>l.s)out[out.length-1]={...e,b,sl:s,bar:Math.floor(s/16),q:mod(s,16)};continue}out.push({...e,b,sl:s,bar:Math.floor(s/16),q:mod(s,16)})}return out}
 // bars with (nearly) the same rhythm are one riff: every bar gets the riff's id
 function riffs(E){const B=new Map();for(const e of E){if(!B.has(e.bar))B.set(e.bar,[]);B.get(e.bar).push(e)}const G=[];for(const[,L]of B){const m=new Set(L.map(e=>e.q));let g=G.find(g=>{let n=0;for(const q of m)if(g.m.has(q))n++;return n/(g.m.size+m.size-n)>=.84});if(!g)G.push(g={m,L:[]});g.L.push(L)}return{B,G}}

 // transcribed pitches jump an octave now and then; pick the octave that keeps the line moving like a hand on a neck
 function settle(E){if(E.length<3)return E;const O=[-12,0,12];let c=[1.6,0,1.6];const bk=[];for(let i=1;i<E.length;i++){const n=[],k=[];O.forEach((o,a)=>{let b=1e9,w=0;O.forEach((u,z)=>{const j=Math.abs(E[i].p+o-E[i-1].p-u),v=c[z]+(j>7?(j-7)*.28:0)+(u!==o?.4:0);if(v<b){b=v;w=z}});n[a]=b+(o?1.6:0);k[a]=w});bk.push(k);c=n}
  let s=c.indexOf(Math.min(...c));for(let i=E.length-1;i>=0;i--){E[i].p+=O[s];if(i)s=bk[i-1][s]}return E}

 function read(pl,part){return memo(pl,'r'+part,()=>{const raw=(part==='r'?rhythm(pl):pl.ev[part]).map(e=>({...e,p:Math.round(e.p)})),E=grid(pl,raw),real=!!(pl.up||pl.real),F=feel(pl),spb=60/pl.bpm;if(!E.length)return E;
  if(real&&part!=='r')settle(E);
  if(real&&part!=='b'){ // a listener hears some strums of one chord as chords and others as single notes: a run on one note is all one thing
   for(let i=0;i<E.length;){let j=i+1;while(j<E.length&&mod(E[j].p-E[i].p,12)===0&&E[j].b-E[j-1].b<1.1)j++;if(j-i>2){const c=sum(E.slice(i,j).map(e=>e.c?1:0))/(j-i)>=.4;for(let k=i;k<j;k++)E[k].c=c?1:0}i=j}}
  const S=E.map(e=>e.s).sort((a,b)=>a-b),lo=S[Math.floor(S.length*.1)],hi=S[Math.floor(S.length*.9)],K=part==='b'?new Set(pl.ev.d.filter(e=>e.k===4).map(e=>Math.round((beatAt(pl.beats)(e.t)-bar0(pl))*4))):null,has=new Set(E.map(e=>e.sl)),mix=E.some(e=>e.c)&&E.some(e=>!e.c);
  E.forEach((e,i)=>{const a=E[i-1],n=E[i+1],up=a?e.b-a.b:9,dn=n?n.b-e.b:9,db=Math.min(e.d/spb||0,dn);let m=MET[e.q];
   // a push: nothing lands on the next beat because this note got there early, so it is the beat
   const nb=(Math.floor(e.sl/4)+1)*4;if(e.sl%4&&!has.has(nb)&&nb-e.sl<=2&&dn>.5)m=Math.max(m,MET[mod(nb,16)]*.92*F.push);
   let w=m+.4*clamp((e.s-lo)/(hi-lo||1),0,1)+.22*Math.min(db,2);if(up>=.95)w+=.35;if(dn>=.95)w+=.12;
   // a quick run into beat 2 or 4 is one gesture: Hard keeps all of it before it keeps filler
   e.u=dn<.3&&(up<.3&&e.q%8===3||e.q%8===2)?.3*F.burst:0;
   const mv=a&&a.p!==e.p;
   if(part==='b'){if(mv)w+=.3;if(K.has(e.sl))w+=.2;if(a&&Math.abs(e.p-a.p)>=7)w+=.1}
   else if(e.c||e.m){if(mix&&e.c)w+=.45;if(mv)w+=.3}
   else{if(mv)w+=.12;if(a&&n&&(e.p-a.p)*(n.p-e.p)<0)w+=.2;if(dn>=.95)w+=.2}
   e.w=w;e.up=up;e.dn=dn;e.db=db});
  const R=riffs(E);R.G.forEach((g,id)=>{const by={};for(const L of g.L)for(const e of L)(by[e.q]??=[]).push(e.w);for(const L of g.L)for(const e of L){e.w=.15*e.w+.85*sum(by[e.q])/by[e.q].length;e.rf=id}});
  return E})}
 const feel=pl=>({...DEF,...FEEL[pl.id]});

 // keep the strongest notes that fit; `list` is the level below, which always stays
 function sift(E,list,gap,room,W=e=>e.w){const keep=[...list];const has=new Set(keep);for(const e of[...E].sort((a,b)=>W(b)-W(a)||a.t-b.t)){if(has.has(e)||room&&!(room.get(e.bar)>0))continue;let a=0,b=keep.length;while(a<b){const m=a+b>>1;keep[m].t<e.t?a=m+1:b=m}if(keep[a]&&keep[a].t-e.t<gap||a&&e.t-keep[a-1].t<gap)continue;keep.splice(a,0,e);if(room)room.set(e.bar,room.get(e.bar)-1)}return keep}
 function thin(pl,part,df){return memo(pl,'t'+part+df,()=>{const E=read(pl,part),F=feel(pl),bs=240/pl.bpm;if(df>3)return sift(E,thin(pl,part,3),LV[4][2]);
  const[r0,sh,g0]=LV[df],r=r0*F.dens,base=df?thin(pl,part,df-1):[],C=new Map(),room=new Map(),even=new Set(),gone=new Set(),gap=df===2?F.hard:g0;for(const e of E){if(!C.has(e.bar))C.set(e.bar,[]);C.get(e.bar).push(e)}
  for(const[k,L]of C){const n=L.length/bs;const x=(n<=r?n:r+(n-r)*sh)*bs;let q=Math.round(x);
   // an even pulse stays an even pulse: halve it rather than leave a hole in it. Hard may keep three of every four (down, down-down)
   const st=L.length>3&&L[1].sl-L[0].sl,ev=st&&L.every((e,i)=>!i||e.sl-L[i-1].sl===st&&!!e.c===!!L[0].c);if(ev)for(const e of L)even.add(e);
   if(ev&&q<L.length){if(df===2&&st<4&&q>L.length*.6&&q<L.length*.84){for(const e of L)if(mod(e.sl/st,4)===1)even.delete(e),gone.add(e);q=L.length-L.filter(e=>gone.has(e)).length}else{let z=L.length;while(z>x*(df?1.25:1.5))z/=2;q=Math.round(z)}}
   room.set(k,q)}
  for(const e of base)room.set(e.bar,(room.get(e.bar)||0)-1);return sift(E.filter(e=>!gone.has(e)||base.includes(e)),base,gap,room,e=>even.has(e)?MET[e.q]:e.w+(df>1?e.u:0))})}

 // --- chords: every chord of the song has its own shape
 const SH5=[[[0,1],0],[[1,2],1],[[2,3],2],[[3,4],3],[[2,4],4],[[0,2],0],[[1,3],1]],SH4=[[[0,1],0],[[1,2],1],[[2,3],2],[[1,3],3],[[0,2],0]],SH6=[[[0,3],0],[[1,4],1],[[2,5],2],[[3,4],3],[[4,5],4]],
  NECK=[0,3,1,4,2,5]; // six frets from the headstock down: black 1, white 1, black 2, white 2, black 3, white 3.
 const spot=(l,six)=>six?[0,2,4,1,3,5][l]:l;
 const BIG5={'0,1':[0,1,2],'1,2':[1,2,3],'2,3':[0,2,3],'3,4':[1,3,4],'2,4':[2,3,4],'0,2':[0,2,4],'1,3':[0,1,3]},BIG6={'0,3':[0,1,3],'1,4':[1,2,4],'2,5':[1,2,5],'3,4':[3,4,5],'4,5':[1,4,5]};
 // give n things ordered low to high a place among L so that changes between them are felt: moves[i][j] = how often i goes to j
 function place(n,L,mv,back){if(n<=1)return[0];const cap=n>6?6:n,cur=[],T=[];let best=1e9,out=null;for(let i=0;i<cap;i++)for(let j=0;j<cap;j++)if(mv[i]?.[j]&&i!==j)T.push([i,j,mv[i][j]]);const tot=sum(T.map(t=>t[2]))||1;
  const go=i=>{if(i===cap){let c=0;for(const[a,b,k]of T){const d=cur[b]-cur[a];c+=k*(d===0?3:Math.sign(d)!==Math.sign(b-a)?back:0)}c/=tot;for(let k=0;k<cap;k++)c+=.12*Math.abs(cur[k]-k*Math.min(L-1,cap*1.0-1)/(cap-1));if(c<best){best=c;out=[...cur]}return}for(let l=0;l<L;l++){cur[i]=l;go(i+1)}};go(0);while(out.length<n)out.push(out.at(-1));return out}
 function chords(pl,part,E,L,six){return memo(pl,'c'+part+L+six,()=>{const C=new Map(),X=E.filter(isCh(part,pl));for(const e of X){const k=mod(e.p,12);if(!C.has(k))C.set(k,{k,n:0,p:[]});const o=C.get(k);o.n++;o.p.push(e.p)}
  const lim=six&&L>3?5:L>4?7:5;let A=[...C.values()].sort((a,b)=>b.n-a.n);const main=A.slice(0,lim).filter((o,i)=>i<2||o.n>=X.length*.025);for(const o of A)o.m=med(o.p);main.sort((a,b)=>a.m-b.m);
  // rare chords borrow the shape of the nearest one
  const ix=new Map();for(const o of A){let b=0;main.forEach((q,i)=>{if(Math.abs(q.m-o.m)<Math.abs(main[b].m-o.m))b=i});ix.set(o.k,main.includes(o)?main.indexOf(o):b)}
  const mv=[];let p=-1;for(const e of X){const i=ix.get(mod(e.p,12));if(p>=0&&p!==i)(mv[p]??=[])[i]=(mv[p][i]||0)+1;p=i}
  const n=main.length,LD=six?SH6:L>4?SH5:SH4,pick=LD.slice(0,n).sort((a,b)=>spot(a[1],six)-spot(b[1],six)||a[0][1]-b[0][1]);
  return{ix,shape:main.map((_,i)=>pick[Math.min(i,pick.length-1)]),lone:L<4||!six&&n>LD.length-1||L===3?place(n,L,mv,part==='g'?3.6:1.3):null}})}
 const isCh=(part,pl)=>part==='r'?()=>true:part==='b'?()=>false:e=>!e.lead&&(e.c||e.m||pl.up);

 // --- melodies: a hand following the tune. Up goes up, down goes down, bigger jumps reach further, a held note stays put.
 //     Low notes live by the headstock (fret 1) and high notes by the body, on the lead most of all
 function tune(pl,part,all,N,L,six){if(!N.length)return[];const H=memo(pl,'h'+part,()=>{const c={};for(const e of all)c[e.p]=(c[e.p]||0)+1;const T=all.length,P=Object.keys(c).map(Number).sort((a,b)=>a-b).filter(p=>c[p]>=T*.012),lo=P[0],hi=P.at(-1);return p=>{if(P.length<2||hi===lo)return .3;const q=clamp(p,lo,hi);let i=0;while(i<P.length-1&&P[i+1]<=q)i++;return .5*(q-lo)/(hi-lo)+.5*i/(P.length-1)}});
  const want=d=>d<3?1:d<6?1.7:d<10?2.4:d<13?3.2:4,hw=part==='b'?2:.95;let c=null;const bk=[];
  N.forEach((e,i)=>{const h=H(e.p)*(L-1),n=[],k=[],a=N[i-1],d=a?e.p-a.p:0,z=a?(e.b-a.b>1.6?.45:1):0,quick=a&&e.t-a.t<.2;for(let f=0;f<L;f++){let b=1e9,w=0;if(!c)b=0;else for(let g=0;g<L;g++){const s=f-g;let v=d===0?(s?4:0):s===0?3.2:Math.sign(s)!==Math.sign(d)?3.6+Math.abs(s)*.2:.55*Math.abs(Math.abs(s)-Math.min(L-1,want(Math.abs(d))));v*=z;if(six&&L>3&&f!==g){const a=NECK[f],b=NECK[g];if((a>2)!==(b>2))v+=quick?(a%3===b%3?2.4:2):.12}v+=c[g];if(v<b){b=v;w=g}}n[f]=b+hw*(part==='g'&&quick?.4:1)*Math.abs(f-h);k[f]=w}bk.push(k);c=n});
  let s=c.indexOf(Math.min(...c));const out=[];for(let i=N.length-1;i>=0;i--){out[i]=six&&L>3?NECK[s]:s;s=bk[i][s]}return out}

 function strings(pl,part,df,six){const all=read(pl,part),N=thin(pl,part,df),L=six?(df<1?3:6):[3,4,5,5,5][df],F=feel(pl),spb=60/pl.bpm,ch=isCh(part,pl),out=[];
  const T=N.filter(e=>!ch(e)),fr=tune(pl,part,all.filter(e=>!ch(e)),T,L,six),K=N.some(ch)?chords(pl,part,all,L,six):null;let ti=0;
  N.forEach((e,i)=>{let l,pk=0;const long=e.db>=F.ring,a=N[i-1],nx=N[i+1];
   if(ch(e)){pk=1;const j=K.ix.get(mod(e.p,12)),[S,lo]=K.shape[j];
    // Medium: chords that ring. Hard: every accent, with single notes between fast strums. Expert and HERO: as played
    const full=df>2?e.c:df===2?e.c&&(long||e.q%4===0||e.up>.6||i&&!a.c||F.big<4&&e.db>.4):df===1&&e.c&&long;
    if(full){l=df>=F.big&&e.db>=.9||df===4&&e.q===0?(six?BIG6:BIG5)[S.join()]:S}else l=[K.lone?K.lone[j]:lo]}
   // HERO also doubles held melody notes and the bass's long downbeats
   else{const f=fr[ti++];l=[f];if(part==='b')pk=e.up>.27?1:0;if(df===4&&!e.c&&e.db>=.9&&(part==='g'||e.q===0)){if(six)l=[f%3,f%3+3];else l=[f,f<L-1?f+1:f-1]}
    if(e.c&&df>1&&(df>2||long||e.q%4===0)){if(six)l=[f%3,f%3+3];else{const o=f<L-1?f+1:f-1;l=[f,o]}}}
   const end=nx?nx.t:pl.dur;let d=Math.min(e.d||0,end-e.t-spb*.22);if(d<Math.max(spb*.55,.24)||e.m)d=0;
   out.push({t:e.t,l:[...l].sort((x,y)=>x-y),d,b:e.b,pk})});return out}

 // --- drums: kick, snare, hats, toms and crashes are thinned one by one, so the groove survives
 //         kick                    snare                   hats                    toms                    crash
 const DG={4:[.42,.3,.2,.1,0],0:[.34,.3,.15,.105,0],1:[9,.34,.19,.13,0],2:[.42,.3,.18,.105,0],3:[.3,.2,.1,0,0]};
 function voices(pl){return memo(pl,'dv',()=>{const V={};for(const k of[4,0,1,2,3]){const E=grid(pl,pl.ev.d.filter(e=>e.k===k)),has=new Set(E.map(e=>e.sl)),F=feel(pl);E.forEach((e,i)=>{let m=MET[e.q];if(k===0)m=.5+(e.q===4||e.q===12?.6:e.q===8?.5:0)+m*.3;const nb=(Math.floor(e.sl/4)+1)*4;if(e.sl%4&&!has.has(nb)&&nb-e.sl<=2)m=Math.max(m,.62*F.push);e.w=m+.45*e.s+(E[i-1]&&e.b-E[i-1].b<.95?0:.2)});
   for(const g of riffs(E).G){const by={};for(const L of g.L)for(const e of L)(by[e.q]??=[]).push(e.w);for(const L of g.L)for(const e of L)e.w=.15*e.w+.85*sum(by[e.q])/by[e.q].length}V[k]=E}return V})}
 function limb(pl,k,df){return memo(pl,'dl'+k+df,()=>sift(voices(pl)[k],df?limb(pl,k,df-1):[],DG[k][df]))}
 function kit(pl,df){return memo(pl,'dk'+df,()=>{const by=new Map(),low=df?kit(pl,df-1):null;
  for(const k of[4,0,1,2,3]){if(k===1&&df===0)continue;for(const e of limb(pl,k,df)){const key=e.sl;let o=by.get(key);if(!o)by.set(key,o={t:e.t,b:e.b,sl:e.sl,bar:e.bar,q:e.q,ks:[],w:0});o.ks.push(k);o.w=Math.max(o.w,e.w+(k===0?.35:k===3?.9:k===4?.15:0))}}
  let N=[...by.values()].sort((a,b)=>a.t-b.t);
  if(df===0){ // Easy: one hit at a time, the kick and snare pattern of the song. Hats only step in where nothing else plays
   for(const o of N)o.ks=[[3,0,2,4].find(k=>o.ks.includes(k))];N=sift(N,[],.34);
   const H=voices(pl)[1].filter(e=>e.q%4===0);for(const e of H){let i=0;while(i<N.length&&N[i].t<e.t)i++;if((!N[i]||N[i].b-e.b>=.95)&&(!i||e.b-N[i-1].b>=.95))N.splice(i,0,{t:e.t,b:e.b,sl:e.sl,bar:e.bar,q:e.q,ks:[1],w:e.w})}return N}
  // the level below always stays, hit for hit
  for(const o of low){let q=N.find(n=>n.sl===o.sl);if(!q){q={...o,ks:[...o.ks]};N.push(q)}else for(const k of o.ks)if(!q.ks.includes(k))q.ks.push(k);q.w+=5}
  const mx=[1,2,2,3,4][df];for(const o of N){const p=low.find(n=>n.sl===o.sl)?.ks||[];o.ks=[...p,...[3,0,4,2,1].filter(k=>o.ks.includes(k)&&!p.includes(k))].slice(0,mx);if(o.ks.includes(3)&&o.ks.includes(1))o.ks=o.ks.filter(k=>k!==1||p.includes(1))}
  // and a ceiling on hits a bar, where hats give way first
  const bs=240/pl.bpm,room=new Map();for(const o of N)room.set(o.bar,Math.round([0,3.5,5.1,99,99][df]*bs));return sift(N.sort((a,b)=>a.t-b.t),[],[0,.17,.11,.08,.03][df],room)})}
 function drums(pl,df){return kit(pl,df).map(e=>({t:e.t,l:[...e.ks].sort(),d:0,b:e.b}))}

 function make(pl,part,df,six){const out=part==='d'?drums(pl,df):strings(pl,part,df,six);
  let last=-1,ph=null;for(const n of out){n.hit=0;n.st=0;const k=Math.floor(n.b/32),i=n.b-k*32;if(i>=14&&i<22){if(k!==last){last=k;ph={n:0,h:0,dead:false}}n.v=ph;ph.n++}}return out}
 return{make,rhythm,read,bar0}})();
const chart=CHART.make,rhythm=CHART.rhythm;
