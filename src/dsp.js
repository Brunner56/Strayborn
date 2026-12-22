/* ---------- heavy audio maths off the main thread: building the house songs, the robot singer, and listening to uploaded songs ----------
   The same functions run in a background worker, so loading bars, menus and the stage keep moving. If a page can't start a worker they run here instead. */
const DSP=(()=>{let w=null,id=0,bad=false,rest=0;const jobs=new Map(),FN={render,croon,analyseX,melodyX,tones};
 const boot=()=>{const js=[`const clamp=${clamp},rng=${rng},nap=()=>Promise.resolve(),SR=${SR},LAG=${LAG},hz=${hz},MP=${JSON.stringify(MP)},DR=${JSON.stringify(DR)},R=${JSON.stringify(R)},B=${JSON.stringify(B)},VOX=${JSON.stringify(VOX)};`,
   // stands in for the page's AudioBuffer, which workers don't have
   `class AudioBuffer{constructor(o){this.sr=o.sampleRate;this.length=o.length;this.ab=Array.from({length:o.numberOfChannels},()=>new Float32Array(o.length))}getChannelData(i){return this.ab[i]}}`,
   ...[sing,plan,pluck,amp,render,fft,tones,analyseX,croon,melodyX].map(String),
   `const FN={render,croon,analyseX,melodyX,tones};onmessage=async e=>{const{i,f,a}=e.data;try{const r=await FN[f](...a,p=>postMessage({i,p})),T=[],walk=o=>{if(o instanceof AudioBuffer){for(const c of o.ab)T.push(c.buffer);return{ab:o.ab,sr:o.sr,length:o.length}}if(o&&o.stems){const s={};for(const k in o.stems)s[k]=walk(o.stems[k]);return{...o,stems:s}}return o};postMessage({i,r:walk(r)},T)}catch(x){postMessage({i,x:String(x&&x.stack||x)})}}`].join('\n');
  const u=URL.createObjectURL(new Blob([js],{type:'text/javascript'}));w=new Worker(u);
  w.onmessage=e=>{const d=e.data,j=jobs.get(d.i);if(!j)return;if('p'in d)return j.say?.(d.p);jobs.delete(d.i);if(d.x){console.error('dsp',d.x);j.no(Error(d.x))}else j.ok(wrap(d.r));
   clearTimeout(rest);if(!jobs.size)rest=setTimeout(()=>{if(!jobs.size){w?.terminate();w=null}},30000)}; // hand its memory back once things go quiet
  w.onerror=()=>{bad=true;w=null;for(const j of jobs.values())j.no(Error('worker'));jobs.clear()}};
 const wrap=o=>{if(o?.ab){const b=new AudioBuffer({numberOfChannels:o.ab.length,length:o.length,sampleRate:o.sr});o.ab.forEach((c,i)=>b.copyToChannel(c,i));return b}if(o?.stems)for(const k in o.stems)o.stems[k]=wrap(o.stems[k]);return o};
 return{get off(){return bad},async run(f,a,say){if(!bad)try{if(!w)boot();return await new Promise((ok,no)=>{const i=++id;jobs.set(i,{ok,no,say});clearTimeout(rest);w.postMessage({i,f,a})})}catch(e){if(!w)bad=true}return FN[f](...a,say)}}})();
