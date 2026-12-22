/* ---------- sound effects: all synthesized, no files. FX(name,opts) plays one; st = 'stage' (amps, strings, crowd) or 'volt' (electric) ---------- */
const SFXK=(()=>{
 const NB=new WeakMap(),noise=c=>{if(NB.has(c))return NB.get(c);const b=c.createBuffer(1,c.sampleRate*2,c.sampleRate),d=b.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;NB.set(c,b);return b};
 const RV=new WeakMap(),verb=c=>{if(RV.has(c))return RV.get(c);const n=c.sampleRate*1.6|0,b=c.createBuffer(2,n,c.sampleRate);for(let ch=0;ch<2;ch++){const d=b.getChannelData(ch);for(let i=0;i<n;i++)d[i]=(Math.random()*2-1)*Math.pow(1-i/n,3.2)*(i<c.sampleRate*.012?i/(c.sampleRate*.012):1)}const v=c.createConvolver();v.buffer=b;RV.set(c,v);return v};
 const DS=new Map(),drive=(c,k)=>{const s=c.createWaveShaper();let cv=DS.get(k);if(!cv){cv=new Float32Array(1024);for(let i=0;i<1024;i++){const x=i/511.5-1;cv[i]=Math.tanh(x*k)/Math.tanh(k)}DS.set(k,cv)}s.curve=cv;s.oversample='2x';return s};
 const env=(g,t,a,h,r,v=1)=>{g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+a);g.gain.setValueAtTime(v,t+a+h);g.gain.setTargetAtTime(0,t+a+h,r)};
 const nz=(c,t,dur,f,q=1,type='bandpass')=>{const s=c.createBufferSource();s.buffer=noise(c);s.loop=true;const b=c.createBiquadFilter();b.type=type;b.frequency.value=f;b.Q.value=q;s.connect(b);s.start(t,Math.random()*1.5);s.stop(t+dur);return{s,b,out:b}};
 const osc=(c,t,dur,type,f)=>{const o=c.createOscillator();o.type=type;o.frequency.setValueAtTime(f,t);o.start(t);o.stop(t+dur);return o};
 const bus=(c,dest,wet=.18,v=1)=>{const g=c.createGain();g.gain.value=v;g.connect(dest);if(wet){const r=verb(c),w=c.createGain();w.gain.value=wet;g.connect(r);r.connect(w).connect(dest)}return g};
 // a crowd: many voices through vowel filters plus breathy noise; sh: 'cheer' | 'ohh' | 'roar' | 'boo'
 const crowd=(c,o,t,dur,sh,v=1)=>{const g=c.createGain();env(g,t,sh==='ohh'?.12:.25,dur*.45,dur*.3,v);g.connect(o);const N=sh==='roar'?26:18;
  for(let i=0;i<N;i++){const f0=(sh==='boo'?140:sh==='ohh'?230:260)*(.7+Math.random()*.9),s=osc(c,t,dur+1.5,'sawtooth',f0),vb=osc(c,t,dur+1.5,'sine',4+Math.random()*3),vg=c.createGain();vg.gain.value=f0*.03;vb.connect(vg).connect(s.frequency);
   const glide=sh==='ohh'?.72:sh==='boo'?.92:1.18+Math.random()*.25;s.frequency.setTargetAtTime(f0*glide,t+.15+Math.random()*.3,.35);
   const f1=c.createBiquadFilter();f1.type='bandpass';f1.frequency.value=sh==='boo'||sh==='ohh'?380:650+Math.random()*250;f1.Q.value=5;const f2=c.createBiquadFilter();f2.type='bandpass';f2.frequency.value=sh==='boo'||sh==='ohh'?850:1300+Math.random()*500;f2.Q.value=6;
   const vg2=c.createGain(),d=t+Math.random()*.35;vg2.gain.setValueAtTime(0,t);vg2.gain.linearRampToValueAtTime(.05,d+.15);vg2.gain.setTargetAtTime(0,d+dur*(.4+Math.random()*.5),.25);s.connect(f1).connect(vg2);s.connect(f2).connect(vg2);vg2.connect(g)}
  const h=nz(c,t,dur+1.5,sh==='boo'?700:1600,.6),hg=c.createGain();hg.gain.value=sh==='roar'?.9:.55;h.out.connect(hg).connect(g);
  if(sh==='cheer'||sh==='roar')for(let k=0;k<(sh==='roar'?5:3);k++){const w0=t+.2+Math.random()*dur*.6,w=osc(c,w0,.7,'sine',1900+Math.random()*700),wg=c.createGain();w.frequency.setValueAtTime(1700+Math.random()*500,w0);w.frequency.linearRampToValueAtTime(2600+Math.random()*600,w0+.18);w.frequency.linearRampToValueAtTime(2300,w0+.55);env(wg,w0,.04,.4,.08,.035);w.connect(wg).connect(g)}};
 const claps=(c,o,t,dur,n,v=1)=>{for(let i=0;i<n;i++){const t0=t+Math.random()*dur*Math.min(1,.4+i/n),x=nz(c,t0,.08,900+Math.random()*1400,1.4),g=c.createGain();env(g,t0,.001,.004,.018,.55*v*(1-(t0-t)/dur*.6));x.out.connect(g).connect(o)}};
 const zap=(c,o,t,f0,f1,dur,v=1)=>{const s=osc(c,t,dur+.2,'square',f0),g=c.createGain(),f=c.createBiquadFilter();f.type='bandpass';f.frequency.setValueAtTime(f0*3,t);f.frequency.exponentialRampToValueAtTime(Math.max(60,f1*3),t+dur);f.Q.value=3;s.frequency.exponentialRampToValueAtTime(Math.max(20,f1),t+dur);const lfo=osc(c,t,dur+.2,'square',60+Math.random()*80),lg=c.createGain();lg.gain.value=f0*.4;lfo.connect(lg).connect(s.frequency);env(g,t,.003,dur*.6,dur*.25,.6*v);s.connect(f).connect(g).connect(o)};
 const crackle=(c,o,t,dur,n,v=1)=>{for(let i=0;i<n;i++){const t0=t+Math.random()*dur,x=nz(c,t0,.03,2500+Math.random()*5000,2,'highpass'),g=c.createGain();env(g,t0,.0005,.002,.004+Math.random()*.01,(.2+Math.random()*.5)*v);x.out.connect(g).connect(o)}};
 const boom=(c,o,t,v=1)=>{const s=osc(c,t,1.6,'sine',95),g=c.createGain();s.frequency.exponentialRampToValueAtTime(38,t+.9);env(g,t,.004,.08,.35,.9*v);s.connect(g).connect(o)};
 const S={
  // a wrong or missed note on a guitar or bass: the strings scrape and choke
  miss(c,o,t,st,k=1){if(st==='volt'){zap(c,o,t,420,70,.18,1.7*k);crackle(c,o,t,.12,5,.6*k);return}
   const x=nz(c,t,.35,2200,2.2),g=c.createGain(),d=drive(c,6);x.b.frequency.setValueAtTime(2600,t);x.b.frequency.exponentialRampToValueAtTime(500,t+.22);env(g,t,.004,.05,.07,.7*k);x.out.connect(d).connect(g).connect(o);
   for(const m of[1,1.012,1.5]){const s=osc(c,t,.4,'sawtooth',(82+Math.random()*30)*m),sg=c.createGain(),lp=c.createBiquadFilter();lp.type='lowpass';lp.frequency.setValueAtTime(1800,t);lp.frequency.exponentialRampToValueAtTime(220,t+.12);env(sg,t,.002,.02,.05,.12*k);s.connect(lp).connect(drive(c,4)).connect(sg).connect(o)}},
  // a fret or strum with no note there: a quieter dead-string chuck
  ghost(c,o,t,st){S.miss(c,o,t,st,.5)},
  // a drummer's miss: a stick clacking on the rim, and a dead tom
  missD(c,o,t,st){const x=nz(c,t,.08,3200,3),g=c.createGain();env(g,t,.0008,.004,.02,.9);x.out.connect(g).connect(o);const s=osc(c,t,.3,'sine',140),sg=c.createGain();s.frequency.exponentialRampToValueAtTime(90,t+.15);env(sg,t,.002,.02,.05,.35);s.connect(sg).connect(o);if(st==='volt')crackle(c,o,t,.1,4,.5)},
  // a Voltage phrase hit all the way through
  phrase(c,o,t,st){if(st==='volt'){[0,.06,.12].forEach((d,i)=>zap(c,o,t+d,500*(1+i*.5),1600*(1+i*.4),.09,1.1));crackle(c,o,t,.25,8,.5);return}
   [1318,1975,2637].forEach((f,i)=>{const s=osc(c,t+i*.05,1.2,'triangle',f),g=c.createGain();env(g,t+i*.05,.002,.02,.25,.12);s.connect(g).connect(o)});const h=osc(c,t,.8,'sine',60),hg=c.createGain();env(hg,t,.05,.15,.15,.18);h.connect(drive(c,8)).connect(hg).connect(o)},
  // Voltage is ready to fire: the amp charges up
  ready(c,o,t,st){if(st==='volt'){[0,.09,.18,.27].forEach((d,i)=>zap(c,o,t+d,300*Math.pow(1.34,i),300*Math.pow(1.34,i+1),.08,1.2));crackle(c,o,t+.2,.3,10,.6);return}
   const h=osc(c,t,1.4,'sawtooth',55),hg=c.createGain(),lp=c.createBiquadFilter();lp.type='lowpass';lp.frequency.setValueAtTime(200,t);lp.frequency.exponentialRampToValueAtTime(2400,t+.8);h.frequency.setValueAtTime(55,t);h.frequency.exponentialRampToValueAtTime(110,t+.8);env(hg,t,.6,.15,.12,.16);h.connect(lp).connect(drive(c,5)).connect(hg).connect(o);crackle(c,o,t+.15,.8,18,.5)},
  // Voltage fired: a surge, a boom and the crowd erupting
  voltage(c,o,t,st){boom(c,o,t,1);const x=nz(c,t,1.8,3000,.4,'highpass'),g=c.createGain();env(g,t,.003,.1,.45,.5);x.out.connect(g).connect(o);crackle(c,o,t,.9,34,.8);
   if(st==='volt'){zap(c,o,t,90,1800,.35,1);zap(c,o,t+.05,60,1200,.45,.8)}else{const s=osc(c,t,1.4,'sawtooth',82),s2=osc(c,t,1.4,'sawtooth',123.5),sg=c.createGain();s.connect(drive(c,9));s2.connect(drive(c,9));const lp=c.createBiquadFilter();lp.type='lowpass';lp.frequency.value=2600;[s,s2].forEach(q=>q.connect(lp));lp.connect(drive(c,7)).connect(sg).connect(o);env(sg,t,.004,.5,.3,.22)}
   crowd(c,o,t+.12,2.2,'roar',.9)},
  // 50 and 100 note streaks
  streak(c,o,t,st){crowd(c,o,t,1.6,'cheer',.8);if(st==='volt')zap(c,o,t,600,1800,.15,.4)},
  // a big streak broken
  lost(c,o,t,st){crowd(c,o,t,1.4,'ohh',.75)},
  // knocked out of the song: the rig powers down
  out(c,o,t,st){const h=osc(c,t,1.6,'sawtooth',110),hg=c.createGain(),lp=c.createBiquadFilter();lp.type='lowpass';lp.frequency.setValueAtTime(2000,t);lp.frequency.exponentialRampToValueAtTime(80,t+1.1);h.frequency.setValueAtTime(110,t);h.frequency.exponentialRampToValueAtTime(30,t+1.2);env(hg,t,.005,.3,.4,.25);h.connect(lp).connect(drive(c,6)).connect(hg).connect(o);if(st==='volt')zap(c,o,t,900,60,.6,.6);else crackle(c,o,t,.4,10,.6);crowd(c,o,t+.2,1.6,'boo',.55)},
  // back in after a band mate's Voltage
  back(c,o,t,st){const h=osc(c,t,1,'sawtooth',40),hg=c.createGain(),lp=c.createBiquadFilter();lp.type='lowpass';lp.frequency.setValueAtTime(90,t);lp.frequency.exponentialRampToValueAtTime(2200,t+.45);h.frequency.exponentialRampToValueAtTime(110,t+.45);env(hg,t,.3,.1,.1,.22);h.connect(lp).connect(drive(c,6)).connect(hg).connect(o);crackle(c,o,t+.3,.2,6,.5)},
  // end of a song
  applause(c,o,t,st){crowd(c,o,t,3.2,'cheer',.75);claps(c,o,t,3.4,140,.8)},
  // menus: move, pick, back
  tick(c,o,t,st){const x=nz(c,t,.03,st==='volt'?5200:3800,4),g=c.createGain();env(g,t,.0005,.002,.008,.35);x.out.connect(g).connect(o)},
  pick(c,o,t,st){const x=nz(c,t,.06,1800,2),g=c.createGain();env(g,t,.0005,.004,.015,.6);x.out.connect(g).connect(o);const s=osc(c,t,.15,st==='volt'?'square':'sine',st==='volt'?880:180),sg=c.createGain();if(st!=='volt')s.frequency.exponentialRampToValueAtTime(70,t+.08);env(sg,t,.001,.02,.03,st==='volt'?.08:.4);s.connect(sg).connect(o)},
  back_(c,o,t,st){const x=nz(c,t,.06,1200,2),g=c.createGain();env(g,t,.0005,.004,.02,.5);x.out.connect(g).connect(o);const s=osc(c,t,.15,'sine',st==='volt'?520:140),sg=c.createGain();s.frequency.exponentialRampToValueAtTime(st==='volt'?260:60,t+.1);env(sg,t,.001,.02,.03,.3);s.connect(sg).connect(o)}};
 const VOL={voltage:.5,tick:3.5,miss:.75,ghost:.75};
 const WET={voltage:.25,applause:.2,streak:.2,lost:.2,out:.2,ready:.15,phrase:.2,back:.12,miss:.06,ghost:.05,missD:.06,tick:0,pick:.04,back_:.04};
 const play=(c,dest,name,st='stage',t=c.currentTime,v=1)=>{const f=S[name];if(!f)return;f(c,bus(c,dest,WET[name]??.1,v*(VOL[name]??1)),t,st)};
 // the big crowd and Voltage sounds are hundreds of audio nodes each, so two takes of each are recorded up front and played back during a song
 const LONG={voltage:5.5,streak:4.5,lost:4,out:4.5,back:2.6,applause:6.5,phrase:2.6,ready:2.8},takes={};
 const prep=st=>{if(takes[st])return;const T=takes[st]={};(async()=>{for(let k=0;k<2;k++)for(const n in LONG)try{const o=new OfflineAudioContext(2,Math.ceil(LONG[n]*44100),44100);play(o,o.destination,n,st,0);(T[n]??=[]).push(await o.startRendering())}catch(e){return}})()};
 const fast=(c,dest,name,st)=>{const L=takes[st]?.[name];if(!L)return play(c,dest,name,st);const s=c.createBufferSource();s.buffer=L[Math.random()*L.length|0];s.playbackRate.value=.97+Math.random()*.06;s.connect(dest);s.start()};
 return{S,WET,play,prep,fast}})();
// style: 'stage' (default, Alex's pick), 'volt', or 'mix' (stage sounds with electric Voltage)
const FXV={voltage:1,ready:1,phrase:1};let fxLast={};
function FX(name,p){if(!ac||S.set.sfx==='off'||G?.o?.bot)return;const n=performance.now(),k=name+(p?.i??'');if(n-(fxLast[k]||0)<70)return;fxLast[k]=n;const sx=S.set.sfx||'stage',st=sx==='mix'?(FXV[name]?'volt':'stage'):sx;
 if(!FX.g){FX.g=ac.createGain();FX.g.connect(master)}FX.g.gain.value=(S.set.fxv??.8)*(G&&G.P.length>1?.75:1);try{SFXK.fast(ac,FX.g,name,st)}catch(e){}}
// record the takes for the chosen style (all of them for 'mix')
const sfxPrep=()=>{const s=S.set.sfx||'stage';if(s==='off')return;for(const st of s==='mix'?['stage','volt']:[s])SFXK.prep(st)};
// menus: a tick as focus moves, a click to pick, a lower click to go back
addEventListener('focusin',e=>{if(!G&&ac&&e.target.matches?.('button,select'))FX('tick')});
addEventListener('click',e=>{const b=e.target.closest?.('button');if(!b||G&&!b.closest('#paused'))return;audio();FX(/^\s*(back|quit|cancel|close|leave)/i.test(b.textContent)?'back_':'pick')},true);
