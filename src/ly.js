/* ---------- lyrics: read, find, time and place the words ---------- */
const stamp=t=>{t=Math.max(0,t);const c=Math.round(t*100);return`[${String(c/6000|0).padStart(2,'0')}:${String((c/100|0)%60).padStart(2,'0')}.${String(c%100).padStart(2,'0')}]`};
const secs=(m,s)=>+m*60+ +String(s).replace(':','.');
function parseLy(x){const L=[];let off=0,timed=false;for(let r of String(x||'').replace(/\r/g,'').split('\n')){r=r.trim();const o=/^\[offset:\s*([+-]?\d+)\]/i.exec(r);if(o){off=+o[1]/1e3;continue}
  const ts=[];let m;while(m=/^\[(\d{1,3}):(\d{1,2}(?:[.:]\d{1,3})?)\]\s*/.exec(r)){ts.push(secs(m[1],m[2]));r=r.slice(m[0].length)}
  if(!ts.length&&/^\[[^\]]*\]$/.test(r))continue; // [Chorus], [ar:...]
  let w=null;if(/<\d+:\d/.test(r)){w=[];const q=/<(\d+):(\d+(?:[.:]\d+)?)>([^<]*)/g;while(m=q.exec(r))if(m[3].trim())w.push({t:secs(m[1],m[2]),w:m[3].trim()});r=r.replace(/<[\d:.]+>/g,'').replace(/\s+/g,' ').trim()}
  if(ts.length){timed=true;ts.forEach((t,i)=>L.push({t:t-off,s:r,w:w&&!i?w.map(a=>({t:a.t-off,w:a.w})):null}))}else if(r)L.push({t:null,s:r})}
 return{timed,lines:L}}
const lrcOf=L=>L.map(l=>(l.t==null?'':stamp(l.t))+(l.w?l.w.map(a=>'<'+stamp(a.t).slice(1,-1)+'>'+a.w).join(' '):l.s)).join('\n');
const syl=w=>Math.max(1,(w.toLowerCase().replace(/e\b/,'').match(/[aeiouy\u00c0-\u024f]+/g)||[]).length);
function linesFor(id,pl){const h=SONGS.some(s=>s.id===id&&!s.an),out=[];
 if(h){let k=-1,l,open=false;for(const n of pl.ev.v){if(n.ph!==k){k=n.ph;l={t:n.t,e:0,w:[]};out.push(l);open=false}const y=n.w.replace(/-$/,'');if(open){const q=l.w.at(-1);q.w+=y;q.e=n.t+n.d}else l.w.push({t:n.t,e:n.t+n.d,w:y});open=n.w.endsWith('-');l.e=n.t+n.d}for(const l of out)l.s=l.w.map(a=>a.w).join(' ');return out}
 const m=mine.find(x=>x.id===id),P=m?.ly?parseLy(m.ly):null;if(!P?.timed)return out;const A=P.lines.filter(l=>l.t!=null).sort((a,b)=>a.t-b.t),V=pl.ev.v||[];
 A.forEach((l,i)=>{if(!l.s)return;const ws=l.s.split(/\s+/),sy=ws.map(syl),tot=sy.reduce((a,b)=>a+b,0),e=Math.min((A[i+1]?.t??1e9)-.05,l.t+Math.max(2,tot*.36+.8),pl.dur);if(e<=l.t)return;
  let W;if(l.w?.length)W=l.w.map((a,j)=>({t:a.t,w:a.w,e:l.w[j+1]?.t??e}));else{const N=V.filter(n=>n.t>l.t-.25&&n.t<e),fit=N.length>=ws.length*.6;let c=0;W=ws.map((w,j)=>{const f=c/tot;c+=sy[j];let t=l.t+(e-l.t)*f*.92;if(fit){const g=f*N.length,k=Math.min(N.length-1,g|0);t=Math.max(l.t-.1,N[k].t+(g-k)*N[k].d)}return{t,w}});W.forEach((a,j)=>a.e=W[j+1]?.t??e)}
  out.push({t:l.t,e,s:l.s,w:W})});return out}
// tags inside MP3 and FLAC files
function tagsOf(ab){const b=new Uint8Array(ab),v=new DataView(ab),o={},td=(e,a,z)=>new TextDecoder(e).decode(b.subarray(a,z));try{
 if(td('latin1',0,3)==='ID3'){const V=b[3],ss=i=>b[i]<<21|b[i+1]<<14|b[i+2]<<7|b[i+3],end=Math.min(b.length,10+ss(6));let p=10;if(b[5]&64)p+=V===4?ss(10):v.getUint32(10)+4;
  const enc=['latin1','utf-16','utf-16be','utf-8'],zero=(e,i)=>{if(e===1||e===2){while(i<end&&(b[i]||b[i+1]))i+=2;return[i,i+2]}while(i<end&&b[i])i++;return[i,i+1]};
  while(p+10<end&&b[p]){const id=td('latin1',p,p+4),n=V===4?ss(p+4):v.getUint32(p+4),a=p+10,z=Math.min(end,a+n);if(n<=0)break;const e=b[a],E=enc[e]||'latin1',tx=(i,j)=>td(E,i,j).replace(/^\ufeff|\0+$/g,'');
   if(id==='TIT2')o.t=tx(a+1,z).trim();if(id==='TPE1')o.a=tx(a+1,z).trim();if(id==='USLT'&&!o.ly)o.ly=tx(zero(e,a+4)[1],z);
   if(id==='SYLT'&&b[a+4]===2&&b[a+5]<=1){let i=zero(e,a+6)[1];const L=[];while(i<z-4){const[q,r]=zero(e,i),s=tx(i,q),t=v.getUint32(r)/1e3;i=r+4;if(!L.length||/^\s*\n/.test(s)||L.br)L.push({t,s:''});L.br=/\n\s*$/.test(s);L.at(-1).s+=s.replace(/\n/g,'');L.n=(L.n||0)+/\n/.test(s);(L.raw??=[]).push({t,s:s.trim()})}if(L.length)o.ly=lrcOf(L.n?L.map(l=>({t:l.t,s:l.s.trim()})):L.raw)}
   p=z}}
 else if(td('latin1',0,4)==='fLaC'){let p=4;for(;;){const h=b[p],n=b[p+1]<<16|b[p+2]<<8|b[p+3];p+=4;if((h&127)===4){let q=p+4+v.getUint32(p,true);const c=v.getUint32(q,true);q+=4;for(let i=0;i<c;i++){const l=v.getUint32(q,true),s=td('utf-8',q+4,q+4+l),k=s.slice(0,s.indexOf('=')).toUpperCase(),x=s.slice(s.indexOf('=')+1);q+=4+l;if(k==='TITLE')o.t=x;if(k==='ARTIST')o.a=x;if(k==='SYNCEDLYRICS'||(k==='LYRICS'||k==='UNSYNCEDLYRICS')&&!o.ly)o.ly=x}}p+=n;if(h&128||p+4>b.length)break}}}catch(e){}
 if(o.ly&&!parseLy(o.ly).lines.length)delete o.ly;return o}
// online lookup: sends only the title and artist
const tidy=s=>s.replace(/\s*[([][^)\]]*(official|video|audio|lyric|remaster|visuali[sz]er|explicit|\bhd\b|\bhq\b|4k)[^)\]]*[)\]]/ig,'').replace(/\s+(feat|ft)\.?\s.*$/i,'').trim();
async function seek(m){const t=tidy(m.t),a=m.a==='Unknown artist'?'':m.a,get=async q=>{const c=new AbortController(),k=setTimeout(()=>c.abort(),15000);try{const r=await fetch('https://lrclib.net/api/search?'+new URLSearchParams(q),{signal:c.signal});if(!r.ok)throw Error('busy');return await r.json()}finally{clearTimeout(k)}};
 let R;try{R=await get(a?{track_name:t,artist_name:a}:{track_name:t});if(!R.length&&a)R=await get({q:t+' '+a})}catch(e){throw Error(location.protocol==='file:'?"The lyrics service couldn't be reached. Check your connection and try again.":"This online page can't look up lyrics. Open the downloaded PC copy of the game to search, or paste them here.")}
 const gap=x=>Math.abs((x.duration||0)-m.dur);R=(Array.isArray(R)?R:[]).filter(x=>x.syncedLyrics||x.plainLyrics).sort((x,y)=>gap(x)-gap(y));if(!a)R=R.filter(x=>gap(x)<=2);
 const s=R.find(x=>x.syncedLyrics&&gap(x)<=4);if(s)return{ly:s.syncedLyrics,ok:true};const p=R[0];if(!p)return null;return{ly:p.plainLyrics||parseLy(p.syncedLyrics).lines.map(l=>l.s).filter(Boolean).join('\n'),ok:false}}
const keep=m=>tx('readwrite',s=>s.put(m)).catch(()=>{}),lyState=m=>{if(!m.ly)return'No lyrics yet';const P=parseLy(m.ly);if(!P.timed)return'Lyrics need timing';const n=P.lines.filter(l=>l.t==null).length;return n?`Lyrics part timed, ${n} lines to go`:'Lyrics ready'};
let yId=null,yP=null;const yM=()=>mine.find(x=>x.id===yId);
function lyrics(id){yId=id;const m=yM();if(!m)return show('songs');show('lyrics');$('yName').textContent=m.t+', '+m.a;$('yText').value=m.ly||'';yUI()}
function yUI(msg){const m=yM(),P=parseLy($('yText').value),any=P.lines.length>0,rec=yP?.rec;$('yMsg').textContent=msg||(!any?'Find them online, open a lyrics file, or paste the words below.':lyState({ly:$('yText').value})+(P.timed?'.':'. Press Time each line and tap along.'));$('yPlay').textContent=yP&&!rec?'Stop':'Preview';$('yPlay').disabled=!P.timed||!!rec;$('yRec').textContent=rec?'Stop timing':'Time each line';$('yRec').disabled=!any||!!yP&&!rec;$('yTap').hidden=$('yUndo').hidden=!rec;$('yEarly').hidden=$('yLate').hidden=!P.timed||!!rec;$('yText').readOnly=!!yP;$('yStage').hidden=!yP}
function yStore(){const m=yM();if(!m)return;const v=$('yText').value.trim();if(v)m.ly=v;else delete m.ly;keep(m)}
function yStop(msg){if(!yP)return;try{yP.src.stop()}catch(e){}cancelAnimationFrame(yP.raf);if(yP.rec){$('yText').value=lrcOf(yP.L);yStore()}yP=null;if(cur==='lyrics')yUI(msg)}
async function yStart(rec){audio();$('yMsg').textContent='Loading your track.';let r;const id=yId;try{r=await loadBase(id)}catch(e){return yUI("That song couldn't be loaded.")}if(cur!=='lyrics'||yId!==id||yP)return;
 let L=parseLy($('yText').value).lines,i=0,from=0;if(rec){i=L.findIndex(l=>l.t==null);if(i<=0||!L.some(l=>l.t!=null)){L=L.filter(l=>l.s).map(l=>({t:null,s:l.s}));i=0}else from=Math.max(0,(L[i-1].t??0)-3)}else{L=L.filter(l=>l.t!=null).sort((a,b)=>a.t-b.t);from=Math.max(0,(L[0]?.t||0)-3)}
 yP={rec,L,i,mix:r.mix};yFrom(from);yUI(rec?'Press Space, or the big button, the moment each line starts.':'Earlier and Later move every line.');$(rec?'yTap':'yPlay').focus()}
function yFrom(t){if(yP.src){yP.src.onended=null;try{yP.src.stop()}catch(e){}}const s=ac.createBufferSource();s.buffer=yP.mix;s.connect(master);s.start(0,t);yP.src=s;yP.t0=ac.currentTime-t;s.onended=()=>yStop();cancelAnimationFrame(yP.raf);yTick()}
const yPos=()=>ac.currentTime-yP.t0-(ac.outputLatency||0);
function yTick(){if(!yP)return;if(cur!=='lyrics'||G)return yStop();yP.raf=requestAnimationFrame(yTick);const L=yP.L,t=yPos();if(!yP.rec){let k=-1;for(let j=0;j<L.length&&L[j].t<=t;j++)k=j;yP.i=k+1}const a=L[yP.i-1]?.s||'',b=L[yP.i]?.s||'',c=L[yP.i+1]?.s||'';if($('yNow').textContent!==a)$('yNow').textContent=a;const n=b+'\n'+c;if($('yNext').textContent!==n)$('yNext').textContent=n;$('yClock').textContent=mmss(Math.max(0,t))}
function yTapped(){if(!yP?.rec)return;yP.L[yP.i].t=Math.max(yP.i?(yP.L[yP.i-1].t??0)+.05:0,yPos()-.08);if(++yP.i>=yP.L.length)yStop('All lines timed. Press Preview to check them.')}
$('yTap').onclick=e=>{if(!e.detail)yTapped()};$('yTap').onpointerdown=e=>{e.preventDefault();yTapped()};
addEventListener('keydown',e=>{if(cur==='lyrics'&&yP?.rec&&(e.code==='Space'||e.code==='Enter')&&e.target.id!=='yUndo'&&e.target.id!=='yRec'){e.preventDefault();e.stopImmediatePropagation();if(!e.repeat)yTapped()}},true);
$('yUndo').onclick=()=>{const t=Math.max(0,yPos()-5);while(yP.i>0&&yP.L[yP.i-1].t>t)yP.L[--yP.i].t=null;yFrom(t);$('yTap').focus()};
$('yPlay').onclick=()=>yP?yStop():yStart(false);$('yRec').onclick=()=>yP?yStop():yStart(true);
const shift=d=>{const mv=l=>({...l,t:l.t==null?null:Math.max(0,l.t+d),w:l.w?.map(a=>({...a,t:Math.max(0,a.t+d)}))});$('yText').value=lrcOf(parseLy($('yText').value).lines.map(mv));if(yP)yP.L=yP.L.map(mv);yStore();$('yMsg').textContent='Moved every line '+(d<0?'earlier':'later')+' by a tenth of a second.'};
$('yEarly').onclick=()=>shift(-.1);$('yLate').onclick=()=>shift(.1);$('yText').onchange=()=>{yStore();yUI()};$('yText').oninput=()=>yUI();
$('yFind').onclick=async()=>{const m=yM(),b=$('yFind');if(yP)yStop();b.disabled=true;$('yMsg').textContent='Looking for '+m.t+'.';let msg;try{const r=await seek(m);if(yId===m.id){if(r){m.ly=r.ly;keep(m);$('yText').value=m.ly;msg=r.ok?'Found timed lyrics. Press Preview to check them.':'Found the words, but not timed to this recording. Press Time each line and tap along.'}else msg='No lyrics were found. Check the title and artist in My songs, or paste the words below.'}}catch(e){msg=e.message}b.disabled=false;if(yId===m.id)yUI(msg)};
$('yOpen').onclick=()=>$('yFile').click();$('yFile').onchange=async e=>{const f=e.target.files[0];e.target.value='';if(!f)return;if(yP)yStop();$('yText').value=await f.text();yStore();yUI()};
$('lyAll').onclick=async()=>{const L=mine.filter(m=>!m.ly),b=$('lyAll');if(!L.length)return toast('Every song already has lyrics.');b.disabled=true;let ok=0,part=0,no=0;try{for(const m of L){b.textContent=`Looking up ${ok+part+no+1} of ${L.length}`;const r=await seek(m);if(!r)no++;else{m.ly=r.ly;keep(m);r.ok?ok++:part++}await new Promise(r=>setTimeout(r,300))}toast(`${ok} ready, ${part} need timing, ${no} not found.`)}catch(e){toast(e.message)}b.disabled=false;b.textContent='Find lyrics for all my songs';if(cur==='songs')songs()};
// on-screen words when nobody is singing
const lyOn=()=>!!G?.ly?.length&&!G.vx&&S.set.lyr!==false;
function words(c,t){const L=G.ly;let k=-1;for(let i=0;i<L.length&&L[i].t<=t+.15;i++)k=i;let a=L[k];const b=L[k+1];if(a&&t>a.e+1.2)a=null;const nx=b&&(a||b.t-t<5*G.rate)?b:null;if(!a&&!nx)return;
 const sm=W<700,band=G.P.length>1,y=band?strip()+6:sm?Hh*.36:8,h=sm?62:82,mw=band?W:sm?W-90:Math.min(W-780,900),x=W/2;c.lineJoin='round';
 const fit=(s,px)=>{c.font=`700 ${px}px Barlow,sans-serif`;const w=c.measureText(s).width,q=mw-28;if(w>q)c.font=`700 ${Math.max(10,px*q/w)}px Barlow,sans-serif`;return c.measureText(s).width};c.textBaseline='alphabetic';c.textAlign='left';
 if(a){let p=x-fit(a.s,sm?20:28)/2;const sp=c.measureText(' ').width;for(const w of a.w){txt(c,w.w,p,y+h*.46,w.t<=t?'#ffd21a':'#fff',6);p+=c.measureText(w.w).width+sp}}
 if(nx){const w=fit(nx.s,sm?15:19);txt(c,nx.s,x-w/2,y+h*.83,'#b9c2da',5)}}

