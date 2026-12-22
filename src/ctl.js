/* ---------- controllers: any mix of guitars, drum kits and gamepads ---------- */
// Guitar Hero Live PS4 receiver over WebHID: USB 1430:07BB. Without report 0x30 every few seconds it hides strums while a fret is held.
// Everything else the browser sees as a gamepad, plus electronic drums over MIDI, goes through the same list.
const POKE=new Uint8Array([2,8,10,0,0,0,0,0]),GHL={f:[{b:4,m:32},{b:4,m:64},{b:4,m:128},{b:4,m:16},{b:5,m:1},{b:5,m:2}],up:{b:1,v:0},dn:{b:1,v:255},hp:{b:5,m:80},ps:{b:5,m:32}};
const btn=i=>({b:i,v:255}),PADMAP={f:[6,4,5,7,0,1].map(btn),up:btn(12),dn:btn(13),hp:btn(3),ps:btn(9)};
const END=[['Strum up and hold it','up'],['Strum down and hold it','dn']],ASKS={
 six:[['Press the BLACK fret nearest the headstock',0],['Now the middle black fret',1],['Now the black fret nearest the body',2],['Press the WHITE fret nearest the headstock',3],['Now the middle white fret',4],['Now the white fret nearest the body',5],...END,['Press the Hero Power button','hp'],['Press the pause button','ps'],['Tilt the neck straight up toward the ceiling and hold it there','tilt'],['Now hold the guitar flat and push the whammy bar all the way down, and hold it','wham']],
 five:[['Press the green fret',0],['Now the red fret',1],['Now the yellow fret',2],['Now the blue fret',3],['Now the orange fret',4],...END,['Press Select or Back, which will fire Voltage','hp'],['Press Start','ps'],['Tilt the neck straight up toward the ceiling and hold it there','tilt'],['Now hold the guitar flat and push the whammy bar all the way down, and hold it','wham']],
 drums:[['Hit the snare (red)',0],['Hit the hi-hat (yellow)',1],['Hit the tom (blue)',2],['Hit the crash or last pad (green)',3],['Press the kick pedal',4],['Press Select or Back, which will fire Voltage','hp'],['Press Start','ps']],
 tilt:[['Tilt the neck straight up toward the ceiling and hold it there','tilt'],['Now hold the guitar flat and push the whammy bar all the way down, and hold it','wham']],
 pad:[['Press the button for lane 1',0],['Lane 2',1],['Lane 3',2],['Lane 4',3],['Lane 5 and kick',4],['Lane 6, for six-fret songs',5],['Press up, for menus','up'],['Press down, for menus','dn'],['Press the button that fires Voltage','hp'],['Press the pause button','ps']]};
const TYPES={six:'Six-fret guitar',five:'Five-fret guitar',drums:'Drum kit',pad:'Gamepad'};
let ctls=[],learn=null,pokeT=0,padLoop=0,pokeBad=false;
const none=()=>({f:[0,0,0,0,0,0]}),is=(x,b)=>!!b&&(b.v==null?(x[b.b]&b.m)!==0:b.m?(x[b.b]&b.m)===b.v:Math.abs((x[b.b]??-99)-b.v)<17);
const mapOf=c=>c.kind==='hid'?S.set.maps?.ghl:S.set.maps?.[c.id+c.type]||(c.type==='pad'&&c.std?PADMAP:c.type==='six'?S.set.maps?.pad:null);
function slot(k){let i=1;while(ctls.some(c=>c.key===k+i))i++;return i}
function join(c,label){const i=slot(c.kind);c.key=c.kind+i;c.name=label+(ctls.some(x=>x.name.startsWith(label))?' '+i:'');c.prev=none();ctls.push(c);if(!mapOf(c)&&c.kind!=='midi'){if(c.kind==='hid'&&S.set.lay!=='six'){S.set.lay='six';SETS.pin('lay');save()}if(cur==='setup'&&!learn)teach(c)}crewsDraw();if(cur==='setup')setup()}
function part(c){ctls=ctls.filter(x=>x!==c);if(learn?.c===c)learn=null;if(!ctls.some(x=>x.kind==='hid'))clearInterval(pokeT);const used=live()&&(G.all?1:G.P.some(p=>p.dev===c.key));if(used)pause();toast(c.name+' disconnected.');crewsDraw();if(cur==='setup')ctlUI()}
function ctlUI(m){const E=$('gList');if(!E)return;$('gSkip').hidden=$('gPass').hidden=!learn;const A=learn&&learn.A;
 $('gMsg').textContent=m||(learn?learn.wait?'Good. Let go of everything.':A[learn.i][0]+'.':ctls.length?(pokeBad?"Connected, but a receiver didn't accept its wake-up message, so strums may drop while you hold a fret. Unplug it, plug it back in and reconnect.":'Press anything to see it light up below. In menus, strum to move, press the first fret to choose and the second to go back.'):navigator.hid?'Guitar Hero Live: plug in the PS4 receiver, turn the guitar on, then connect. Other guitars, drum kits and gamepads: plug them in and press a button.':"Plug in a guitar, drum kit or gamepad and press a button. A Guitar Hero Live guitar needs Chrome or Edge on a computer.");
 const sig=ctls.map(c=>c.key+c.type+!!mapOf(c)+!!mapOf(c)?.tilt).join();if(E.dataset.sig!==sig){E.dataset.sig=sig;E.innerHTML=ctls.map(c=>{const n={six:6,drums:5,five:5,pad:6}[c.type];return`<div class="row" data-c="${c.key}"><div><b>${esc(c.name)}</b><small>${c.kind==='midi'?'Electronic drums':mapOf(c)?(c.type==='six'||c.type==='five')&&!mapOf(c).tilt?'Ready to play. Tilt and whammy not set up yet':'Ready to play':'Needs its buttons set up'}</small></div><div class="neck ${c.type}">${'<i></i>'.repeat(n)}</div>${c.kind==='pad'?`<select aria-label="What ${esc(c.name)} is">${Object.entries(TYPES).map(([k,v])=>`<option value="${k}"${k===c.type?' selected':''}>${v}</option>`).join('')}</select>`:''}${c.kind==='midi'?'':'<button data-teach>Set up buttons</button>'}${(c.type==='six'||c.type==='five')&&mapOf(c)?'<button data-tilt>Tilt and whammy</button>':''}</div>`}).join('')}
 for(const r of E.children){const c=ctls.find(c=>c.key===r.dataset.c);[...r.querySelectorAll('.neck i')].forEach((e,i)=>{e.className=(c.prev.f[i]||performance.now()-(c.lit?.[i]||-999)<150?'on ':'')+(learn&&learn.c===c&&!learn.wait&&A[learn.i][1]===i?'ask':'')})}}
$('gList').onclick=e=>{const ds=e.target.dataset||{},c=()=>ctls.find(c=>c.key===e.target.closest('[data-c]').dataset.c);if('teach'in ds)teach(c());else if('tilt'in ds)teach(c(),1)};
$('gList').onchange=e=>{const c=ctls.find(c=>c.key===e.target.closest('[data-c]').dataset.c);c.type=e.target.value;S.set.kinds={...S.set.kinds,[c.id]:c.type};save();c.prev=none();if(!mapOf(c))teach(c);else learn=null;crewsDraw();ctlUI()};
async function poke(){for(const c of ctls)if(c.kind==='hid')try{await c.dev.sendReport(0x30,POKE);pokeBad=false}catch(e){pokeBad=true}}
async function useHid(d){if(ctls.some(c=>c.dev===d))return;if(!d.opened)await d.open();if(ctls.some(c=>c.dev===d))return;const c={kind:'hid',dev:d,type:'six',id:'ghl'};d.oninputreport=e=>{const v=e.data,a=[],raw=[];for(let i=0;i<Math.min(64,v.byteLength);i++)raw.push(v.getUint8(i));for(let i=0;i<Math.min(7,raw.length);i++)a.push(raw[i]);if(a.length>5)feed(c,a,raw)};join(c,'Guitar Hero Live guitar');clearInterval(pokeT);await poke();pokeT=setInterval(poke,5000);if(cur==='setup')ctlUI()}
$('gCon').onclick=async()=>{if(!navigator.hid)return ctlUI("This browser can't reach that guitar. Use Chrome or Edge on a computer.");try{const[d]=await navigator.hid.requestDevice({filters:[{vendorId:0x1430,productId:0x07bb}]});if(d)await useHid(d);else ctlUI("No receiver was chosen. If the list was empty, check that the PS4 receiver is plugged into this computer.")}
 catch(e){ctlUI(e.name==='SecurityError'?"This online page isn't allowed to reach USB devices. Open the downloaded PC copy of the game in Chrome or Edge and connect there.":"The receiver couldn't be opened. Close other programs that use the guitar, unplug it, plug it back in and try again.")}};
// electronic kits: General MIDI drum notes
const GM=n=>n===35||n===36?4:[37,38,39,40].includes(n)?0:[42,44,46,22,26].includes(n)?1:[41,43,45,47,48,50,58].includes(n)?2:[49,51,52,53,55,57,59].includes(n)?3:-1;
$('gMidi').onclick=async()=>{try{if(!navigator.requestMIDIAccess)throw 0;const a=await navigator.requestMIDIAccess(),scan=()=>{for(const i of a.inputs.values()){const old=ctls.find(c=>c.kind==='midi'&&c.id===i.id);if(i.state==='disconnected'){if(old)part(old);continue}if(old)continue;const c={kind:'midi',type:'drums',id:i.id,lit:[]};i.onmidimessage=e=>{const[s,n,v]=e.data;if((s&240)!==144||!v)return;const l=GM(n);if(l<0)return;c.lit[l]=performance.now();if(live()&&!G.o.bot){const p=who(c.key);if(p){press(p,l);lift(p,l)}}else{const n=none();n.f[l]=1;if(!live())NAV.feed(c,n,none());if(cur==='setup'){ctlUI();setTimeout(ctlUI,170)}}};join(c,i.name||'MIDI drums')}};a.onstatechange=scan;scan();if(![...a.inputs.values()].length)ctlUI('No MIDI device was found. Connect the drum module by USB and switch it on.')}
 catch(e){ctlUI(e?.name==='SecurityError'||e?.name==='NotAllowedError'?"MIDI is blocked here. Open the downloaded PC copy of the game in Chrome or Edge and allow MIDI.":"This browser can't use MIDI drums. Use Chrome or Edge on a computer.")}};
function teach(c,only){const base=only?{...mapOf(c)}:{f:[]};learn={c,A:only?ASKS.tilt:ASKS[c.type],only,i:0,map:base,sets:[],rest:null,seen:0,last:'',wait:false,t:performance.now(),noisy:new Set()};ctlUI((c.type==='drums'?'Leave the kit alone':c.type==='pad'?'Put the gamepad down':"Hold the guitar flat and don't press anything")+' for a second.')}
$('gSkip').onclick=()=>{const c=learn.c;learn=null;if(c.kind==='hid'&&!S.set.maps?.ghl){S.set.maps={...S.set.maps,ghl:GHL};save()}ctlUI()};$('gPass').onclick=()=>{if(learn?.ok)took(null)};
function took(d){const L=learn,A=L.A,s=A[L.i][1];if(typeof s==='number')L.map.f[s]=d;else L.map[s]=d;L.last='';L.wait=!!d;L.hits=null;
 if(++L.i>=A.length){if(L.c.type==='drums')for(const[s,set]of L.sets.entries()){if(!set)continue;const n=b=>L.sets.filter(q=>q?.some(o=>o.b===b.b&&o.v===b.v)).length;L.map.f[s]=[...set].sort((a,b)=>n(a)-n(b)||a.b-b.b)[0]} // a pad often lights a shared button too: keep the one only it uses
  const c=L.c;S.set.maps={...S.set.maps,[c.kind==='hid'?'ghl':c.id+c.type]:L.map};learn=null;save();c.prev={f:[1,1,1,1,1,1],up:1,dn:1,hp:1,ps:1};crewsDraw()}ctlUI()}
function diff(x){const L=learn;for(let i=x.length-1;i>=0;i--){if(L.noisy.has(i)||x[i]==null)continue;const r=L.rest[i],v=x[i];if(v===r)continue;
  if(L.c.kind==='hid'){if(i===2||i===3)continue;if(i>=4){const hb=i===4?240:i===6?3:255,up=v&~r&hb;if(up){const m=up&-up;return{b:i,m}}if(i===4&&(v&15)!==(r&15))return{b:i,m:15,v:v&15};continue}if(Math.abs(v-r)>90)return{b:i,v:v>r?255:0}}
  else if(Math.abs(v-r)>90)return{b:i,v}}return null}
function learnStep(x,raw){const L=learn,T=performance.now(),A=L.A;if(!L.rest){L.rest=[...x];L.raw0=[...raw];L.rn=new Set();return}if(T-L.t<900){x.forEach((v,i)=>{if(v!==L.rest[i]&&(L.c.kind!=='hid'||i<4))L.noisy.add(i)});raw.forEach((v,i)=>{if(Math.abs(axd(i>=7,v,L.raw0[i]))>12)L.rn.add(i)});return}if(!L.ok){L.ok=1;L.rest=x.map((v,i)=>L.noisy.has(i)?L.rest[i]:v);L.raw0=[...raw];return ctlUI()}
 const d=diff(x);if(L.wait){if(!d){L.wait=false;ctlUI()}return}
 const s=A[L.i][1];
 if(s==='tilt'||s==='wham'){const M=L.map,used=new Set([M.tilt?.b,...[...M.f,M.up,M.dn,M.hp,M.ps].map(b=>b?.b)]);let best=-1,bv=0;raw.forEach((v,i)=>{if(L.rn.has(i)||used.has(i)||L.raw0[i]==null)return;const d=Math.abs(axd(i>=7,v,L.raw0[i]));if(d>bv){bv=d;best=i}});
  if(bv<(s==='tilt'?24:60)){L.ax=null;return}if(L.ax?.b!==best){L.ax={b:best,t:T};return}if(T-L.ax.t<500)return;L.ax=null;return took({b:best,r:L.raw0[best],v:raw[best],w:best>=7})}
 if(L.c.type==='drums'&&typeof s==='number'){if(d){L.hits??=[];x.forEach((v,i)=>{if(!L.noisy.has(i)&&L.rest[i]!=null&&Math.abs(v-L.rest[i])>90&&i<60&&!L.hits.some(o=>o.b===i))L.hits.push({b:i,v})});if(!L.hits.length&&d.b>=60)L.hits.push(d)}else if(L.hits?.length){const h=L.hits;L.sets[s]=h;took(h[0]);L.wait=false;ctlUI()}return}
 if(!d){L.last='';return}const k=JSON.stringify(d);if(k!==L.last){L.last=k;L.seen=T;return}if(T-L.seen<60)return;
 const used=[...L.map.f,L.map.up,L.map.dn,L.map.hp].some(b=>b&&JSON.stringify(b)===k);if(used){$('gMsg').textContent='That one is already set. '+A[L.i][0]+'.';return}took(d)}
// tilt and whammy: an axis learned as {byte, resting value, held value}; bytes past the first 7 are signed sensor data that can wrap
const axd=(w,v,r)=>w?((v-r+128)&255)-128:v-r,axis=(b,raw)=>{if(!b||raw?.[b.b]==null)return 0;const f=axd(b.w,b.v,b.r);return f?Math.max(0,Math.min(1,axd(b.w,raw[b.b],b.r)/f)):0};
// a standard gamepad's d-pad and left stick also steer the menus
const dirs=(c,x)=>{if(!c.std||c.type!=='pad')return{};const s=!G?.photo,o={lf:x[14]||s&&x[60]<50?1:0,rt:x[15]||s&&x[60]>205?1:0};if(x[12]||s&&x[61]<50)o.up=1;if(x[13]||s&&x[61]>205)o.dn=1;return live()?{}:o};
function feed(c,x,raw){if(learn){if(learn.c===c)learnStep(x,raw||x);return}const m=mapOf(c);if(!m)return;const n={f:[0,1,2,3,4,5].map(i=>is(x,m.f[i])?1:0),up:is(x,m.up),dn:is(x,m.dn),hp:is(x,m.hp),ps:is(x,m.ps),tilt:axis(m.tilt,raw),wh:axis(m.wham,raw),...dirs(c,x)},p=c.prev;c.prev=n;const hit=i=>n.f[i]&&!p.f[i];
 if(live()){const w=who(c.key);if(w&&!G.o.bot&&!w.vox){const q=w.part==='d'?[0,1,2,3,4,4]:[0,1,2,3,4,5];for(let i=0;i<6;i++)if(p.f[i]&&!n.f[i])lift(w,q[i]);for(let i=0;i<6;i++)if(hit(i))press(w,q[i]);if((n.up&&!p.up||n.dn&&!p.dn)&&w.strum)strum(w)}if(n.hp&&!p.hp)fire(w||G.vx);if(n.tilt>.6&&!c.tl){c.tl=1;if(!G.o.bot)fire(w||G.vx)}else if(n.tilt<.35)c.tl=0;if(w&&!w.vox){w.whm=(w.whm||0)+Math.abs(n.wh-(w.wham||0));w.wham=n.wh}if(n.ps&&!p.ps)pause()}
 else{if(n.ps&&!p.ps&&G&&!G.loading&&!$('paused').hidden)return G.photo?PHOTO.close():resume();if(G?.photo&&c.std)PHOTO.stick(x[60],x[61],x[62],x[63],x[6],x[7]);NAV.feed(c,n,p);if(cur==='setup'&&n.f.join()!==p.f.join())ctlUI()}}
/* menus from a guitar, a drum kit or a gamepad: strum or the d-pad moves, one button picks, one goes back, two change a value */
const NAV=(()=>{
 const root=()=>$('sDlg')||(G?.loading?$('load'):G?.photo?$('photoUI'):G?$('paused'):document.querySelector('main:not([hidden])'));
 // every stop a player can land on. A picker is one stop (its arrows and the select behind it are not), and text boxes are left to the keyboard
 const stops=()=>{const r=root();return r?[...r.querySelectorAll('button,select,input,.pk')].filter(e=>!e.disabled&&!e.matches('.pkB,.pkS,.pk.dis,[type=file],[type=text],[type=search]')&&e.getClientRects().length&&getComputedStyle(e).visibility!=='hidden'):[]};
 const box=e=>(e.type==='checkbox'?e.closest('label')||e:e).getBoundingClientRect(),stuck=e=>{for(let q=e;q&&q!==document.body;q=q.parentElement)if(getComputedStyle(q).position==='sticky')return true;return false};
 const go=e=>{if(!e)return;e.focus({focusVisible:true,preventScroll:true});(e.closest('.srow,.row,.it')||e).scrollIntoView({block:'nearest',behavior:calm?'auto':'smooth'});FX('tick')};
 // up and down go row by row, left and right along a row
 const move=(dx,dy)=>{const L=stops();if(!L.length)return;const a=document.activeElement;if(!L.includes(a))return go(L.find(e=>e.matches('.go'))||L.find(e=>!e.closest('.top'))||L[0]);
  const A=box(a),ax=A.left+A.width/2,ay=A.top+A.height/2;let best=null,bs=1e9;
  for(const e of L){if(e===a)continue;const B=box(e),bx=B.left+B.width/2,by=B.top+B.height/2,over=Math.min(A.bottom,B.bottom)-Math.max(A.top,B.top)>Math.min(A.height,B.height)*.4;let s;
   if(dy){if(over||(by-ay)*dy<=0)continue;const gx=Math.max(0,B.left-A.right,A.left-B.right);s=Math.abs(by-ay)*3+gx+Math.abs(bx-ax)*.2+(stuck(e)!==stuck(a)?400:0)}
   else{if(!over||(bx-ax)*dx<=0)continue;s=Math.abs(bx-ax)}
   if(s<bs){bs=s;best=e}}
  if(best){const tl=dy&&best.closest('[role=tablist]');return go(tl?.querySelector('[aria-selected=true]')||best)} // onto a row of tabs: land on the open one
 const i=L.indexOf(a),d=dx+dy;go(dy?d>0?L[0]:L.at(-1):L[i+d])};
 const change=d=>{const e=document.activeElement;if(!root()?.contains(e))return move(d,0);
  if(e.matches('.pk'))return void e.querySelector(d<0?'.pkL':'.pkR').click();
  if(e.type==='range'){const a=+e.min||0,b=e.max===''?100:+e.max,st=+e.step||1,k=Math.max(st,Math.round((b-a)/20/st)*st);e.value=clamp(+e.value+d*k,a,b);e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));return FX('tick')}
  if(e.tagName==='SELECT'){const n=e.options.length;if(n){e.selectedIndex=(e.selectedIndex+d+n)%n;e.dispatchEvent(new Event('change',{bubbles:true}))}return}
  move(d,0)};
 const pick=()=>{const e=document.activeElement;if(!e||!root()?.contains(e))return move(0,1);if(e.matches('.pk')||e.tagName==='SELECT')return change(1);if(e.matches('.it.on')&&$('lkBuy')&&!$('lkBuy').disabled)return go($('lkBuy'));if(e.matches('button,[type=checkbox]'))e.click()};
 const back=()=>{const q=(r,f)=>[...r.querySelectorAll('button')].filter(b=>b.getClientRects().length&&!b.disabled).findLast(f),R=/^\s*(back|cancel|close|not tonight|keep|menu|quit|done|pick another|leave)/i;
  const r=root();if(!r)return;if(r.id==='paused')return resume();if(r.id==='photoUI')return PHOTO.close();if(r.id==='home')return;
  (r.id==='panel'||r.id==='sDlg'?q(r,b=>b.matches('.q'))||q(r,b=>R.test(b.textContent))||q(r,b=>b.dataset.act!=null&&!b.matches('.go')):r.querySelector('.top button.q:last-of-type')||q(r,b=>R.test(b.textContent)))?.click()};
 // the strip at the bottom that says which button does what, in the terms of whatever was used last
 const bar=document.createElement('div');bar.id='cPr';bar.hidden=true;bar.setAttribute('aria-hidden','true');document.body.append(bar);
 const G_=(c,t='')=>`<i style="--c:${c}">${t}</i>`,SETS_={
  six:[['Strum','Move'],[G_('#17181f','1'),'Select'],[G_('#17181f','2'),'Back'],[G_('#17181f','3')+G_('#e9ecf5','1'),'Change']],
  five:[['Strum','Move'],[G_(LC[0]),'Select'],[G_(LC[1]),'Back'],[G_(LC[2])+G_(LC[3]),'Change']],
  drums:[[G_('#ffcf14')+G_('#2478ff'),'Move'],[G_('#22cc33'),'Select'],[G_('#f5222a'),'Back'],['Kick','Change']],
  pad:[['D-pad','Move'],[G_('#2f9e44','A'),'Select'],[G_('#c92a2a','B'),'Back'],['Left / right','Change']]};
 let last=null,sig='';
 const paint=()=>{const on=!!last&&!live()&&!learn&&ctls.includes(last);bar.hidden=!on;document.body.classList.toggle('pad',on);if(!on)return;const home=root()?.id==='home',pz=root()?.id==='paused',k=last.type+home+pz;if(k!==sig){sig=k;bar.innerHTML=SETS_[last.type].filter(x=>!(home&&x[1]==='Back'||(home||pz)&&x[1]==='Change')).map(([a,b])=>`<span>${a[0]==='<'?a:`<b>${a}</b>`}${pz&&b==='Back'?'Keep playing':b}</span>`).join('')}};
 for(const v of['pointerdown','keydown'])addEventListener(v,e=>{if(e.isTrusted){last=null;paint()}},true);
 setInterval(paint,250);
 // held directions repeat, so long lists and sliders don't need a press per step
 let rep=0;const hold=(c,k,f)=>{clearTimeout(rep);f();const t=()=>{if(live()||!k(c.prev))return;f();rep=setTimeout(t,85)};rep=setTimeout(t,380)};
 const feed=(c,n,p)=>{if(performance.now()<quiet)return;const d=c.type==='drums',e=k=>n[k]&&!p[k],h=i=>n.f[i]&&!p.f[i],used=()=>{last=c;paint()};let act=1;
  if(e('up')||d&&h(1))hold(c,q=>q.up||d&&q.f[1],()=>move(0,-1));else if(e('dn')||d&&h(2))hold(c,q=>q.dn||d&&q.f[2],()=>move(0,1));
  else if(e('lf')||!d&&c.type!=='pad'&&h(2))hold(c,q=>q.lf||q.f[2],()=>change(-1));else if(e('rt')||!d&&c.type!=='pad'&&h(3)||d&&h(4))hold(c,q=>q.rt||q.f[d?4:3],()=>change(1));
  else if(h(c.type==='pad'?4:d?3:0))pick();else if(h(c.type==='pad'?5:d?0:1))back();else act=0;if(act)used()};
 return{feed,move,change,pick,back,stops,root,paint,get last(){return last}}})();
function pads(){try{return[...(navigator.getGamepads?.()||[])].filter(Boolean)}catch(e){return[]}}
// USB guitars, kits and gamepads are polled every 4 ms during a song (once a frame left presses up to 16 ms late at 60 Hz), and once a frame in menus
function padTick(){const L=ctls.filter(c=>c.kind==='pad');if(!L.length){padLoop=0;return}padLoop=setTimeout(padTick,live()?4:16);const A=pads();for(const c of L){const g=A.find(g=>g.index===c.i);if(!g){part(c);continue}const a=[];g.buttons.forEach((b,i)=>a[i]=b.pressed?255:0);g.axes.forEach((v,i)=>a[60+i]=Math.round((v+1)*127.5));feed(c,a,a)}}
addEventListener('gamepadconnected',e=>{const g=e.gamepad,id=g.id;if(navigator.hid&&/07bb/i.test(id)||ctls.some(c=>c.kind==='pad'&&c.i===g.index))return;
 const guess=S.set.kinds?.[id]||(/drum/i.test(id)?'drums':/guitar|1430|12ba|1bad/i.test(id)?S.set.maps?.pad?'six':'five':'pad');join({kind:'pad',i:g.index,id,type:guess,std:g.mapping==='standard'},{six:'USB guitar',five:'USB guitar',drums:'USB drums',pad:'Gamepad'}[guess]);if(!padLoop)padTick();if(!G)toast(guess==='pad'?'Gamepad connected.':'Controller found. Open Controls and sync to check its buttons.')});
if(navigator.hid){const ok=d=>d.vendorId===0x1430&&d.productId===0x07bb;navigator.hid.getDevices().then(a=>a.filter(ok).reduce((p,d)=>p.then(()=>useHid(d)).catch(()=>{}),Promise.resolve())).catch(()=>{});navigator.hid.addEventListener('connect',e=>{if(ok(e.device))useHid(e.device).catch(()=>{})});navigator.hid.addEventListener('disconnect',e=>{const c=ctls.find(c=>c.dev===e.device);if(c)part(c)})}

