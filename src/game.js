/* ---------- the line-up: who plays what, on what ---------- */
const FRET=p=>p==='g'||p==='r'||p==='b',KBN={kb1:'Keyboard',kb2:'Keyboard, second keys'};
function crewOf(T){if(!T.crew){T.crew=[{part:T.part||'g',diff:T.diff??1}];for(const p of['g','b','d','v'])if(T.crew.length<4&&p!==T.crew[0].part)T.crew.push({part:p,diff:Math.min(1,T.crew[0].diff)});T.n=1}return T.crew}
const line=T=>crewOf(T).slice(0,T.n).map(c=>({...c,lay:T.n>1&&c.lay||S.set.lay}));
const crewTxt=c=>c.length>1?c.map(x=>`${PART[x.part]} (${DIFF[x.diff]})`).join(', '):`${PART[c[0].part]}, ${DIFF[c[0].diff]}`;
const crewKey=c=>c.length>1?'|'+c.map(x=>x.part+x.diff).sort().join(''):c[0].part+c[0].diff+(FRET(c[0].part)&&S.set.lay==='six'?'x':'');
function assign(crew){const free=['kb1','kb2',...ctls.map(c=>c.key)],ty=k=>ctls.find(c=>c.key===k)?.type,out=crew.map(c=>c.part==='v'?'mic':null),take=(i,k)=>{out[i]=k;free.splice(free.indexOf(k),1)};
 if(crew.length>1)crew.forEach((c,i)=>{if(!out[i]&&free.includes(c.dev))take(i,c.dev)});
 crew.forEach((c,i)=>{if(out[i])return;const ok=c.part==='d'?['drums']:['six','five'],k=free.find(k=>ok.includes(ty(k)));if(k)take(i,k)});
 crew.forEach((c,i)=>{if(out[i])return;const k=(crew.length>1&&free.find(k=>ty(k)==='pad'))||free.find(k=>k==='kb1')||free.find(k=>k==='kb2')||free[0];if(k)take(i,k)});return out}
const devName=k=>k==='mic'?'Microphone':KBN[k]||ctls.find(c=>c.key===k)?.name||'Nothing connected';
const crews=new Set();
function lineup(el,T,cb){crewOf(T);el.className='crew';crews.add(el);const draw=()=>{const C=crewOf(T),L=C.slice(0,T.n),as=assign(L),multi=T.n>1,id=el.id,op=(a,v)=>a.map(([k,n])=>`<option value="${esc(k)}"${String(k)===String(v)?' selected':''}>${esc(n)}</option>`).join('');
  el.innerHTML=`<div class="cnt" role="group" aria-label="Players"><span>Players</span>${[1,2,3,4].map(n=>`<button data-n="${n}" aria-pressed="${T.n===n}" class="${T.n===n?'on':''}">${n}</button>`).join('')}</div>`+L.map((c,i)=>`<div class="mem" style="--pc:${PC[i]}">${multi?`<b>Player ${i+1}</b>`:''}<label>Instrument<select id="${id}p${i}" data-i="${i}" data-f="part">${op(Object.entries(PART),c.part)}</select></label><label>Difficulty<select id="${id}d${i}" data-i="${i}" data-f="diff">${op(DIFF.map((d,j)=>[j,d]),c.diff)}</select></label>${multi?c.part==='v'?'<label>Plays with<select disabled><option>Microphone</option></select></label>':`<label>Plays with<select id="${id}c${i}" data-i="${i}" data-f="dev">${op([['auto','Auto: '+devName(as[i])],...Object.entries(KBN),...ctls.map(x=>[x.key,x.name])],c.dev||'auto')}</select></label>`:''}${multi&&FRET(c.part)?`<label>Layout<select id="${id}l${i}" data-i="${i}" data-f="lay">${op([['five','Five lanes'],['six','Six frets']],c.lay||S.set.lay)}</select></label>`:''}</div>`).join('')+(L.some(c=>c.part==='v')&&micGone()?`<p class="warn">${NOMIC}</p>`:'')};
 el.draw=draw;draw();
 el.onclick=e=>{const n=e.target.dataset?.n;if(n){T.n=+n;save();draw();el.querySelector(`[data-n="${n}"]`).focus();cb?.()}};
 el.onchange=e=>{const{i,f}=e.target.dataset,C=crewOf(T),c=C[i];if(!c)return;const id=e.target.id,v=e.target.value;if(f==='part'){const o=C.find(x=>x!==c&&x.part===v);if(o)o.part=c.part;c.part=v}else if(f==='dev'){for(const x of C)if(x!==c&&x.dev===v)x.dev='auto';c.dev=v}else c[f]=f==='diff'?+v:v;T.part=C[0].part;T.diff=C[0].diff;save();draw();$(id)?.focus();cb?.()}}
const crewsDraw=()=>{for(const e of crews)if(e.isConnected)e.draw();else crews.delete(e)};

/* ---------- game ---------- */
let G=null,raf=0;const LEAD=3,PC=['#ff8a4c','#57d0ff','#ffd24a','#e58bff'];
async function start(o){ // {song,crew:[{part,diff,dev,lay}],rate,nofail,bot,venue,title,done(result),quit()}
 audio();for(const s of document.querySelectorAll('main'))s.hidden=true;$('play').hidden=false;$('load').hidden=false;$('paused').hidden=true;$('loadT').textContent=info(o.song)?.t||'Song';$('loadP').textContent='Getting the song ready.';
 const token=G={o,loading:true},mute=o.crew.some(c=>c.part==='v')&&!hasLy(o.song),stop=m=>{if(G!==token)return;clearInterval(tipI);G=null;$('play').hidden=true;o.quit();toast(m)};
 // no lyrics: singers sit the song out and the microphone is never opened
 if(mute){const c=o.crew.filter(c=>c.part!=='v');if(!c.length)return stop(NOLY);o.crew=c}
 const crew=o.crew,sings=crew.some(c=>c.part==='v');if(!sings||o.bot)micOff();X3?.retry();sfxPrep();await nap();let sg;
 const say=t=>$('loadP').textContent=t;
 try{if(sings&&!o.bot){say('Checking the microphone');await micOn()}const s_=VEN[o.venue]?.kind===4&&x3()&&X3.site(FEST.pick(o));sg=await loadSong(o.song,say,sings);await s_}catch(e){return stop(e.message||"That file couldn't be played.")}
 if(G!==token)return;
 if(mute)toast('No lyrics in this song, so the microphone stays off and vocals sit this one out.');
 const gear=o.gear||{},devs=assign(crew),P=[];
 for(let i=0;i<crew.length;i++){const c=crew[i],v=c.part==='v',ct=ctls.find(x=>x.key===devs[i]);if(!devs[i]&&!o.bot)return stop(`Player ${i+1} has nothing to play with. Connect another controller in Controls and sync.`);
  const six=FRET(c.part)&&c.lay==='six'&&ct?.type!=='five';let notes=v?chartV(sg.plan,c.diff):chart(sg.plan,c.part,c.diff,six);
  if(FRET(c.part)&&!v)hopos(notes,sg.plan.bpm||120,c.diff);
  if(o.practice)notes=slice(notes,o.practice);
  if(!notes.length)return stop(o.practice?`${PART[c.part]} has no notes in that stretch. Pick a longer one or another instrument.`:v?'No singing was found in that song. Try another one.':`No playable ${PART[c.part].toLowerCase()} notes were found. Try another instrument or song.`);
  P.push({i,part:c.part,diff:c.diff,vox:v,six,notes,dev:devs[i],strum:FRET(c.part)&&(ct?ct.type!=='pad'&&ct.type!=='drums':S.set.mode==='strum'&&!TOUCH),auto:v||ct?.kind==='midi',L:v?1:c.part==='d'?5:six?6:[3,4,5,5,5][c.diff],pend:0,idx:0,score:0,streak:0,max:0,hits:0,tot:notes.reduce((a,n)=>a+n.l.length,0),crowd:o.crowd0||.6,volt:0,on:false,out:false,fires:0,held:[0,0,0,0,0,0],fx:[],flash:[0,0,0,0,0,0],dt:0,dtn:0,win:.095+(gear.pick?.012:0),msg:'',msgT:-9999,m:null})}
 for(const p of P)if(p.part==='d')p.fills=fillsOf(o.song,o.practice);
 G={o,P,plan:sg.plan,rate:o.rate||1,gear,src:[],bi:0,ended:false,venue:o.venue??0,crowd:.6,shift:12*Math.log2(o.rate||1),pr:o.practice?{...o.practice,pass:0,log:[]}:null};
 const ins=P.filter(p=>!p.vox);G.ins=ins;G.vx=P.find(p=>p.vox)||null;G.all=ins.length===1&&(P.length===1||!crew[ins[0].i].dev||crew[ins[0].i].dev==='auto')?ins[0]:null;
 // practice starts a couple of seconds before the stretch so the count-in is the song itself
 const top=()=>G.pr?Math.max(0,G.pr.a-2*G.rate):0;
 // lead: seconds of song before the sound starts; from: where in the song it starts; w: how long the audio clock gets to line up
 const launch=(lead,from=top(),w=.6)=>{const st=ac.currentTime+w+lead/G.rate;G.t0=st-from/G.rate;G.src=[];G.bi=0;
  const play=(b,to)=>{const s=ac.createBufferSource(),v=ac.createGain();s.buffer=b;s.playbackRate.value=G.rate;v.gain.setValueAtTime(from>top()?0:1,st);v.gain.linearRampToValueAtTime(1,st+.35);s.connect(v).connect(to);s.start(st,from);G.src.push(s);return s};
  if(sg.stems){for(const k in sg.stems){if(k==='v'&&(!G.vx||S.set.guide===false))continue;const p=P.find(p=>p.part===k&&!p.vox);if(p&&!p.duck){p.duck=ac.createGain();p.duck.connect(master)}const s=play(sg.stems[k],p?p.duck:master);if(p)p.stem=s}}
  else{if(!G.mixTo){let to=master;for(const p of ins){const F={g:[900,.6],r:[500,.7],b:[110,.8],d:[3200,.5]}[p.part],q=p.eq=ac.createBiquadFilter();q.type='peaking';q.frequency.value=F[0];q.Q.value=F[1];q.connect(to);to=q}G.mixTo=to}play(sg.mix,G.mixTo)}};
 box_=null;G.launch=launch;G.top=top;launch(G.pr?1:LEAD);grip();
 $('load').hidden=true;bg(G.venue);cancelAnimationFrame(raf);raf=requestAnimationFrame(frame);if(!o.bot&&(away||document.hidden))pause()}
let lc=0,lp=0;
function now(){const c=ac.currentTime,p=performance.now();if(c!==lc){lc=c;lp=p}const x=ac.state==='running'?Math.min(.03,(p-lp)/1e3):0;return(c+x-G.t0-(ac.outputLatency||0)-S.set.off/1e3)*G.rate}
// hammer-ons and pull-offs: a single note on a different fret, close behind the note before it (a third of a beat or less), can be played by fretting alone while the streak is alive. Easy has none
function hopos(N,bpm,df){if(df<1)return;const gap=60/bpm/3+.012;for(let i=1;i<N.length;i++){const a=N[i-1],b=N[i];if(!b.pk&&b.l.length===1&&b.t-a.t<=gap&&b.t-a.t>.02&&!(a.l.length===1&&a.l[0]===b.l[0])&&!a.l.includes(b.l[0]))b.hp=1}}
function tryHopo(p){if(!p.strum||p.out||p.vox||!live()||counting())return false;const t=now(),w=p.win*G.rate,h=[0,1,2,3,4,5].filter(i=>p.held[i]);if(!h.length)return false;for(let i=p.idx;i<p.notes.length;i++){const n=p.notes[i];if(n.t>t+w)break;if(n.st||n.t<t-w)continue;if(!n.hp)return false;const pr=p.notes[i-1];if(!pr||pr.st!==1||!p.streak)return false;if(fits(p,n,h)){for(const l of n.l)good(p,n,l,t-n.t);p.hoT=performance.now();return true}return false}return false}
const mult=p=>Math.min(4,1+Math.floor(p.streak/10))*(p.on?2:1);
function mute(p,bad){if(p.duck)p.duck.gain.setTargetAtTime(bad?.08:1,ac.currentTime,.012);else if(p.eq)p.eq.gain.setTargetAtTime(bad?-16:0,ac.currentTime,.015)}
function shout(p,t){p.msg=t;p.msgT=performance.now()}
function good(p,n,l,dt){if(n.act&&!p.on){n.act=0;fire(p)}n.hit|=1<<l;p.hits++;p.streak++;p.max=Math.max(p.max,p.streak);p.score+=50*mult(p);p.crowd=Math.min(1,p.crowd+(p.on?.022:.011)*(p.vox?1.7:1));p.fx.push({l,t:performance.now()});p.dt+=dt;p.dtn++;if(!p.vox)(p.tm||=[]).push(dt*1e3/G.rate);mute(p,false);
 if(p.streak%50===0)shout(p,p.streak+' in a row');
 if(n.l.every(k=>n.hit>>k&1)){n.st=1;if(n.d&&!p.vox){n.ho=true;n.sc=n.t}if(n.v&&!n.v.dead&&++n.v.h===n.v.n)bank(p)}}
// a whole phrase hit: put its Voltage in the meter
function bank(p){const v0=p.volt;p.volt=Math.min(1,p.volt+.25*(G.gear.pedal?1.25:1));shout(p,p.volt>=.5?'Voltage ready':'Voltage banked');FX(v0<.5&&p.volt>=.5&&!p.on?'ready':'phrase',p)}
function bad(p,k=1){if(p.streak>=20){shout(p,'Streak lost');FX('lost',p)}p.streak=0;p.crowd-=[.012,.015,.019,.023,.027][p.diff]*k*(G.gear.amp?.75:1);mute(p,true)}
function ghost(p){FX(p.part==='d'?'missD':'ghost',p);bad(p,.6)}
function hitLane(p,l){if(counting())return;const t=now(),w=p.win*G.rate;let b=null;for(let i=p.idx;i<p.notes.length;i++){const n=p.notes[i];if(n.t>t+w)break;if(n.st||!n.l.includes(l)||n.hit>>l&1||n.t<t-w)continue;if(!b||Math.abs(n.t-t)<Math.abs(b.t-t))b=n}
 if(b)good(p,b,l,t-b.t);else if(p.fw&&t>p.fw.a-.1&&t<p.fw.b-.06)FX('fill',p);else{const nx=p.notes[p.idx];if(nx&&t>nx.t-3)ghost(p)}}
const fits=(p,n,h)=>n.l.length>1?h.join()===n.l.join():p.six?h.includes(n.l[0])&&h.every(x=>x===n.l[0]||x%3<n.l[0]%3):h.at(-1)===n.l[0];
function tryStrum(p,early){const t=now(),w=p.win*G.rate,h=[0,1,2,3,4,5].filter(i=>p.held[i]);for(let i=p.idx;i<p.notes.length;i++){const n=p.notes[i];if(n.t>t+(early??w))break;if(n.st||n.t<t-w)continue;
  if(fits(p,n,h)){for(const l of n.l)good(p,n,l,t-n.t);return true}}return false}
function missStrum(p){p.pend=0;const nx=p.notes[p.idx];if(nx&&now()>nx.t-3)ghost(p)}
function strum(p){if(p.out||p.vox||counting())return;if(performance.now()-(p.hoT||0)<90){tryStrum(p,.045*G.rate);return} // a strum just after a hammer-on is part of it, unless another note is due right now
 if(p.pend)missStrum(p);if(!tryStrum(p))p.pend=performance.now()} // a fret landing just after the strum still counts
function fire(p){if(!p||p.out||p.volt<.5||p.on)return;p.on=true;p.fires++;shout(p,'Voltage!');FX('voltage',p);for(const q of G.P)if(q.out){q.out=false;q.crowd=.5;q.held=[0,0,0,0,0,0];mute(q,false);shout(q,'Back in!');FX('back',q)}}
function press(p,l){if(p.vox||p.out||l>=p.L||p.held[l])return;p.held[l]=1;p.flash[l]=performance.now();if(!p.strum)hitLane(p,l);else if(p.pend&&!counting()&&tryStrum(p))p.pend=0;else tryHopo(p)}
function lift(p,l){if(!p.held[l])return;p.held[l]=0;tryHopo(p)} // pull-offs
const who=k=>G.all||G.P.find(p=>p.dev===k);
function stepVox(p,t,dt){const N=p.notes,est=N[0].w?0:1,th=[.3,.38,.46,.55,.65][p.diff]*(est?.8:1),tol=[2.6,2.1,1.6,1.2,.9][p.diff]+est*.6,G8=.09,bot=G.o.bot;let tm=t;
 if(!bot){p.m=listen();tm=t-(mic?.lat||0)*G.rate}
 const cr=N.find((n,i)=>i>=p.idx&&!n.st&&n.t+n.d>=tm)||N.at(-1);p.cur=cr;
 // a shout between lines fires Voltage (loud for about a sixth of a second, outside a sung note)
 if(!bot&&mic&&p.volt>=.5&&!p.on&&!p.out){p.sh=mic.lvl>Math.max(.18,S.set.gate*12)?(p.sh||0)+dt:0;if(p.sh>.16&&!(tm>=cr.t-.15&&tm<=cr.t+cr.d)){p.sh=0;fire(p)}}
 if(bot)p.m=tm>=cr.t&&tm<=cr.t+cr.d?cr.p+G.shift:null;
 if(p.m!=null&&!p.out)for(let i=p.idx;i<N.length&&N[i].t-G8<=tm;i++){const n=N[i],q=((p.m-G.shift-n.p)%12+18)%12-6;if(!n.st&&tm<=n.t+n.d+G8&&Math.abs(q)<=tol){n.c=Math.min(n.d,n.c+dt);p.ok=performance.now()}}
 while(p.idx<N.length&&N[p.idx].t+N[p.idx].d+G8<tm){const n=N[p.idx++];if(p.out){n.st=2;if(n.v)n.v.dead=true}else if(n.c>=th*n.d){good(p,n,0,0);p.score+=50*mult(p)*n.c/(60/G.plan.bpm)}else{n.st=2;if(n.v)n.v.dead=true;bad(p,1.2)}}}
function stepIns(p,t){const w=p.win*G.rate,N=p.notes;if(p.fills&&!G.o.bot)fillTick(p,t);if(p.pend&&performance.now()-p.pend>60)missStrum(p);
 if(G.o.bot){for(let i=p.idx;i<N.length&&N[i].t<=t;i++){const n=N[i];if(!n.st)for(const l of n.l)if(!(n.hit>>l&1)){good(p,n,l,t-n.t);p.flash[l]=performance.now()}}fire(p)}
 while(p.idx<N.length&&(N[p.idx].st||N[p.idx].t<t-w)){const n=N[p.idx++];if(!n.st){n.st=2;if(n.v)n.v.dead=true;if(!p.out){FX(p.part==='d'?'missD':'miss',p);bad(p,n.l.filter(l=>!(n.hit>>l&1)).length>1?1.4:1)}}}
 const mv=Math.min(1,(p.whm||0)*6);p.whm=0;let bend=0;
 for(let i=Math.max(0,p.idx-12);i<Math.min(N.length,p.idx+4);i++){const n=N[i];if(!n.ho)continue;const e=Math.min(t,n.t+n.d),h=G.o.bot||!p.out&&n.l.every(l=>p.held[l]);if(h&&!G.o.bot){bend=Math.max(bend,p.wham||0);if(mv&&(n.v&&!n.v.dead||p.on)){const dt=Math.max(0,e-n.sc)/G.rate;p.volt=Math.min(1,p.volt+dt*(p.on?.05:.09)*mv)}}if(e>n.sc){p.score+=50*(e-n.sc)/(60/G.plan.bpm)*n.l.length*mult(p);n.sc=e}if(!h||t>=n.t+n.d){n.ho=false;if(!h&&t<n.t+n.d-.25)mute(p,true)}}
 if(p.stem&&(bend||p.bent)){p.stem.detune.setTargetAtTime(-bend*90,ac.currentTime,.03);p.bent=bend>0}}
function step(t){const dt=Math.max(0,Math.min(.25,t-(G.pt??t)));G.pt=t;const P=G.P,down=P.filter(p=>p.out).length;
 for(const p of P){if(p.vox)stepVox(p,t,dt);else stepIns(p,t);if((p.auto||G.o.bot)&&(p.volt>=.98||down&&p.volt>=.5))fire(p);
  if(p.on){p.volt-=dt/G.rate/16;if(p.volt<=0){p.volt=0;p.on=false}}
  if(down&&!p.out)p.crowd-=dt/G.rate*.012*down; // a missing bandmate slowly loses the room
  if(p.crowd<=0){p.crowd=0;if(!p.out&&!G.o.nofail&&!G.o.bot){p.out=true;p.on=false;p.streak=0;mute(p,true);FX('out',p);if(P.length>1)shout(p,'Knocked out')}}}
 G.crowd=P.reduce((a,p)=>a+p.crowd,0)/P.length;if(P.every(p=>p.out))return finish(true);
 if(G.pr){if(t>G.pr.b+.6&&P.every(p=>p.vox||p.idx>=p.notes.length))G.pr.loop?again():finish(false);return}
 const end=Math.max(...P.map(p=>p.notes.at(-1).t+p.notes.at(-1).d));if(t>G.plan.dur+.3||P.every(p=>p.idx>=p.notes.length)&&t>Math.max(end,G.plan.dur-12)+1.5)finish(false)}
// practice: keep the notes of one stretch, with Voltage phrases counted inside it
function slice(N,pr){const out=N.filter(n=>n.t>=pr.a-.01&&n.t<pr.b-.01);for(const n of out)if(n.v)n.v.n=0;for(const n of out)if(n.v)n.v.n++;return out}
// one pass done: show how it went, speed up a notch after a clean-enough pass, and go again
function again(){const g=G,pr=g.pr,ps=g.P.map(p=>p.hits/p.tot),acc=ps.reduce((a,b)=>a+b,0)/ps.length;pr.pass++;pr.log.push({acc,rate:g.rate});stopAudio();
 let msg=`Pass ${pr.pass}: ${Math.floor(acc*100)}%`;if(pr.ramp&&acc>=.9&&g.rate<1){g.rate=Math.min(1,Math.round((g.rate+.05)*100)/100);g.shift=12*Math.log2(g.rate);msg+=` · up to ${Math.round(g.rate*100)}%`}
 for(const p of g.P){p.fw=null;for(const f of p.fills||[])f.done=0;for(const n of p.notes){n.st=0;n.hit=0;n.c=0;n.ho=false;n.act=0;if(n.v){n.v.h=n.v.n=0;n.v.dead=false}}for(const n of p.notes)if(n.v)n.v.n++;Object.assign(p,{tot:p.notes.reduce((a,n)=>a+n.l.length,0),idx:0,pend:0,hits:0,dt:0,dtn:0,score:0,streak:0,crowd:Math.max(p.crowd,.6),out:false,tm:[]});mute(p,false);shout(p,msg)}
 g.pt=g.cd=null;g.launch(1.2);grip()}
// drum fills: with Voltage ready, the last bar of a section opens up for a free fill; the note that lands after it fires Voltage
function fillsOf(id,pr){const L=secsOf(id),s=info(id),br=240/(s?.bpm||s?.an?.bpm||120);return L.slice(0,-1).filter(x=>x.b-x.a>=br*3.5&&(!pr||x.b>pr.a+br&&x.b<pr.b)).map(x=>({a:x.b-br,b:x.b,done:0}))}
function fillTick(p,t){if(p.fw&&t>p.fw.b+.3)p.fw=null;for(const f of p.fills){if(f.done||t<f.a-2.6)continue;f.done=1;if(t>f.a||p.volt<.5||p.on||p.out)continue;
  let act=null;const free=[],V=new Set();for(const n of p.notes){if(n.st||n.t<f.a-.01)continue;if(n.t<f.b-.06)free.push(n);else{if(n.t<f.b+.12)act=n;break}}
  if(!act)continue; // nothing lands on the bar line, so the written notes stay
  for(const n of free){n.st=3;p.tot-=n.l.length;if(n.v){n.v.n--;V.add(n.v)}} // freed notes no longer count toward a Voltage phrase
  for(const v of V)if(!v.dead&&v.h&&v.h===v.n)bank(p);
  act.act=1;p.fw=f;shout(p,'Fill! Hit the last note for Voltage')}}
function stopAudio(){for(const s of G.src)try{s.stop()}catch(e){}ac.resume()}
const starsFor=a=>a>=.92?5:a>=.8?4:a>=.65?3:a>=.45?2:1;
function finish(fail){if(G.ended)return;G.ended=true;quiet=performance.now()+900;cancelAnimationFrame(raf);stopAudio();const g=G,ps=g.P.map(p=>({part:p.part,diff:p.diff,acc:p.hits/p.tot,score:Math.round(p.score),max:p.max,hits:p.hits,tot:p.tot,fires:p.fires,vox:p.vox,avg:p.dtn&&!p.vox?p.dt/p.dtn*1e3/g.rate:0,tm:p.tm||[],secs:BRK.secs(g,p)})),sum=k=>ps.reduce((a,p)=>a+p[k],0),acc=sum('acc')/ps.length;
 const r={fail,acc,ps,score:sum('score'),max:Math.max(...ps.map(p=>p.max)),hits:sum('hits'),tot:sum('tot'),fires:sum('fires'),avg:ps.length>1?0:ps[0].avg,fc:ps.every(p=>p.hits===p.tot&&p.max===p.tot),stars:fail?0:starsFor(acc)};
 G=null;$('play').hidden=true;if(!fail&&!g.o.bot)FX('applause');g.o.done(r)}
let away=false,quiet=0;const down=new Set(); // away: the window lost focus; quiet: menus ignore controllers until then; down: keys physically held
// frets as they really are right now, on every device, without playing anything
function grip(){if(!G?.P)return;for(const p of G.P){p.held=[0,0,0,0,0,0];p.pend=0}ptr.clear();if(G.o.bot)return;const on=(p,l)=>{if(p&&!p.vox&&l<p.L)p.held[l]=1};
 for(const c of ctls)if(c.kind!=='midi'){const p=who(c.key);c.prev.f.forEach((v,i)=>{if(v)on(p,p?.part==='d'&&i===5?4:i)})}
 for(const[K,d]of[[S.set.keys,'kb1'],[S.set.keys2,'kb2']])K.forEach((k,i)=>{if(down.has(k)&&(i<5||i===7))on(who(d),i===7?5:i)})}
function pause(){if(!G||G.loading||!$('paused').hidden)return;G.pz=Math.max(now(),G.cd??-1e9);ac.suspend();$('paused').hidden=false;$('resume').focus()}
// back in: the song rewinds three seconds and counts down to where it stopped. Everything already played stays played, and nothing is judged until the count ends
const counting=()=>!!G&&G.cd!=null&&now()<G.cd-.06*G.rate;
function resume(){const g=G;if(!g||g.loading||$('paused').hidden)return;if(g.photo)PHOTO.close();$('paused').hidden=true;stopAudio();const z=g.pz,r=g.rate,t0=g.top(),early=z<t0,a=early?Math.min(z,t0-1.5*r):z-3*r,from=Math.max(0,a);g.cd=early?null:z;g.launch(from-a,from,.12);grip()}
$('pauseB').onclick=pause;$('resume').onclick=resume;
$('restart').onclick=()=>{const o=G.o;stopAudio();start(o)};$('quit').onclick=()=>{const o=G.o;stopAudio();cancelAnimationFrame(raf);G=null;$('play').hidden=true;o.quit()};
addEventListener('blur',()=>{away=true;down.clear();pause()});addEventListener('focus',()=>away=false);document.addEventListener('visibilitychange',()=>document.hidden&&pause());

let grab=null;const live=()=>G&&!G.loading&&$('paused').hidden;
addEventListener('keydown',e=>{down.add(e.code);if(grab!=null){e.preventDefault();if(e.code!=='Escape'){const A=S.set.keys,B=S.set.keys2,M=grab<8?A:B,g=grab%8;for(const k of[A,B]){const i=k.indexOf(e.code);if(i>=0)k[i]=M[g]}M[g]=e.code;save()}grab=null;drawKeys();return}
 if(calT){if(!/Tab|Escape/.test(e.code)){e.preventDefault();if(!e.repeat)calTap()}return}
 if(!live()){if(e.code==='Escape'&&!e.repeat&&G&&!G.loading){e.preventDefault();resume()}return}if(e.code==='Escape'){e.preventDefault();return pause()}
 const a=S.set.keys.indexOf(e.code),b=S.set.keys2.indexOf(e.code),ar=/^Arrow/.test(e.code),i=a>=0?a:b;if(i>=0||ar)e.preventDefault();if(e.repeat||G.o.bot)return;
 const p=i>=0?who(a>=0?'kb1':'kb2'):ar?who('kb1')||who('kb2'):null;if(i===6)return fire(p||G.vx);if(!p)return;
 if(p.strum&&(i===5||/Arrow(Up|Down)/.test(e.code)))strum(p);else if(i>=0&&i!==5)press(p,i===7?5:i)});
addEventListener('keyup',e=>{down.delete(e.code);if(!G||G.loading)return;const a=S.set.keys.indexOf(e.code),i=a>=0?a:S.set.keys2.indexOf(e.code);if(i>=0&&i<5||i===7){const p=who(a>=0?'kb1':'kb2');if(p)lift(p,i===7?5:i)}});
const ptr=new Map();
$('cv').addEventListener('pointerdown',e=>{if(!G||G.loading||G.o.bot)return;const x=e.clientX,y=e.clientY,q=G.ins[Math.min(G.ins.length-1,Math.floor(x/innerWidth*G.ins.length))];if(!q)return fire(G.vx);const g=geo(q);if(G.vx&&y<g.hy)return fire(G.vx);
 // the 3D drum boards aren't straight lanes: the nearest pad takes the tap, well above it fires Voltage and below it kicks
 if(q.part==='d'&&x3()){const A=[0,1,2,3].map(l=>X3.spot(q,l)),l=A.reduce((b,a,i)=>Math.abs(a[0]-x)<Math.abs(A[b][0]-x)?i:b,0),r=g.hw*.3;if(y<A[l][1]-r)return fire(q);if(Math.abs(A[l][0]-x)>r*(TOUCH?3:1.2))return;const k=y>A[l][1]+Math.max(26,g.hw*.13)?4:l;ptr.set(e.pointerId,[q,k]);return press(q,k)}
 if(y<(g.hy+g.sy)/2)return fire(q);const n=lanes(q);let l=Math.floor((x-(g.cx-g.hw))/(2*g.hw)*n);if(TOUCH&&!G.ins[1])l=clamp(l,0,n-1);if(l<0||l>=n)return;const k=q.six?l+(y>g.sy?3:0):q.part==='d'&&y>g.sy+26?4:l;ptr.set(e.pointerId,[q,k]);press(q,k);if(q.strum)strum(q)});
for(const v of['pointerup','pointercancel'])addEventListener(v,e=>{if(ptr.has(e.pointerId)){lift(...ptr.get(e.pointerId));ptr.delete(e.pointerId)}});

