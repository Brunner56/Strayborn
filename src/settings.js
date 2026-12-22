/* ---------- settings: tabs by type, a description panel, Save settings and Reset to default. Changes preview live but only reach the save once Save is pressed ---------- */
const ICON=(()=>{const p={
 play:'<path d="M5 3v18M12 3v18M19 3v18"/><circle cx="5" cy="15" r="2.2" fill="currentColor"/><circle cx="12" cy="8" r="2.2" fill="currentColor"/><circle cx="19" cy="12" r="2.2" fill="currentColor"/>',
 gfx:'<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/>',
 audio:'<path d="M4 9h4l5-4v14l-5-4H4z"/><path d="M16.5 8.5a5 5 0 0 1 0 7M19 6a8.5 8.5 0 0 1 0 12"/>',
 ctl:'<path d="M6.5 8h11A4.5 4.5 0 0 1 22 12.5v1.2a3.3 3.3 0 0 1-6 1.9L15 14H9l-1 1.6a3.3 3.3 0 0 1-6-1.9v-1.2A4.5 4.5 0 0 1 6.5 8z"/><path d="M7 10.5v3.5M5.25 12.25h3.5"/><circle cx="16" cy="11.5" r=".9" fill="currentColor"/><circle cx="18" cy="13.5" r=".9" fill="currentColor"/>',
 mic:'<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21M9 21h6"/>',
 save:'<path d="M5 3h11l3 3v15H5z"/><path d="M8 3v5h7V3"/><rect x="8" y="13" width="8" height="5"/>',
 star:'<path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z"/>',
 go:'<path d="M8 5l11 7-11 7z"/>',
 list:'<path d="M9 6h11M9 12h11M9 18h11"/><circle cx="4.5" cy="6" r="1.2" fill="currentColor"/><circle cx="4.5" cy="12" r="1.2" fill="currentColor"/><circle cx="4.5" cy="18" r="1.2" fill="currentColor"/>',
 note:'<path d="M9 18V5l11-2v13"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="17.5" cy="16" r="2.5"/>',
 set:'<path d="M4 6h9M17 6h3M4 12h3M11 12h9M4 18h11M19 18h1"/><circle cx="15" cy="6" r="2"/><circle cx="9" cy="12" r="2"/><circle cx="17" cy="18" r="2"/>',
 power:'<path d="M12 3v8M7 6.5a7 7 0 1 0 10 0"/>',
 back:'<path d="M15 5l-7 7 7 7"/>',fwd:'<path d="M9 5l7 7-7 7"/>',reset:'<path d="M4 4v6h6"/><path d="M4.6 14a8 8 0 1 0 1.9-8.2L4 10"/>',check:'<path d="M5 12.5l4.5 4.5L19 7.5"/>'};
 return n=>`<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${p[n]||''}</svg>`})();

/* game-style pickers for short dropdowns, switches for checkboxes and filled sliders, everywhere in the menus */
const PK=(()=>{
 const NM={}; // select id -> {value:[short name, description]}
 const keep=s=>s.multiple||s.id==='vDev'||s.id==='lAdd'||s.dataset.nopk!=null||s.closest('#play,#lyrics')||s.options.length>8||s.options.length<2&&!s.closest('#setup');
 function make(sel){if(sel._pk||keep(sel))return;const w=document.createElement('div');w.className='pk';w.tabIndex=0;w.setAttribute('role','spinbutton');
  w.innerHTML=`<button type="button" class="pkB pkL" tabindex="-1" aria-label="Previous">${ICON('back')}</button><span class="pkV"><b></b><i class="pkD"></i></span><button type="button" class="pkB pkR" tabindex="-1" aria-label="Next">${ICON('fwd')}</button>`;
  const L=()=>[...sel.options].filter(o=>!o.disabled&&!o.hidden),step=d=>{if(sel.disabled)return;const o=L();if(o.length<2)return;let i=o.indexOf(sel.selectedOptions[0]);i=(i+d+o.length)%o.length;sel.value=o[i].value;sel.dispatchEvent(new Event('input',{bubbles:true}));sel.dispatchEvent(new Event('change',{bubbles:true}));FX('tick');w.classList.remove('bumpL','bumpR');void w.offsetWidth;w.classList.add(d<0?'bumpL':'bumpR')};
  const sync=()=>{const o=sel.selectedOptions[0],n=NM[sel.id]?.[sel.value],a=L();w.querySelector('b').textContent=n?n[0]:o?o.text:'';w.querySelector('.pkD').innerHTML=a.length<=8?a.map(x=>`<em class="${x===o?'on':''}"></em>`).join(''):'';w.classList.toggle('dis',sel.disabled);w.setAttribute('aria-valuetext',w.querySelector('b').textContent);w.setAttribute('aria-disabled',sel.disabled);w.title=n?.[1]||''};
  w.querySelector('.pkL').onclick=e=>{e.preventDefault();step(-1)};w.querySelector('.pkR').onclick=e=>{e.preventDefault();step(1)};w.querySelector('.pkV').onclick=e=>{e.preventDefault();step(1)};
  w.onkeydown=e=>{const d={ArrowLeft:-1,ArrowRight:1,Enter:1,Space:1}[e.code];if(d){e.preventDefault();step(d)}};
  const lab=sel.closest('label');if(lab&&sel.getAttribute('aria-label')==null)w.setAttribute('aria-label',(lab.firstChild?.textContent||'').trim());
  sel.after(w);sel.classList.add('pkS');sel.tabIndex=-1;sel.setAttribute('aria-hidden','true');sel._pk=sync;new MutationObserver(sync).observe(sel,{childList:true,subtree:true,attributes:true,attributeFilter:['disabled']});sync()}
 const fill=r=>{const a=+r.min||0,b=r.max===''?100:+r.max;r.style.setProperty('--p',((+r.value-a)/((b-a)||1)*100).toFixed(2)+'%')};
 // code sets .value / .disabled directly all over the game: follow it
 for(const[C,k]of[[HTMLSelectElement,'value'],[HTMLSelectElement,'selectedIndex'],[HTMLSelectElement,'disabled'],[HTMLInputElement,'value']]){const d=Object.getOwnPropertyDescriptor(C.prototype,k);if(!d?.set)continue;Object.defineProperty(C.prototype,k,{...d,set(v){d.set.call(this,v);if(this._pk)this._pk();else if(this.type==='range')fill(this)}})}
 addEventListener('input',e=>{if(e.target.type==='range')fill(e.target)},true);
 addEventListener('change',e=>{e.target._pk?.()},true);
 const scan=root=>{for(const s of root.querySelectorAll?.('select')||[])make(s);for(const r of root.querySelectorAll?.('input[type=range]')||[])fill(r)};
 new MutationObserver(m=>{if(G)return;for(const x of m)for(const n of x.addedNodes)if(n.nodeType===1){if(n.tagName==='SELECT')make(n);else scan(n)}}).observe(document.body,{childList:true,subtree:true});
 scan(document);
 return{NM,make,scan,fill}})();

const SETS=(()=>{
 const T=[
  ['play','Gameplay','Gameplay'],['gfx','Graphics','Graphics'],['audio','Audio','Audio and sync'],['ctl','Controls','Controls'],['mic','Microphone','Microphone'],['save','Save data','Save data']];
 // id -> [tab, name, description, {value:[short, description]}]
 const R={
  sLay:['play','Guitar and bass layout','How the board is laid out for guitar and bass. In a band, each player picks their own layout.',{five:['Five lanes','Five coloured lanes, one per fret button.'],six:['Six frets','Three lanes with a black and a white row, like a Guitar Hero Live guitar.']}],
  sMode:['play','Play style','How a keyboard player hits notes. Drums always use tap, and a connected guitar always strums.',{tap:['Tap','Press the lane as the note lands.'],strum:['Strum','Hold the lanes, then strum. The arrow keys also strum.']}],
  sSpeed:['play','Note speed','How fast notes travel down the board. Faster spreads busy parts out so they are easier to read.'],
  sBoard:['play','Note board','The shape of the notes and strike line for guitar and bass. Drums have their own boards below.',{fang:['Fang','Sharp chevron notes in the Strayborn style.'],hex:['Hex core','Hexagon notes with a glowing core.'],pulse:['Pulse','Round notes that pulse with the beat.'],classic:['Classic','Plain round buttons.']}],
  sDrum:['play','Drum board','What the notes run along when you play drums.',{shell:['Drum shell','Look down the inside of a giant wooden drum. Kicks are glowing hoops.'],deck:['Kit deck','A flat board with raised cymbal lanes, for a more classic look.']}],
  sLyr:['play','Lyrics without a singer','Shows the words on screen while anyone plays, even when nobody picked vocals.'],
  sGfx:['gfx','Graphics quality','Full 3D looks best. Light 3D keeps the stage but is easier on slower computers.',{high:['Full 3D','Every light, shadow and detail.'],low:['Light 3D','A lighter stage for slower computers.'],classic:['Classic 2D','The original flat board, no 3D stage.']}],
  sCam:['gfx','Camera','Where the camera looks while you play.',{cine:['Cinematic','Cuts between angles on the band.'],me:['Follow me','Stays on your own character.'],fixed:['Fixed','One steady view of the whole stage.']}],
  sLook:['gfx','Image look','The colour and lighting finish on the 3D stage.',{crisp:['Crisp','Clean and sharp.'],punchy:['Punchy','Stronger colour and contrast.'],film:['Gritty film','Grain and a heavier, filmic grade.'],soft:['Soft glow','The older, softer bloom.']}],
  sUi:['gfx','Menu style','How the menus are dressed.',{stage:['Smoked glass','Dark glass panels over the stage.'],poster:['Gig poster','Paper, ink and stencil type.'],metal:['Brushed metal','Steel panels with a red edge light.']}],
  sFox:['gfx','Character models','Detailed skins for animals that have one (fox and wolf so far). Classic shows the original built characters everywhere.',{on:['Skins','Detailed skin models.'],off:['Classic','The original built characters.']}],
  sVol:['audio','Master volume','Everything: songs, menu music and sound effects.'],
  sMus:['audio','Menu music','Music that plays on the menus.',{'0.7':['On','Normal level.'],'0.35':['Quiet','Half level.'],'1':['Loud','Full level.'],'0':['Off','No menu music.']}],
  sSfx:['audio','Sound effects','The sounds for hits, misses, Voltage and the menus.',{stage:['Stage and amps','Crowd, amps and stage sounds.'],mix:['Stage + electric','Stage sounds with an electric Voltage.'],volt:['Electric','Synth and electric sounds.'],off:['Off','No sound effects.']}],
  sOff:['audio','Audio offset','If notes feel early or late, run the tap test. Bluetooth headphones almost always need it.']};
 const TD={ctl:['Controllers and keys','Connect guitars, drum kits and gamepads, and choose the keyboard keys for one or two players. Controller setups save as soon as you make them.'],mic:['Microphone','Test your microphone and set how quiet a sound it ignores. Pick Vocals as an instrument in any mode to sing.'],save:['Your save','Copy your settings, scores and career to a file, or load one from the desktop app or another computer.']};
 const V={sSpeed:v=>(+v).toFixed(1)+'x',sVol:v=>Math.round(v*100)+'%',sOff:v=>(v>0?'+':'')+v+' ms',vCut:v=>Math.round(v*1000)};
 const DEF={play:{lay:'five',mode:'tap',speed:1,board:'fang',drumBoard:'shell',lyr:true},gfx:{gfx:'high',cam:'cine',look:'crisp',ui:'stage',modfox:'on'},audio:{vol:.85,mus:.7,sfx:'stage',off:0},
  ctl:{keys:['KeyS','KeyD','KeyF','KeyJ','KeyK','Enter','Space','KeyL'],keys2:['Numpad4','Numpad5','Numpad6','NumpadAdd','Numpad0','NumpadEnter','NumpadDecimal','Numpad9']},mic:{gate:.012,echo:true,guide:true,mic:''},save:{}};
 for(const[id,r]of Object.entries(R))if(r[3])PK.NM[id]=r[3];
 const scr=$('setup'),inn=scr.querySelector('.in'),top=inn.querySelector('.top'),h2=top.querySelector('h2'),back=top.querySelector('button');
 h2.textContent='Settings';h2.dataset.k='Options';back.removeAttribute('data-go');back.id='setBack';back.innerHTML=ICON('back')+'<span>Back</span>';
 const nav=document.createElement('nav');nav.className='stabs';nav.setAttribute('role','tablist');nav.setAttribute('aria-label','Settings');
 nav.innerHTML=T.map(([k,n],i)=>`<button role="tab" id="st_${k}" data-t="${k}" aria-selected="${!i}" aria-controls="sp_${k}" tabindex="${i?-1:0}">${ICON(k)}<span>${n}</span></button>`).join('')+'<i class="stInk" aria-hidden="true"></i>';
 const body=document.createElement('div');body.className='sbody';
 body.innerHTML=`<div class="spanes">${T.map(([k,,t])=>`<section class="spane" id="sp_${k}" role="tabpanel" aria-labelledby="st_${k}" data-t="${k}"><h3 class="shd">${t}</h3><div class="slist"></div></section>`).join('')}</div><aside class="sinfo" aria-live="polite"><small id="siK"></small><h3 id="siH"></h3><p id="siP"></p><p id="siO"></p></aside>`;
 const foot=document.createElement('div');foot.className='sfoot';
 foot.innerHTML=`<button class="q" id="setReset">${ICON('reset')}<span>Reset to default</span></button><span id="setState" role="status"></span><button class="go" id="setSave" disabled>${ICON('check')}<span>Save settings</span></button>`;
 const old=[...inn.children].filter(n=>n!==top);top.after(nav,body,foot);
 const pane=k=>body.querySelector(`#sp_${k} .slist`);
 const row=(id)=>{const el=$(id),r=R[id],lab=el.closest('label'),d=document.createElement('label');d.className='srow';d.dataset.k=id;
  d.innerHTML=`<span class="sname">${r[1]}</span><span class="sctl"></span>`;const c=d.querySelector('.sctl');
  if(el.type==='range'){const o=document.createElement('output');o.className='sval';o.id=id+'V';c.append(el,o)}else{const pk=el.nextElementSibling?.classList.contains('pk')?el.nextElementSibling:null;c.append(el);if(pk)c.append(pk)}
  if(id==='sOff'){const x=$('offV').parentNode;x.hidden=true;c.append(x)}
  pane(r[0]).append(d);lab?.remove();return d};
 for(const id of Object.keys(R))row(id);
 // the calibration tap test sits under the offset
 {const w=document.createElement('div');w.className='srow sx';w.dataset.k='sOff';w.innerHTML='<span class="sname">Tap test</span><span class="sctl"></span>';w.querySelector('.sctl').append($('cal'),$('calMsg'));pane('audio').append(w)}
 // whole blocks that keep their own layout
 const blk=(k,n,title)=>{if(!n)return;n.classList.add('sblock');if(title)n.dataset.title=title;pane(k).append(n)};
 blk('ctl',$('gtr'));
 {const k=document.createElement('section');k.className='sblock skeys';const hs=old.flatMap(n=>n.matches?.('h3')||n.matches?.('p')||n.matches?.('.keys')?[n]:[]);k.append(...hs);blk('ctl',k)}
 blk('mic',$('voc'));blk('save',$('svBox'));
 const rules=old.find(n=>/The rules/.test(n.textContent||'')&&n.classList?.contains('note'));if(rules){rules.classList.add('sblock');pane('play').append(rules)}
 // anything else left from the old page (a setting added later) still shows, under Gameplay
 for(const n of old)if(n.isConnected&&!n.closest('.sbody')){const f=n.querySelectorAll?.('input,select,button');if(f?.length){n.classList.add('sblock');pane('play').append(n)}else if(n.tagName!=='STYLE')n.remove()}
 for(const p of body.querySelectorAll('.spane'))p.hidden=p.dataset.t!=='play';
 // tabs
 let tab='play';const ink=nav.querySelector('.stInk');
 const moveInk=()=>{const b=nav.querySelector(`[data-t="${tab}"]`);if(!b||!b.offsetWidth)return;ink.style.width=b.offsetWidth+'px';ink.style.transform=`translateX(${b.offsetLeft}px)`};
 const go=(k,f)=>{tab=k;for(const b of nav.querySelectorAll('[role=tab]')){const on=b.dataset.t===k;b.setAttribute('aria-selected',on);b.tabIndex=on?0:-1;if(on&&f)b.focus()}for(const p of body.querySelectorAll('.spane')){const on=p.dataset.t===k;p.hidden=!on;if(on){p.classList.remove('enter');void p.offsetWidth;p.classList.add('enter')}}moveInk();const r0=body.querySelector(`#sp_${k} .srow`)?.dataset.k;if(r0)info(r0);else tinfo(k)};
 nav.onclick=e=>{const b=e.target.closest('[data-t]');if(b)go(b.dataset.t)};
 nav.onkeydown=e=>{const d={ArrowLeft:-1,ArrowRight:1}[e.code];if(!d)return;e.preventDefault();const i=T.findIndex(t=>t[0]===tab);go(T[(i+d+T.length)%T.length][0],1)};
 addEventListener('keydown',e=>{if(cur!=='setup'||G||grab!=null||calT||$('sDlg'))return;if(e.code==='PageDown'||e.code==='PageUp'||(e.code==='Tab'&&e.ctrlKey)){e.preventDefault();const i=T.findIndex(t=>t[0]===tab),d=e.code==='PageUp'||e.shiftKey?-1:1;go(T[(i+d+T.length)%T.length][0])}else if(e.code==='Escape'){e.preventDefault();leave()}},true);
 addEventListener('resize',moveInk);
 // description panel follows the mouse and keyboard focus
 const info=id=>{const r=R[id];if(!r)return;const el=$(id),o=r[3]?.[el.value];$('siK').textContent=T.find(t=>t[0]===r[0])[1];$('siH').textContent=r[1];$('siP').textContent=r[2];$('siO').innerHTML=o?`<b>${esc(o[0])}</b> ${esc(o[1])}`:'';$('siO').hidden=!o};
 const tinfo=k=>{const d=TD[k];if(!d)return;$('siK').textContent=T.find(t=>t[0]===k)[1];$('siH').textContent=d[0];$('siP').textContent=d[1];$('siO').hidden=true};
 body.addEventListener('pointerover',e=>{const r=e.target.closest('.srow');if(r)info(r.dataset.k)});body.addEventListener('focusin',e=>{const r=e.target.closest('.srow');if(r)info(r.dataset.k)});
 body.addEventListener('change',e=>{const r=e.target.closest('.srow');if(r)info(r.dataset.k);vals()});body.addEventListener('input',vals);
 function vals(){for(const id of Object.keys(V)){const o=$(id+'V');if(o)o.textContent=V[id]($(id).value)}}
 // Save and Reset: hold writes while on this screen; controller setups still save right away
 const realSave=save;let snap=null,hold=false;
 const clone=o=>JSON.parse(JSON.stringify(o)),key=o=>JSON.stringify(Object.keys(o).filter(k=>k!=='maps'&&k!=='kinds'&&o[k]!==undefined).sort().map(k=>[k,o[k]])),same=()=>key(S.set)===key(snap);
 save=function(){if(!hold||cur!=='setup')return realSave();const live=S.set;for(const k of['maps','kinds'])if(live[k]!==undefined)snap[k]=live[k];S.set={...snap};try{realSave()}finally{S.set=live}mark()};
 for(const el of document.querySelectorAll('input,select'))if(el.onchange===realSave||el.oninput===realSave){if(el.onchange===realSave)el.onchange=()=>save();if(el.oninput===realSave)el.oninput=()=>save()}
 const mark=()=>{const d=hold&&!same();$('setSave').disabled=!d;scr.classList.toggle('dirty',d);$('setState').textContent=d?'Unsaved changes':''};
 const apply=()=>{try{UI.style()}catch(e){}if(typeof master!=='undefined'&&master)master.gain.value=S.set.vol;setup();vals();mark()};
 const commit=()=>{snap=clone(S.set);realSave();mark();$('setState').textContent='Saved';scr.classList.remove('saved');void scr.offsetWidth;scr.classList.add('saved')};
 const revert=()=>{const m=S.set.maps,kd=S.set.kinds;for(const k of Object.keys(S.set))delete S.set[k];Object.assign(S.set,clone(snap));if(m!==undefined)S.set.maps=m;else delete S.set.maps;if(kd!==undefined)S.set.kinds=kd;apply()};
 $('setSave').onclick=commit;
 function dlg(h,p,acts){const d=document.createElement('div');d.id='sDlg';d.setAttribute('role','dialog');d.setAttribute('aria-modal','true');d.innerHTML=`<div class="sdl"><h3>${h}</h3><p>${p}</p><div class="tabs">${acts.map((a,i)=>`<button data-i="${i}" class="${a[2]||''}">${a[0]}</button>`).join('')}</div></div>`;
  const close=()=>{d.remove();removeEventListener('keydown',k,true)},k=e=>{if(e.code==='Escape'){e.preventDefault();e.stopImmediatePropagation();close()}};addEventListener('keydown',k,true);
  d.onclick=e=>{const i=e.target.closest('[data-i]')?.dataset.i;if(i!=null){close();acts[i][1]?.()}else if(e.target===d)close()};document.body.append(d);d.querySelector('.go,button')?.focus()}
 $('setReset').onclick=()=>{const n=T.find(t=>t[0]===tab)[1];
  dlg('Reset to default?',`Put the ${n.toLowerCase()} settings back the way they started, or reset every setting. Controller setups stay. Nothing is saved until you press Save settings.`,
   [[`Reset ${n}`,()=>{Object.assign(S.set,clone(DEF[tab]));apply()},'go'],['Reset everything',()=>{for(const k of Object.keys(DEF))Object.assign(S.set,clone(DEF[k]));apply()}],['Cancel',null,'q']])};
 function leave(){if(!hold||same()){hold=false;return show('home')}
  dlg('Save your changes?','You changed some settings and haven\u2019t saved them.',[['Save and go back',()=>{commit();hold=false;show('home')},'go'],['Discard changes',()=>{revert();hold=false;show('home')}],['Keep editing',null,'q']])}
 back.onclick=leave;
 // entering the screen takes a snapshot; leaving any other way (loading a save file) stops holding
 const _setup=setup;setup=function(){_setup();if(cur==='setup'&&!hold){hold=true;snap=clone(S.set)}vals();mark();requestAnimationFrame(moveInk)};
 const _show=show;show=function(n){if(n!=='setup'&&hold&&cur==='setup'&&!same())revert();if(n!=='setup')hold=false;return _show(n)};
 info('sLay');vals();
 return{get snap(){return snap},go,get tab(){return tab},pin(k){if(hold)snap[k]=S.set[k]},get dirty(){return hold&&!same()},leave,DEF}})();

/* ---------- home and screen headers: icons on the main buttons, a small kicker over each title ---------- */
{const ic={career:'star',quick:'go',setlist:'list',songs:'note',setup:'set'};
 for(const b of document.querySelectorAll('#home .plate button')){const k=b.dataset.go,n=ic[k]||(b.id==='quitB'||/quit/i.test(b.textContent)?'power':'');if(k==='setup')b.textContent='Settings';if(n&&!b.querySelector('.ic')){const t=b.textContent;b.innerHTML=ICON(n)+'<span></span>';b.querySelector('span').textContent=t}}
 const _home=home;home=function(){_home();const b=$('bCareer');if(!b.querySelector('.ic')){const t=b.textContent;b.innerHTML=ICON('star')+'<span></span>';b.querySelector('span').textContent=t}};
 for(const[id,k]of[['quick','Play'],['setlist','Play'],['songs','Library'],['lyrics','Library']]){const h=document.querySelector(`#${id} .top h2`);if(h)h.dataset.k=k}
 const bk=r=>{for(const b of r.querySelectorAll?.('.top button.q')||[])if(!b.querySelector('.ic')&&/^Back$/.test(b.textContent.trim()))b.innerHTML=ICON('back')+'<span>Back</span>'};bk(document);
 new MutationObserver(m=>{if(G)return;for(const x of m)for(const n of x.addedNodes)if(n.nodeType===1)bk(n.parentNode||n)}).observe(document.body,{childList:true,subtree:true})}
