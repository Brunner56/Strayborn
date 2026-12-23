s=open('orig.html',encoding='utf8').read()
R=lambda f:open(f,encoding='utf8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
def between(a,b,new):
    global s
    i=s.index(a); j=s.index(b,i); s=s[:i]+new+s[j:]
# --- engine blocks
between('/* ---------- game ---------- */','/* ---------- painting ---------- */',R('game.js'))
between('/* ---------- guitar controller ---------- */','/* ---------- career ---------- */',R('ctl.js'))
between("const geo=()=>","function scene(",R('geo.js'))
between("function frame(){","function rr(c",R('draw.js'))
import os,base64,json
# the single HTML carries its music inside; the desktop app sets MUSIC_FILES=1 and ships the MP3s next to it
MD='music';TR=[[os.path.splitext(f)[0].replace('_',' '),'music/'+f if os.environ.get('MUSIC_FILES') else 'data:audio/mpeg;base64,'+base64.b64encode(open(os.path.join(MD,f),'rb').read()).decode()] for f in sorted(os.listdir(MD)) if f.lower().endswith('.mp3')] if os.path.isdir(MD) else []
GD={d:{os.path.splitext(f)[0]:base64.b64encode(open(os.path.join('models',d,f),'rb').read()).decode() for f in sorted(os.listdir(os.path.join('models',d))) if f.endswith('.glb')} for d in sorted(os.listdir('models')) if os.path.isdir(os.path.join('models',d))} if os.path.isdir('models') else {}
print('models:',{k:list(v) for k,v in GD.items()})
print('menu tracks:',[t[0] for t in TR])
# menu music that also ships as playable songs: charts/<same name as the mp3>.json, made by tools/charts
CD='charts';OST={os.path.splitext(f)[0].replace('_',' '):json.load(open(os.path.join(CD,f))) for f in sorted(os.listdir(CD)) if f.endswith('.json')} if os.path.isdir(CD) else {}
print('playable menu tracks:',list(OST))
OSTJS='const OST='+json.dumps(OST,separators=(',',':'))+';\n'+R('ost.js')
# --- festival backdrops: packed inside the single HTML, shipped as files next to it in the desktop app
BD='backdrops';BK=[BD+'/'+f if os.environ.get('MUSIC_FILES') else 'data:image/jpeg;base64,'+base64.b64encode(open(os.path.join(BD,f),'rb').read()).decode() for f in ('canyon.jpg','lake.jpg','city.jpg')]
rep("/* ---------- events -> playable chart ---------- */",R('sfx.js')+'const MUSIC='+json.dumps(TR)+';\n'+OSTJS+R('music.js')+R('vox.js')+R('dsp.js')+'const BACKDROPS='+json.dumps(BK)+';\n'+R('fest.js')+"/* ---------- events -> playable chart ---------- */")
# --- state
rep("PART={g:'Guitar',b:'Bass',d:'Drums'}","PART={g:'Lead guitar',r:'Rhythm guitar',b:'Bass',d:'Drums',v:'Vocals'}")
rep("'Space','KeyL'],lay:","'Space','KeyL'],keys2:['Numpad4','Numpad5','Numpad6','NumpadAdd','Numpad0','NumpadEnter','NumpadDecimal','Numpad9'],gate:.012,lay:")
# --- plan: vocals
rep("return{ev,beats,dur:T+16*st+1.2,bpm:s.bpm}}","return{id:s.id,ev,beats,dur:T+16*st+1.2,bpm:s.bpm}}")
rep("ev={g:[],b:[],d:[],r:[]},beats=[];let bar=0;","ev={g:[],b:[],d:[],r:[],v:[]},beats=[];let bar=0,vi=0,vp=0;")
rep("for(const[n,bars,ch,g,l,b,d]of s.sec){for(let k=0;","for(const[n,bars,ch,g,l,b,d]of s.sec){const vl=VOX[s.id]?.[n];if(vl)for(let j=0;j<bars/2;j++)sing(s,n,vl[(n==='Verse'?vi++:j)%vl.length],bar+2*j,ch[2*j%ch.length],ch[(2*j+1)%ch.length],st,ev.v,vp++,j%2);\n  for(let k=0;")
# --- bass lines written for each house song (bass.js) in place of one pattern a section
rep("const SONGS=[\n",R('bass.js')+"const SONGS=[\n")
rep("const pent=s.sc?[0,2,4,7,9]:[0,3,5,7,10];\n const len=","const pent=s.sc?[0,2,4,7,9]:[0,3,5,7,10],low=c=>c>7?c-12:c,CH=s.sec.flatMap(([,n,c])=>Array.from({length:n},(_,k)=>c[k%c.length])),seen={};\n const len=")
rep("for(let k=0;k<bars;k++,bar++){","seen[n]=(seen[n]||0)+1;const BL=B[s.id][n+' '+seen[n]]||B[s.id][n];for(let k=0;k<bars;k++,bar++){")
rep("bp=B[b];","bp=BL[k%BL.length],maj=(s.sc?[0,5,7]:[1,3,8,10]).includes(c),nx=CH[bar+1]??0,into=nx===c?7:low(nx)-low(c)===1||s.root+low(nx)<37?low(nx)-low(c)+2:low(nx)-low(c)-1,deg={o:0,3:maj?4:3,4:s.sc&&c===5?6:5,5:7,6:maj?9:10,8:12,a:into};")
rep("if(/[o58]/.test(bp[i]))ev.b.push({t,p:s.root-12+(c>7?c-12:c)+(bp[i]==='5'?7:bp[i]==='8'?12:0),","if(bp[i]!=='-')ev.b.push({t,p:s.root-12+low(c)+deg[bp[i]],")
# VOX must exist before SONGS durations are planned: move words+sing up
i=s.index("/* ---------- vocals: words"); j=s.index("function croon("); blk=s[i:j]; s=s[:i]+"/* ---------- vocals: the robot singer ---------- */\n"+s[j:]
rep("/* ---------- built-in songs:",blk+"\n/* ---------- built-in songs:")
# --- charts
between("function chart(pl,part,df,six){","/* ---------- audio ---------- */",R('chart.js')+"""function chartV(pl,df){const V=pl.ev.v||[],out=V.map((e,i)=>({t:e.t,d:e.d,p:e.p,w:e.w,w0:!V[i-1]?.w?.endsWith('-'),l:[0],hit:0,st:0,c:0,ph:e.ph}));let g=null,k=-1;for(const n of out)if(n.ph%4===2){if(n.ph!==k){k=n.ph;g={n:0,h:0,dead:false}}n.v=g;g.n++}return out}

""")
# --- loading
rep("async function loadSong(id,say){if(cache.has(id))return cache.get(id);let r;","""async function loadSong(id,say,sings){const r=await loadBase(id,say);if(sings){if(r.stems&&!r.stems.v){say?.('Warming up the singer');r.stems.v=await DSP.run('croon',[r.plan.ev.v,r.stems.g.length])}
 else if(r.mix&&!r.plan.ev.v){r.plan.ev.v=await melody(r.mix,p=>say?.(`Finding the vocal line, ${Math.round(p*100)}%. This happens once per song.`));const m=mine.find(x=>x.id===id);if(m)tx('readwrite',s=>s.put(m)).catch(()=>{})}}return r}
async function loadBase(id,say){if(cache.has(id))return cache.get(id);let r;""")
# songs added before that existed are listened to again once
rep("r={mix:b,plan:m.an}}","if(!m.an.tn)try{say?.('Listening again for the guitar and bass notes. This happens once per song.');const oc=new OfflineAudioContext(1,Math.ceil(b.duration*22050),22050),sc=oc.createBufferSource();sc.buffer=b;sc.connect(oc.destination);sc.start();m.an=await DSP.run('tones',[(await oc.startRendering()).getChannelData(0).slice(),m.an]);tx('readwrite',s=>s.put(m)).catch(()=>{})}catch(e){console.error(e)}\n  r={mix:b,plan:m.an}}")
rep("if(s)r=await render(s,say);else{","if(s?.an)r=await ostLoad(s,say);else if(s)r=await DSP.run('render',[s],say);else{")
# listening to an upload: the browser resamples it, the worker does the rest
i=s.index("async function analyse(buf,say){");j=s.index("const LAG=-0.005;");A=s[i:j]
h=" const sr=22050,N=1024,H=256,oc=new OfflineAudioContext(1,Math.ceil(buf.duration*sr),sr),sc=oc.createBufferSource();sc.buffer=buf;sc.connect(oc.destination);sc.start();\n const x=(await oc.startRendering()).getChannelData(0),F="
assert A.count(h)==1
A=A.replace(h," const sr=22050,oc=new OfflineAudioContext(1,Math.ceil(buf.duration*sr),sr),sc=oc.createBufferSource();sc.buffer=buf;sc.connect(oc.destination);sc.start();\n return DSP.run('analyseX',[(await oc.startRendering()).getChannelData(0).slice(),buf.duration],say)}\nasync function analyseX(x,dur,say){\n const sr=22050,N=1024,H=256,F=").replace("beats.at(-1)<buf.duration","beats.at(-1)<dur").replace("dur:buf.duration,ev","dur,ev")
# then work out which notes the guitar and bass were on
rA=lambda a,b_:A.replace(a,b_) if A.count(a)==1 else 1/0
A=rA("return{bpm:Math.round(60/sp)","return tones(x,{bpm:Math.round(60/sp)");A=rA("ev:{g:cut(g),b:cut(b),d:cut(d)}}}","ev:{g:cut(g),b:cut(b),d:cut(d)}})}\n"+R('listen.js'))
assert A.count("buf.duration")==2
s=s[:i]+A+s[j:]
# --- lineups in menus
rep("""  <label>Instrument<select id="qPart"><option value="g">Guitar</option><option value="b">Bass</option><option value="d">Drums</option></select></label>
  <label>Difficulty<select id="qDiff"><option value="0">Easy</option><option value="1">Medium</option><option value="2">Hard</option><option value="3">Expert</option><option value="4">HERO</option></select></label>
""","")
rep("""<button class="q" data-go="home">Back</button></div>
 <div class="opts">
  <label>Practice""","""<button class="q" data-go="home">Back</button></div>
 <div id="qCrew"></div><div class="opts">
  <label>Practice""")
rep("""  <label>Instrument<select id="lPart"><option value="g">Guitar</option><option value="b">Bass</option><option value="d">Drums</option></select></label>
  <label>Difficulty<select id="lDiff"></select></label>
""","")
rep("""<button class="q" data-go="home">Back</button></div>
 <div class="opts">
  <label>Random""","""<button class="q" data-go="home">Back</button></div>
 <div id="lCrew"></div><div class="opts">
  <label>Random""")
rep("<main id=\"quick\"","""<style>
.crew{background:var(--teal);border-radius:12px;padding:16px 18px;margin-bottom:14px;display:grid;gap:14px}
.cnt{display:flex;gap:8px;align-items:center;flex-wrap:wrap}.cnt span{font-weight:700;font-size:18px;margin-right:8px}.cnt button{min-width:46px;padding:8px 12px;font-size:18px}.cnt .on{background:var(--tang)}
.mem{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(150px,100%),1fr));gap:10px 14px;align-items:end;border-left:6px solid var(--pc);padding-left:14px}.mem>b{align-self:center;font:400 21px/1 Shrikhand,Georgia,serif}.mem label{color:#d9e9e0}.mem select:disabled{opacity:1;color:var(--mut)}
.warn{color:#ffd9b8}
</style>
<main id="quick\"""")
rep("$('lDiff').innerHTML=DIFF.map((d,i)=>`<option value=\"${i}\">${d}</option>`).join('');$('lPart').value=s.part;$('lDiff').value=s.diff;","lineup($('lCrew'),S.set);")
rep("$('lPart').onchange=e=>{S.set.part=e.target.value;save()};$('lDiff').onchange=e=>{S.set.diff=+e.target.value;save()};","")
rep("const k=o.song+o.part+o.diff+tag();if(!r.fail&&(","const k=o.song+crewKey(o.crew);if(!r.fail&&(")
rep("const{part,diff,nofail}=S.set,rs=[],end=()=>setEnd(L,rs,part,diff)","const{nofail}=S.set,crew=line(S.set),rs=[],end=()=>setEnd(L,rs,crew)")
rep("const o={song:L[i],part,diff,nofail,","const o={song:L[i],crew,nofail,")
rep("function setEnd(L,rs,part,diff){","function setEnd(L,rs,crew){")
rep("${PART[part]}, ${DIFF[diff]}</p>","${crewTxt(crew)}</p>")
rep("const tag=()=>S.set.lay==='six'&&S.set.part!=='d'?'x':'';\n","")
rep("S.best[id+S.set.part+S.set.diff+tag()]","S.best[id+crewKey(line(S.set))]")
rep("${mmss(x.dur)}</small></div><div>${bestOf(x.id)}","${mmss(x.dur)}${hasLy(x.id)?'':' · No lyrics, mic off'}</small></div><div>${bestOf(x.id)}")
rep("$('qPart').value=s.part;$('qDiff').value=s.diff;$('qNofail')","lineup($('qCrew'),s,qRows);$('qNofail')")
rep("\n const li=a=>a.map","qRows()}\nfunction qRows(){\n const li=a=>a.map")
rep("for(const[i,k]of[['qPart','part'],['qDiff','diff']])$(i).onchange=e=>{S.set[k]=k==='diff'?+e.target.value:e.target.value;save();quick()};","")
rep("<div>${bestOf(x.id)}</div><button class=\"go\" data-play","<div>${bestOf(x.id)}</div><button data-prac=\"${esc(x.id)}\">Practice</button><button class=\"go\" data-play")
rep("$('qList').onclick=e=>{const id=e.target.dataset?.play;","$('qList').onclick=e=>{const pr=e.target.dataset?.prac;if(pr)return practice(pr);const id=e.target.dataset?.play;")
rep("song:id,part:S.set.part,diff:S.set.diff,rate","song:id,crew:line(S.set),rate")
rep("const k=id+o.part+o.diff+tag();","const k=id+crewKey(o.crew);")
rep("· ${PART[o.part]}, ${DIFF[o.diff]}</p>${star(r.stars,r.fc)}</div>","· ${o.crew.length>1?o.crew.length+' players':crewTxt(o.crew)}</p>${star(r.stars,r.fc)}</div>")
rep("<div><b>${r.fires}</b>Voltage fired</div></div><p>${esc(extra)}","<div><b>${r.fires}</b>Voltage fired</div></div>${r.ps.length>1?r.ps.map((p,i)=>`<div class=\"row\" style=\"border-left:6px solid ${PC[i]};padding-left:14px\"><div><b>${PART[p.part]}</b><small>${DIFF[p.diff]} · ${p.hits} of ${p.tot} notes · longest streak ${p.max}</small></div><b>${Math.floor(p.acc*100)}%</b><b>${p.score.toLocaleString()}</b></div>`).join(''):''}<p>${esc(extra)}")
# --- setup page
between('<section id="gtr">','</section>','''<section id="gtr"><h3>Controllers</h3><p id="gMsg" role="status"></p><div id="gList"></div><div class="tabs"><button class="go" id="gPass" hidden>My controller doesn't have this</button><button class="q" id="gSkip" hidden>Cancel setup</button><button id="gCon">Connect a Guitar Hero Live guitar</button><button id="gMidi">Connect MIDI drums</button></div><p>Connect one per player. Two Guitar Hero Live guitars need two receivers: connect them one at a time.</p>''')
i=s.index("#neck{display:grid"); j=s.index("#gtr .tabs{margin:0}</style>"); s=s[:i]+""".neck{display:flex;gap:6px;background:#6b3c22;padding:8px;border-radius:8px}.neck.six{display:grid;grid-template-columns:repeat(3,46px)}.neck i{width:34px;height:26px;border-radius:5px;background:#16070b;box-shadow:inset 0 0 0 2px #fbf2df55}.neck.six i{width:auto}.neck.six i:nth-child(n+4){background:#fbf2df}.neck i.on,.neck.six i.on{background:var(--tang)}.neck i.ask{outline:4px solid #57d0ff;outline-offset:1px}#gList .row select{width:auto}#gList{margin-bottom:14px}#gtr .row>div.neck{flex:none}"""+s[j:]
rep('<h3>Keys</h3><p>Select one, then press the key you want.</p><div class="keys" id="keys"></div>','''<section id="voc"><h3>Microphone</h3><p id="vMsg" role="status">Test it here, then pick Vocals as an instrument in any mode.</p>
  <div class="two"><div><button id="vTest">Test the microphone</button><div class="bar lv"><i id="vLvl"></i><em id="vGate"></em></div><p id="vNote">Sing a steady note and its name shows here.</p></div>
  <div><label>Microphone<select id="vDev"><option value="">Browser's default</option></select></label><label>Ignore sounds quieter than<input type="range" id="vCut" min="0.002" max="0.08" step="0.002"></label><label class="c"><input type="checkbox" id="vEcho">Music plays through speakers (filters it out of the mic)</label><label class="c"><input type="checkbox" id="vGuide">Guide singer on house band songs</label></div></div></section>
 <style>#voc{background:var(--deep);border-radius:14px;padding:20px;margin-bottom:28px}#voc .two{margin-top:12px}.lv{position:relative;max-width:none;height:18px}.lv em{position:absolute;top:0;bottom:0;width:3px;background:#fff}#vNote{font-size:19px}</style>
 <h3>Keys</h3><p>Select one, then press the key you want.</p><div class="keys" id="keys"></div><h3>Second player's keys</h3><p>For two people on one keyboard.</p><div class="keys" id="keys2"></div>''')
rep("function drawKeys(){$('keys').innerHTML=S.set.keys.map((k,i)=>`<button data-k=\"${i}\" class=\"${grab===i?'on':''}\">${grab===i?'Press':esc(kn(k))}<small>${KL[i]}</small></button>`).join('')}","function drawKeys(){for(const[id,K,o]of[['keys',S.set.keys,0],['keys2',S.set.keys2,8]])$(id).innerHTML=K.map((k,i)=>`<button data-k=\"${i+o}\" class=\"${grab===i+o?'on':''}\">${grab===i+o?'Press':esc(kn(k))}<small>${KL[i]}</small></button>`).join('')}")
rep("$('keys').onclick=e=>{","$('keys').onclick=$('keys2').onclick=e=>{")
rep("const kn=k=>k.replace(/^Key|^Digit/,'')","const kn=k=>k.replace(/^Key|^Digit/,'').replace('NumpadAdd','Num +').replace('NumpadDecimal','Num .').replace('Numpad','Num ')")
rep("$('offV').textContent=S.set.off}\n$('sLay')","$('offV').textContent=S.set.off;vocUI()}\n"+r"""async function vocUI(){const s=S.set;$('vCut').value=s.gate;$('vGate').style.left=Math.min(98,Math.sqrt(s.gate*4)*100)+'%';$('vEcho').checked=s.echo!==false;$('vGuide').checked=s.guide!==false;if(micGone())$('vMsg').textContent=NOMIC;
 try{const a=(await navigator.mediaDevices.enumerateDevices()).filter(d=>d.kind==='audioinput'&&d.deviceId&&d.deviceId!=='default'&&d.deviceId!=='communications');$('vDev').innerHTML='<option value="">Browser\'s default</option>'+a.map(d=>`<option value="${esc(d.deviceId)}">${esc(d.label||'Microphone')}</option>`).join('');$('vDev').value=s.mic||'';if($('vDev').selectedIndex<0)$('vDev').value=''}catch(e){}}
let vRaf=0;const NN=['C','C sharp','D','D sharp','E','F','F sharp','G','G sharp','A','A sharp','B'];
function vStop(){cancelAnimationFrame(vRaf);vRaf=0;$('vTest').textContent='Test the microphone';$('vLvl').style.width=0}
function vTick(){if(cur!=='setup'||G||!mic){vStop();if(!G)micOff();return}vRaf=requestAnimationFrame(vTick);const m=listen();$('vLvl').style.width=Math.min(100,Math.sqrt(mic.lvl*4)*100)+'%';if(m!=null)$('vNote').textContent='Hearing '+NN[(Math.round(m)%12+12)%12]}
$('vTest').onclick=async()=>{if(vRaf){vStop();return micOff()}try{await micOn();$('vMsg').textContent='Listening. Sing, and set the slider so the bar passes the white line only when you do.';$('vTest').textContent='Stop the test';vocUI();vTick()}catch(e){$('vMsg').textContent=e.message}};
const reMic=()=>{save();const on=vRaf;vStop();micOff();if(on)$('vTest').click()};
$('vDev').onchange=e=>{S.set.mic=e.target.value;reMic()};$('vEcho').onchange=e=>{S.set.echo=e.target.checked;reMic()};$('vGuide').onchange=e=>{S.set.guide=e.target.checked;save()};$('vCut').oninput=e=>{S.set.gate=+e.target.value;$('vGate').style.left=Math.min(98,Math.sqrt(S.set.gate*4)*100)+'%'};$('vCut').onchange=save;
$('sLay')""")
rep("if(ctl)$('pBody')","if(ctls.length)$('pBody')")
rep("A connected guitar always strums.","A connected guitar always strums. In a band, each player picks their own layout.")
rep("""If the crowd meter empties, you're booed off.</p></div>""","""If the crowd meter empties, you're booed off.</p><p>In a band, a player whose crowd meter empties is knocked out, and the rest slowly lose the crowd. Anyone who fires Voltage brings them back. If everyone is out, the show's over.</p><p>Singers match the pitch of each bar in any octave. A singer's Voltage fires by itself when it's full, or with the Voltage key if nobody else is using the keyboard.</p></div>""")
rep("<p>Plug in, play your own songs, and drag a band from the garage to the arena.</p>","<p>One to four players on guitar, bass, drums and a real microphone. Play your own songs and drag a band from the garage to the arena.</p>")
rep("writes guitar, bass and drum charts at five difficulties.","writes lead, rhythm, bass and drum charts at five difficulties. The vocal line is worked out the first time someone sings the song.")
rep("<p>Your files stay in this browser","<p>Vocals on your own songs show the tune but not the words. Songs where the singer is clear and centred work best.</p><p>Your files stay in this browser")
rep("Players hit notes on guitar, bass or drums, turn","One to four local players hit notes on lead, rhythm, bass and drums or sing into a microphone, turn")
rep("played in the browser by keyboard or USB guitar,","played in the browser by keyboard, USB guitars, drum kits and gamepads,")
# --- career
rep("""<label>You play<select id="nPart"><option value="g">Guitar</option><option value="b">Bass</option><option value="d">Drums</option></select></label><label>Difficulty<select id="nDiff">${DIFF.map((d,i)=>`<option value="${i}"${i===1?' selected':''}>${d}</option>`).join('')}</select></label></div>""","""</div><div id="nCrew"></div>""")
rep("const x=$('nArt').getContext('2d');","const nc={part:'g',diff:1,n:1};lineup($('nCrew'),nc);const x=$('nArt').getContext('2d');")
rep("part:$('nPart').value,diff:+$('nDiff').value,cash:50","...nc,cash:50")
rep("""<label>You play<select id="ePart">${Object.entries(PART).map(([k,n])=>`<option value="${k}"${k===c.part?' selected':''}>${n}</option>`).join('')}</select></label><label>Difficulty<select id="eDiff">${DIFF.map((d,i)=>`<option value="${i}"${i===c.diff?' selected':''}>${d}</option>`).join('')}</select></label></div>""","""</div><div id="eCrew"></div>""")
rep("$('ePart').onchange=e=>{c.part=e.target.value;save()};$('eDiff').onchange=e=>{c.diff=+e.target.value;save()};","lineup($('eCrew'),c);")
rep("e=[0,.04,.07,.1,.15][c.diff]","L=line(c),e=L.reduce((a,x)=>a+[0,.04,.07,.1,.15][x.diff],0)/L.length")
rep("if(k===0)return{k:'acc',n:.85-e","if(k===0)return{k:'acc',n:Math.round((.85-e)*100)/100")
rep("<div class=\"opts\">${set.map((s,j)=>`<label>Song ${j+1}","<div id=\"bCrew\"></div><div class=\"opts\">${set.map((s,j)=>`<label>Song ${j+1}")
rep("<h3>Promoter's bonus</h3><p>${goal.t} for","<h3>Promoter's bonus</h3><p><span id=\"bGoal\">${goal.t}</span> for")
rep("save();gig(v,c.sets[v],goal)},1]","save();gig(v,c.sets[v],goalFor(v,c))},1]")
rep("['Not tonight',()=>show('career')]]);","['Not tonight',()=>show('career')]]);lineup($('bCrew'),c,()=>$('bGoal').textContent=goalFor(v,c).t);")
rep("const c=S.car,V=VEN[v],rs=[];let saved=false;","const c=S.car,V=VEN[v],rs=[],crew=line(c);let saved=false;")
rep("{song:set[i],part:c.part,diff:c.diff,venue:v,","{song:set[i],crew,venue:v,")
rep("if(cur!=='setup'||G||!mic){vStop();if(!G)micOff();return}","if(cur!=='setup'||G||!mic)return vStop();")
rep("if(vRaf){vStop();return micOff()}","if(vRaf)return vStop();")
rep("function home(){","function home(){if(!G)micOff();")

# ===== lyrics =====
rep("/* ---------- setlists ---------- */",R('ly.js')+"/* ---------- setlists ---------- */")
rep('<main id="setup" class="scr" hidden>','<style>#lyrics textarea{width:100%;min-height:260px;background:var(--deep);color:var(--bone);border:0;border-radius:10px;padding:14px;font:500 16px/1.6 Barlow,sans-serif;box-shadow:inset 0 0 0 2px #f4e3c333;resize:vertical}#yStage{background:var(--teal);border-radius:14px;padding:22px;margin-bottom:18px;text-align:center}#yNow{font-size:26px;font-weight:700;min-height:1.5em;max-width:none;color:#ffc79c}#yNext{white-space:pre-line;font-size:18px;min-height:3em;max-width:none;margin:8px 0 14px}#yTap{font-size:22px;min-height:84px;width:min(100%,420px);touch-action:none}#yMsg{margin-bottom:16px;font-size:18px}</style>\n<main id="lyrics" class="scr" hidden><div class="in">\n <div class="top"><h2>Lyrics</h2><button class="q" data-go="songs">Back</button></div>\n <h3 id="yName"></h3><p id="yMsg" role="status"></p>\n <div class="tabs"><button class="go" id="yFind">Find lyrics online</button><button id="yOpen">Open a lyrics file</button><input type="file" id="yFile" accept=".lrc,.txt,text/plain" hidden></div>\n <div class="tabs"><button id="yRec">Time each line</button><button id="yPlay">Preview</button><button class="q" id="yEarly">Earlier</button><button class="q" id="yLate">Later</button></div>\n <div id="yStage" hidden><small id="yClock"></small><p id="yNow"></p><p id="yNext"></p><button class="go" id="yTap" hidden>This line starts now</button> <button class="q" id="yUndo" hidden>Back 5 seconds</button></div>\n <label>Words, one line per sung line<textarea id="yText" spellcheck="false" placeholder="Paste the words here"></textarea></label>\n <p style="margin-top:12px">Searching sends only the title and artist to lrclib.net, a free community lyrics database. Nothing else leaves this computer.</p>\n</div></main>\n\n<main id="setup" class="scr" hidden>')
rep('<div id="sList"></div>','<div class="tabs"><button id="lyAll">Find lyrics for all my songs</button></div><div id="sList"></div>')
rep('accept="audio/*,.mp3,.wav,.ogg,.flac,.m4a"','accept="audio/*,.mp3,.wav,.ogg,.flac,.m4a,.lrc"')
rep("the first time someone sings the song.","the first time someone sings the song. Lyrics inside the file, or an .lrc file with the same name dropped with it, are picked up too.")
rep("<p>Vocals on your own songs show the tune but not the words. Songs where the singer is clear and centred work best.</p><p>Your files stay in this browser on this computer. They aren't uploaded anywhere.</p>","<p>Press Lyrics on a song to add its words. They show on screen while anyone plays, and the singer sees them under the notes.</p><p>Your files stay in this browser on this computer. Looking up lyrics sends only the title and artist.</p>")
rep('<button class="q" data-del>Remove</button>','<button data-ly>Lyrics</button><button class="q" data-del>Remove</button>')
rep("<small>${x.an.bpm} bpm · ${mmss(x.dur)}</small><button data-ly>","<small>${x.an.bpm} bpm · ${mmss(x.dur)}<br>${lyState(x)}</small><button data-ly>")
rep("$('lyAll').onclick","/**/$('lyAll').onclick")
rep("function songs(){","function songs(){$('lyAll').hidden=!mine.length;")
rep("$('sList').onclick=e=>{","$('sList').onclick=e=>{if('ly'in(e.target.dataset||{}))return lyrics(e.target.closest('[data-id]').dataset.id);")
# adding files: tags and .lrc
rep("let n=0,fails=[];\n for(const f of files){","let n=0,fails=[],words=0;const bn=s=>s.replace(/\\.[^.]+$/,''),nk=s=>s.toLowerCase().replace(/[^\\p{L}\\p{N}]+/gu,''),isLy=f=>/\\.(lrc|txt)$/i.test(f.name),lys=files.filter(isLy);files=files.filter(f=>!isLy(f));\n for(const f of files){")
rep("const ab=await f.arrayBuffer(),b=await","const ab=await f.arrayBuffer(),tg=tagsOf(ab),b=await")
rep("m={id:'u'+Date.now().toString(36)+n,t:i>0?nm.slice(i+3).trim():nm,a:i>0?nm.slice(0,i).trim():'Unknown artist',","m={id:'u'+Date.now().toString(36)+n,fn:nk(bn(f.name)),t:tg.t||(i>0?nm.slice(i+3).trim():nm),a:tg.a||(i>0?nm.slice(0,i).trim():'Unknown artist'),...(tg.ly?{ly:tg.ly}:{}),")
rep(" bar.hidden=true;$('pick').disabled=false;busy=false;"," for(const f of lys){const k=nk(bn(f.name)),m=mine.findLast(m=>m.fn===k||nk(m.t)===k||nk(m.a+m.t)===k),x=await f.text();if(m&&parseLy(x).lines.length){m.ly=x;keep(m);words++}else fails.push(f.name+(m?' has no words in it':\" doesn't match a song name. Open the song's Lyrics page to add it\"))}if(words)songs();\n bar.hidden=true;$('pick').disabled=false;busy=false;")
rep("or add to a career setlist.':'')+","or add to a career setlist.':'')+(words?` Lyrics added to ${words} song${words>1?'s':''}.`:'')+")
# the game
rep("const gear=o.gear||{},devs=assign(crew),P=[];","const gear=o.gear||{},devs=assign(crew),P=[],ly=linesFor(o.song,sg.plan);")
rep("chartV(sg.plan,c.diff)","chartV(sg.plan,c.diff,ly)")
rep("G={o,P,plan:","G={o,P,ly,plan:")
rep("function chartV(pl,df){const V=pl.ev.v||[],","// when an uploaded song has timed words, only the tune under those words is sung: that drops solos the detector mistook for a voice\nfunction chartV(pl,df,ly){let V=pl.ev.v||[];if(ly?.length&&!V[0]?.w){let i=0;const Q=[];for(const e of V){while(i<ly.length&&e.t+e.d/2>ly[i].e+.3)i++;if(i<ly.length&&e.t+e.d/2>ly[i].t-.25)Q.push({...e,ph:i})}if(Q.length>8)V=Q}\n const ")
rep("L?L.y+L.h+(W<1000?76:46):band?strip()+30:H*.2","L?Math.max(H*.42,L.y+L.h+(W<1000?76:46)):band?Math.max(H*.36,strip()+110):H*.4")
rep("if(G.vx)vocals(c,G.vx,t,P);\n","if(G.vx)vocals(c,G.vx,t,P);else if(lyOn())words(c,t);\n")
rep("tx=x+c.measureText(n.w).width}});c.globalAlpha=1;","tx=x+c.measureText(n.w).width}});if(N[0]&&!N[0].w)for(const l of G.ly)if(l.t<t+VIS&&l.e>t-1.5)for(const n of l.w){const a=X(n.t);if(a>W||a<-200)continue;c.fillStyle=t>=n.t&&t<n.e?'#ffb27a':n.e<=t?'#b99a86':'#fff3da';const x=Math.max(a,tx+7);c.fillText(n.w,x,y+h+21);tx=x+c.measureText(n.w).width}c.globalAlpha=1;")
rep('<label>Volume<input type="range" id="sVol"','<label class="c"><input type="checkbox" id="sLyr">Show lyrics when nobody is singing</label>\n  <label>Volume<input type="range" id="sVol"')
rep("$('sVol').value=S.set.vol;","$('sVol').value=S.set.vol;$('sLyr').checked=S.set.lyr!==false;")
rep("$('sMode').onchange=","$('sLyr').onchange=e=>{S.set.lyr=e.target.checked;save()};$('sMode').onchange=")

# ===== 3D =====
rep("let W=0,Hh=0,bgc=null,bgv=-1;","let W=0,Hh=0,bgc=null,bgv=-1;const K=5;")
rep("const K=5;const prj=","const prj=")
rep("function frame(){if(!G",R('sculpt.js')+R('sculpt2.js')+R('sculpt3.js')+R('headfit.js')+R('snap.js')+R('rig.js')+R('poses.js')+R('logo.js')+R('paint.js')+R('gfx.js')+'const BACKART='+json.dumps(['data:image/webp;base64,'+base64.b64encode(open('backart/'+f+'.webp','rb').read()).decode() for f in('wolf','moth','horns','reaper')])+';const GLB_FILES='+json.dumps({k:list(v) for k,v in GD.items()})+(';const GLB_DATA='+json.dumps(GD) if os.environ.get('EMBED_MODELS') else '')+(';const GLB_URLS='+os.environ['MODEL_URLS'] if os.environ.get('MODEL_URLS') else '')+';\n'+R('groom.js')+R('glb.js')+R('drumboard.js')+R('gfx2.js')+"function frame(){if(!G")
rep("p.streak%50===0)shout(p,p.streak+' in a row');","p.streak%50===0){shout(p,p.streak+' in a row');FX('streak',p);X3?.mile(p)}X3?.hit(p,n,l);")
rep("p.streak=0;p.crowd-=[","X3?.miss(p);p.streak=0;p.crowd-=[")
rep("p.fires++;shout(p,'Voltage!');","p.fires++;shout(p,'Voltage!');X3?.volt(p);")
rep("$('load').hidden=true;bg(G.venue);","$('load').hidden=true;X3?.clear();bg(G.venue);")
rep("function scene(c,w,h,v){const V=","function scene(c,w,h,v){if(x3())try{return X3.still(c,w,h,v)}catch(e){console.error(e);X3.trip()}const V=")
rep("scene(x,1120,420,0);player(x,430,350,1.5,1,.2,0);player(x,690,350,1.5,-1,.7,1);","scene(x,1120,420,0);if(!x3()){player(x,430,350,1.5,1,.2,0);player(x,690,350,1.5,-1,.7,1)}")
rep("#cv{width:100%;height:100%;display:block}","#cv{position:absolute;inset:0;width:100%;height:100%;display:block}#gl{position:absolute;inset:0;width:100%;height:100%;display:block}")
# home becomes the live stage
rep("function home(){","let hRaf=0;function hLoop(){hRaf=0;if(cur!=='home'||G)return;const ok=x3();$('home').classList.toggle('live',ok);if(!ok)return;try{X3.home($('hGl'))}catch(e){console.error(e);X3.trip()}hRaf=requestAnimationFrame(hLoop)}\nfunction home(){if(!hRaf)hRaf=requestAnimationFrame(hLoop);")
rep('<main id="home" class="scr">','<main id="home" class="scr"><div id="hGl" aria-hidden="true"></div>')
rep(".grille svg{position:absolute;inset:0;width:100%;height:100%}",""".grille svg{position:absolute;inset:0;width:100%;height:100%}
#hGl{display:none}#home.live{position:relative;min-height:max(100%,600px);height:100%;background:#1b0a14;overflow:hidden}.live #hGl{display:block;position:absolute;inset:0;isolation:isolate;will-change:transform}.live .grille{display:none}.live .head{position:relative;z-index:1;flex:1;align-items:flex-start;align-content:flex-start;pointer-events:none}.live .head h1{font-size:clamp(60px,10vw,132px);text-shadow:0 3px 0 #a8330c,0 6px 0 #7a1f0c,0 9px 0 #4a121c,0 16px 34px #0009;animation:drop .7s cubic-bezier(.2,1.4,.4,1) both}.live .head p{color:#fff3da;background:#2b0a12cc;padding:10px 14px;border-radius:10px;margin-top:14px}.live .plate{background:#f4e3c3f5;position:relative;z-index:1;animation:rise .5s .15s ease-out both}
@keyframes drop{from{transform:translateY(-60px) rotate(-3deg);opacity:0}}@keyframes rise{from{transform:translateY(40px);opacity:0}}@keyframes pop{0%{transform:scale(0) rotate(-40deg)}70%{transform:scale(1.35)}}
.scr:not(#home)>.in{animation:rise .3s ease-out both}button{transition:transform .12s,background .15s,box-shadow .15s}button:not(:disabled):hover{transform:translateY(-2px)}button:not(:disabled):active{transform:translateY(1px) scale(.98)}
.big .stars svg{animation:pop .5s cubic-bezier(.2,1.5,.4,1) both}.big .stars svg:nth-child(2){animation-delay:.15s}.big .stars svg:nth-child(3){animation-delay:.3s}.big .stars svg:nth-child(4){animation-delay:.45s}.big .stars svg:nth-child(5){animation-delay:.6s}
.ven{min-height:230px;transition:transform .2s}.ven:not(.lock):hover{transform:scale(1.012)}""")
rep('<label class="c"><input type="checkbox" id="sLyr">','<label>Graphics<select id="sGfx"><option value="high">Full 3D</option><option value="low">Light 3D, for slower computers</option><option value="classic">Classic 2D</option></select></label>\n  <label>Camera<select id="sCam"><option value="cine">Cinematic, cuts between band angles</option><option value="me">Follow my character</option><option value="fixed">Fixed stage view</option></select></label>\n  <label>Look<select id="sLook"><option value="crisp">Crisp</option><option value="punchy">Punchy</option><option value="film">Gritty film</option><option value="soft">Soft glow (old look)</option></select></label>\n  <label>Menu style<select id="sUi"><option value="stage">Smoked glass</option><option value="poster">Gig poster</option><option value="metal">Brushed metal</option></select></label>\n  <label>Note board<select id="sBoard"><option value="fang">Fang</option><option value="hex">Hex core</option><option value="pulse">Pulse</option><option value="classic">Classic buttons</option></select></label>\n  <label>Drum board<select id="sDrum"><option value="shell">Drum shell</option><option value="deck">Kit deck</option></select></label>\n  <label>Sound effects<select id="sSfx"><option value="stage">Stage and amps</option><option value="mix">Stage, electric Voltage</option><option value="volt">Electric</option><option value="off">Off</option></select></label>\n  <label>Menu music<select id="sMus"><option value="0.7">On</option><option value="0.35">Quiet</option><option value="1">Loud</option><option value="0">Off</option></select></label>\n  <label>Character models<select id="sFox"><option value="on">Skins</option><option value="off">Classic</option></select></label>\n  <label class="c"><input type="checkbox" id="sLyr">')
rep("$('sLyr').checked=S.set.lyr!==false;","$('sLyr').checked=S.set.lyr!==false;$('sGfx').value=S.set.gfx||'high';$('sGfx').disabled=!X3;$('sCam').value=S.set.cam||'cine';$('sCam').disabled=!X3;$('sLook').value=S.set.look||'crisp';$('sUi').value=S.set.ui||'stage';$('sLook').disabled=!X3;$('sBoard').value=S.set.board||'fang';$('sBoard').disabled=!X3;$('sDrum').value=S.set.drumBoard==='deck'?'deck':'shell';$('sDrum').disabled=!X3;$('sSfx').value=S.set.sfx||'stage';$('sMus').value=String(S.set.mus??0.7);$('sFox').value=S.set.modfox||'on';")
rep("$('sLyr').onchange=","$('sGfx').onchange=e=>{S.set.gfx=e.target.value;save()};$('sCam').onchange=e=>{S.set.cam=e.target.value;save()};$('sLook').onchange=e=>{S.set.look=e.target.value;save()};$('sUi').onchange=e=>{S.set.ui=e.target.value;save();UI.style()};$('sBoard').onchange=e=>{S.set.board=e.target.value;save()};$('sDrum').onchange=e=>{S.set.drumBoard=e.target.value;save()};$('sSfx').onchange=e=>{S.set.sfx=e.target.value;save();FX('voltage')};$('sMus').onchange=e=>{S.set.mus=+e.target.value;save()};$('sFox').onchange=e=>{S.set.modfox=e.target.value;save()};$('sLyr').onchange=")
rep("It looks like a vintage oxblood guitar amp with painted stages.","It has animated 3D stages, band members, crowds and note highways around oxblood guitar-amp menus.")

rep("LC=['#ff5a4e','#ffc233','#2fc9a7','#57b4ff','#e58bff']","LC=['#22cc33','#f5222a','#ffcf14','#2478ff','#ff9212'],LCD=['#f5222a','#ffcf14','#2478ff','#22cc33','#ff4d00']")
rep("bgv=-1;const K=5;","bgv=-1;const K=1.7;")
rep("--ox:#4a121c;--deep:#2b0a12;--bone:#f4e3c3;--ink:#2a0d12;--tang:#ff6b2c;--teal:#11595a;--mut:#d9b9a0","--ox:#0f1019;--deep:#1a1c2a;--bone:#e9ecf5;--ink:#0b0c14;--tang:#ffa01e;--teal:#1d2745;--mut:#aab2cc")
rep("family=Barlow:wght@400;500;600;700&family=Shrikhand&display=swap","family=Barlow:wght@400;500;600;700&family=Barlow+Condensed:ital,wght@1,800&display=swap")
s=s.replace("Shrikhand,Georgia,serif",'"Barlow Condensed",Impact,sans-serif').replace("font:400 ","font:italic 800 ")
rep("button.go:hover{background:#ff8550}","button.go:hover{background:#ffbd55}")
rep("button:hover{background:#fff3da}","button:hover{background:#fff}")
s=s.replace("#f4e3c3","#e9ecf5")
rep(".live .plate{background:#e9ecf5f5;",".live .plate{background:#0b0c14e6;border-color:#ffa01e;border-width:3px 0 0;")
rep(".plate button{background:var(--ink);color:var(--bone);",".plate button{background:#232a44;color:#fff;");rep(".plate button:hover{background:#5a1722}",".plate button:hover{background:#34406b}")
rep("0 3px 0 #a8330c,0 6px 0 #7a1f0c,0 9px 0 #4a121c,0 16px 34px #0009","0 0 34px #19a0ffaa,0 4px 0 #1b2c66,0 12px 30px #000c")
rep("background:#2b0a12cc;padding:10px 14px","background:#0b0c14b8;padding:10px 14px")
rep("linear-gradient(#0000,#1a060bee 62%)","linear-gradient(#0000,#0a0b12f2 66%)")
rep("c:'Sunset slot on the second stage'","c:'A different field every night, with real fire'")
rep("sky:['#ff9a4d','#a3324a'],kind:4","sky:['#7b4fa8','#16306b'],kind:4")
rep("around oxblood guitar-amp menus.","with an animal rock band, in dark concert-night menus.")
rep("background:#1a060bcc;color:var(--bone)","background:#0b0c14cc;color:var(--bone)")

# ===== characters =====
rep("const gear=o.gear||{},devs=assign(crew),","if(x3()){await X3.load(X3.cast3(crew),f=>prog(.12+f*.76,f<.05?'Printing the merch':f<.45?'Sculpting the band':f<.8?'Brushing every last hair':'Filling the pit'),()=>go_||G!==token);if(G!==token)return}const gear=o.gear||{},devs=assign(crew),")
rep("position:fixed;left:16px;right:16px;bottom:20px;","position:fixed;left:16px;right:16px;top:20px;")
rep("and take a band from a garage to an arena in career mode with gigs, stars, cash, gear and road events.","and create animal rockers who earn cash for clothes, looks and instruments on the way from a garage to an arena.")
rep("/* ---------- saved state ---------- */",R('kit.js')+"/* ---------- saved state ---------- */")
rep("['KeyL','Semicolon','KeyP'].find(k=>!S.set.keys.includes(k))]}};","['KeyL','Semicolon','KeyP'].find(k=>!S.set.keys.includes(k))];rebind()}};")
rep("let cloud=null,","rebind();let cloud=null,")
s=s.replace("JSON.stringify(S)","pack()")
between("function career(){","function goalFor(",R('career.js'))
rep("lay:T.n>1&&c.lay||S.set.lay}))","lay:T.n>1&&c.lay||S.set.lay,ch:c.ch??(c===T.crew[0]?T.eq?T.id:S.cur:null)}))")
rep("auto:v||ct?.kind==='midi',","auto:v||ct?.kind==='midi',ch:c.ch,")
rep("</select></label>`:''}</div>`).join('')+(L.some","</select></label>`:''}${S.chars.length&&!making&&!(T.eq&&!i)?`<label>Character<select id=\"${id}h${i}\" data-i=\"${i}\" data-f=\"ch\">${op([...S.chars.map(x=>[x.id,x.who]),['house','House band member']],c.ch??(i?'house':S.cur||'house'))}</select></label>`:''}</div>`).join('')+(L.some")
rep("c.cash+=cash;c.fans+=fans;c.gigs++;save();","c.cash+=cash;c.fans+=fans;c.gigs++;const r0=RANK.reduce((a,r,i)=>before>=r[0]?i:a,0),r1=rankOf(c),news=(r1>r0?`<div class=\"won\"><div><h3>You made it to ${RANK[r1][1].toLowerCase()}</h3><p>Word is getting around about ${esc(c.who)}. Your bandmates are dressing better too.</p></div></div>`:'')+unlocks(v);save();")
rep("just opened up.</b>':''}</p>`,[['Hit the road',()=>road(ev),1]])","just opened up.</b>':''}</p>${news}`,[['Hit the road',()=>road(ev),1],['Spend some cash',()=>{tab='locker';show('career')}]]);paintFaces($('pBody'))")
rep("$('bCareer').textContent=S.car?'Continue career':'Start a career'","$('bCareer').textContent=S.car?'Career':'Create your rockstar';making=null;roster=false")
rep(".ven{position:relative;",""".lock{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr);gap:20px;align-items:start}.view{position:sticky;top:12px;border-radius:14px;overflow:hidden;background:#07080d}#lkV{position:relative;height:min(74vh,640px);touch-action:pan-y;cursor:grab}#lkHint{position:absolute;left:14px;bottom:10px;font-size:14px;color:#cfd6ea;pointer-events:none}
.cats{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin-bottom:12px}.cats b{flex:0 0 100%;font-size:15px;color:var(--mut)}.cats button{padding:6px 12px;background:var(--deep);color:var(--bone)}.cats .on{background:var(--tang);color:var(--ink)}
.items{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(150px,100%),1fr));gap:10px;margin-top:6px}.it{display:grid;gap:3px;justify-items:start;align-content:start;text-align:left;background:var(--deep);color:var(--bone);padding:12px;min-height:104px;border-radius:10px;box-shadow:inset 0 0 0 2px #ffffff14}.it:hover{background:#252a40}.it i{width:100%;height:18px;border-radius:5px;box-shadow:inset 0 0 0 1px #ffffff30}.it b{font-size:16px;line-height:1.2}.it small{font-size:14px;color:#c9d0e4;font-weight:500}.it em{font:600 13px Barlow,sans-serif;color:var(--mut)}.it.t1 em{color:#6fc4ff}.it.t2 em{color:#d08aff}.it.t3 em{color:#ffc04a}.it.t3{background:linear-gradient(160deg,#3a2410,#1a1c2a 60%)}.it.t2{background:linear-gradient(160deg,#2c1c42,#1a1c2a 60%)}.it.on{box-shadow:inset 0 0 0 3px var(--tang)}
.buy{display:flex;gap:12px;align-items:center;flex-wrap:wrap;position:sticky;bottom:0;background:var(--ox);padding:14px 0;margin-top:6px;font-weight:600}
.zoo{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(130px,44%),1fr));gap:10px;margin:8px 0 22px}.zoo button{display:grid;gap:2px;padding:8px 8px 12px;background:var(--deep);color:var(--bone)}.zoo canvas{width:100%;border-radius:8px;background:#07080d;aspect-ratio:1}.zoo button{position:relative}.zoo canvas{background:radial-gradient(circle at 50% 40%,#1d1620,#07080d 70%)}.zoo button:disabled{opacity:1;cursor:default}.zoo button:disabled canvas{filter:grayscale(1) brightness(.62) contrast(1.15) blur(1.5px)}.zoo button:disabled::before{content:'';position:absolute;left:50%;top:8px;width:46px;height:46px;margin-left:-23px;margin-top:calc((100% - 16px)/2 - 23px);z-index:1;border-radius:50%;background:#000a url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20viewBox%3D%220%200%2024%2024%22%20fill%3D%22none%22%20stroke%3D%22%23f2e6d0%22%20stroke-width%3D%222%22%20stroke-linecap%3D%22round%22%3E%3Crect%20x%3D%225%22%20y%3D%2211%22%20width%3D%2214%22%20height%3D%2210%22%20rx%3D%222%22%20fill%3D%22%231a0d10%22/%3E%3Cpath%20d%3D%22M8%2011V8a4%204%200%200%201%208%200v3%22/%3E%3Ccircle%20cx%3D%2212%22%20cy%3D%2216%22%20r%3D%221.4%22%20fill%3D%22%23f2e6d0%22%20stroke%3D%22none%22/%3E%3C/svg%3E") center/26px no-repeat;box-shadow:0 0 0 2px #f2e6d033,0 6px 18px #000c;pointer-events:none}.zoo b{font-size:18px}.zoo small{font-size:13px;color:var(--mut);font-weight:500}.zoo .on{box-shadow:inset 0 0 0 3px var(--tang)}
.cast{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(300px,100%),1fr));gap:16px}.who{background:var(--deep);border-radius:14px;overflow:hidden;display:grid;grid-template-columns:130px 1fr;align-items:center;min-height:150px;color:var(--bone)}.who canvas{width:130px;height:100%;object-fit:cover;background:#07080d}.who>div{padding:14px;display:grid;gap:5px;justify-items:start}.who.new{display:grid;grid-template-columns:1fr;font-size:20px;background:#0000;box-shadow:inset 0 0 0 3px #ffffff33}
.rank{display:grid;grid-template-columns:auto 1fr auto;gap:14px;align-items:center;margin-bottom:16px}.rank b{font:italic 800 24px/1 "Barlow Condensed",Impact,sans-serif;color:var(--tang)}.won{display:flex;gap:18px;align-items:center;background:linear-gradient(120deg,#3a2410,#1d2745);border-radius:14px;padding:16px;margin-top:18px}.won canvas{width:130px;border-radius:10px}.prize{color:#ffc04a!important;font-weight:600}
@media(max-width:760px){.lock{grid-template-columns:minmax(0,1fr)}.view{top:0;z-index:2}#lkV{height:300px}.rank{grid-template-columns:1fr}}
.ven{position:relative;""")
rep('`<button data-i="${i}" class="${a[2]','`<button data-act="${i}" class="${a[2]')
rep("const i=e.target.dataset?.i;if(i!=null)acts[i][1]()","const i=e.target.dataset?.act;if(i!=null)acts[i][1]()")
import re

# ===== strayborn pass: name, logo, loading screen =====
rep('<h1>Backline</h1>','<h1 class="lg"><svg role="img" aria-label="Strayborn" viewBox="0 0 893.4 300"><use href="#sbLogo"/></svg></h1>')
rep('<div class="ov" id="load"><h2 id="loadT">Tuning up</h2><p id="loadP">Getting the song ready.</p></div>','<div class="ov" id="load" role="status"><svg class="ldL" role="img" aria-label="Strayborn" viewBox="0 0 893.4 300"><use href="#sbLogo"/></svg><h2 id="loadT">Tuning up</h2><p id="loadV"></p><div class="ldB"><i id="loadB"></i></div><p id="loadP">Getting the song ready.</p><p id="loadH"></p><div class="ldX"><button id="loadGo" hidden>Start now</button><button id="loadNo">Cancel</button></div></div>')
rep('<main id="home" class="scr">',open('logo_sym.html').read()+'<main id="home" class="scr">')
rep('</head>','<style>.lg{width:min(760px,88vw);line-height:0;filter:drop-shadow(0 10px 26px #000c)}.lg svg{width:100%;height:auto}#load{background:radial-gradient(ellipse at 50% 34%,#2a1a1c 0,#120f14 48%,#08070a 100%);z-index:5;gap:10px;transition:opacity .45s}#load.off{opacity:0;pointer-events:none}.ldL{width:min(720px,84vw);height:auto;margin-bottom:8px;filter:drop-shadow(0 14px 30px #000)}#loadV{color:var(--tang);font-weight:700;min-height:1.3em}.ldB{width:min(520px,80vw);height:10px;background:#ffffff1c;border-radius:5px;overflow:hidden;margin:10px 0 2px}.ldB i{display:block;height:100%;width:0;background:linear-gradient(90deg,#a3141e,#ff7a1a);transition:width .25s}#loadP{color:var(--bone);font-variant-numeric:tabular-nums}#lkV+.lkW{display:none}#lkV[data-busy="1"]+.lkW{display:block;position:absolute;left:14px;top:12px;margin:0;padding:6px 12px;border-radius:6px;background:#0b0c14cc;color:var(--bone)}#loadH{color:var(--mut);max-width:46ch;min-height:3em;margin-top:14px}.ldX{display:flex;gap:10px}.ldX button{background:#ffffff14;color:var(--bone)}</style></head>')
rep("$('loadP').textContent='Getting the song ready.';","prog(0,'Getting the song ready');$('load').classList.remove('off');$('loadV').textContent=VEN[o.venue??0]?.n||'';$('loadGo').hidden=true;const t0_=performance.now(),tip_=()=>$('loadH').textContent=TIPS[Math.random()*TIPS.length|0];tip_();clearInterval(tipI);tipI=setInterval(tip_,6500);let go_=0;$('loadGo').onclick=()=>go_=1;$('loadNo').onclick=()=>{if(!G?.loading)return;clearInterval(tipI);G=null;ac.resume();$('play').hidden=true;o.quit()};setTimeout(()=>{if(G?.loading&&G.o===o)$('loadGo').hidden=false},15000);")
rep("const say=t=>$('loadP').textContent=t;","const say=t=>prog(.06,t);")
rep("async function start(o){","const TIPS=['Voltage banks when you hit every glowing note in a phrase. Two phrases is enough to fire it.','Strum early or late and your streak drops. Set your timing in Controls and sync.','Each new stop on the road unlocks another animal to play as.','Cheap gear looks cheap. Save up, because the expensive stuff catches fire.','Hold your notes to the end. Sustains keep paying while they ring.','Got four friends? Guitar, bass, drums and a real microphone can all play at once.','If a bandmate gets booed off, firing Voltage brings them back.','Tilt, shout or press the Voltage key. The crowd does not mind which.'];let tipI=0;const prog=(p,t)=>{$('loadB').style.width=Math.round(p*100)+'%';if(t)$('loadP').textContent=t+(p?'  '+Math.round(p*100)+'%':'')};\nasync function start(o){")
rep(" // practice starts a couple"," G.loading=true;const g2=G;if(x3()){prog(.9,'Sound check');await new Promise(r=>setTimeout(r,40));try{await X3.warm(f=>prog(.9+f*.1,'Sound check'))}catch(e){console.error(e);X3.trip()}if(G!==g2)return;X3.clear()}prog(1,'Ready');const hold=3200-(performance.now()-t0_);if(hold>0&&!o.bot)await new Promise(r=>setTimeout(r,hold));if(G!==g2)return;await ac.resume?.();G.loading=false;clearInterval(tipI);\n // practice starts a couple")
rep(" $('load').hidden=true;X3?.clear();"," $('load').classList.add('off');setTimeout(()=>{if(G===g2)$('load').hidden=true},480);X3?.clear();")
# desktop app: Quit button on the home menu (only shown inside the Windows app, which provides window.desktop)
rep('<button data-go="setup">Controls and sync</button><i class="jewel"></i>','<button data-go="setup">Controls and sync</button><button id="bQuit" hidden>Quit</button><i class="jewel"></i>')
i=s.rindex("show('home');"); s=s[:i]+"if(window.desktop?.quit){$('bQuit').hidden=false;$('bQuit').onclick=()=>desktop.quit();if(typeof MENU!=='undefined')MENU.unlock()}\n"+s[i:]
s=s.replace('Backline','Strayborn')
i=s.rindex("show('home');");s=s[:i]+R('ui.js')+R('settings.js')+s[i:]
i=s.rindex("show('home');");s=s[:i]+R('practice.js')+s[i:]
i=s.rindex("show('home');");s=s[:i]+R('save.js')+s[i:]
i=s.rindex("show('home');");s=s[:i]+R('breakdown.js')+s[i:]
i=s.rindex("show('home');");s=s[:i]+R('tour.js')+s[i:]
i=s.rindex("show('home');");s=s[:i]+R('photo.js')+s[i:]
i=s.rindex("show('home');");s=s[:i]+R('touch.js')+s[i:]
rep('<button class="q" id="quit">Quit</button></div>','<button id="photoB">Photo mode</button><button class="q" id="quit">Quit</button></div><div id="photoUI" hidden><p id="phHint">Drag to move around. Right-drag or Shift-drag to slide. Scroll or pinch to zoom.</p><div class="phBar"><button id="phBoard" aria-pressed="false">Note board</button><button id="phFreeze" aria-pressed="true">Freeze motion</button><label>Lens<input type="range" id="phLens" min="14" max="70" step="1"></label><button id="phReset">Reset view</button><button class="go" id="phSave">Save picture</button><button class="q" id="phDone">Done</button></div></div>')
rep("if(VEN[v].rival)return{k:'acc',n:VEN[v].rival[1],t:`Beat ${VEN[v].rival[0]}: they hit ${VEN[v].rival[1]*100}% of their notes`};","")
rep("goal=goalFor(v,c);\n","goal=goalFor(v,c),night=TOUR.night(v,c);\n")
rep(" for an extra $${Math.round(V.pay*.5).toLocaleString()}.</p></div>`"," for an extra $${Math.round(V.pay*.5).toLocaleString()}.</p></div>${TOUR.card(v,c,night)}`")
rep("gig(v,c.sets[v],goalFor(v,c))","gig(v,c.sets[v],goalFor(v,c),night)")
rep("function gig(v,set,goal){","function gig(v,set,goal,night){")
rep("const o={song:set[i],crew,venue:v,gear:c.gear,","const o={song:set[i],crew,venue:v,gear:c.gear,crowd0:night==='rowdy'?.8:0,back:FEST.of(c),")
rep("${V.c}. Pays up to","${V.c}.${V.kind===4?` Tonight: ${FEST.places[FEST.of(c)]}.`:''} Pays up to")
rep("const cash=Math.round((V.pay*q+(met?V.pay*.5:0))*(c.gear.merch?1.25:1)),fans=Math.round(V.fans*q*(c.gear.van?1.25:1));","const tw=TOUR.after(v,c,rs,night),cash=Math.round((V.pay*q+(met?V.pay*.5:0))*(c.gear.merch?1.25:1)*tw.cm),fans=Math.round(V.fans*q*(c.gear.van?1.25:1)*tw.fm)+tw.fa;")
rep("Your bandmates are dressing better too.</p>","${TOUR.story[r1]}</p>")
rep("goal.n,before=total(c);","goal.n,before=total(c),had=earned(c);")
rep("+unlocks(v);save();","+unlocks(v)+gearNews(c,had);save();")
rep(" just opened up.</b>':''}</p>${news}`"," just opened up.</b>':''}</p>${tw.html}${news}`")

rep("<p>${esc(extra)}</p><p>${tip}</p>`,acts)}","${BRK.html(r,o)}<p>${esc(extra)}</p><p>${tip}</p>`,BRK.acts(r,o,acts))}")
rep(' <div class="note"><h3>The rules</h3>',' <section class="note" id="svBox"><h3>Your save</h3><p>Keep a copy of your settings, best scores and career, or move them to the desktop app or another computer.</p><div class="tabs"><button id="svOut">Save to a file</button><button id="svIn">Load a save file</button></div><label class="c"><input type="checkbox" id="svSongs">Include my uploaded songs (a much bigger file)</label><input type="file" id="svFile" accept=".json,application/json" hidden></section>\n <div class="note"><h3>The rules</h3>')
rep("function show(n){cur=n;for(const s of document.querySelectorAll('main'))s.hidden=s.id!==n;scrollTo(0,0);","function show(n){cur=n;if(!G){if(n!=='setup')micOff();X3?.retry()}for(const s of document.querySelectorAll('main'))s.hidden=s.id!==n;scrollTo(0,0);UI.paint();")
i=s.index('</head>');s=s[:i]+'<style>'+R('ui.css')+R('ui2.css')+'</style>'+s[i:]

# fonts travel inside the page, so the game looks the same offline (Barlow, SIL Open Font License: fonts/OFL.txt)
i=s.index('<link rel="stylesheet" href="https://fonts.googleapis.com');j=s.index('>',i)+1
face=lambda fam,w,st,f:"@font-face{font-family:'%s';font-weight:%s;font-style:%s;font-display:block;src:url(data:font/woff2;base64,%s) format('woff2')}"%(fam,w,st,base64.b64encode(open('fonts/'+f,'rb').read()).decode())
s=s[:i]+'<style>'+''.join(face('Barlow',w,'normal','barlow-%d.woff2'%w) for w in(400,500,600,700))+face('Barlow Condensed',800,'italic','barlowcondensed-800i.woff2')+'</style>'+s[j:]
# page icon (stops a missing favicon request on every launch)
rep('</title>','</title><link rel="icon" type="image/png" href="data:image/png;base64,'+base64.b64encode(open('../logo/icon.png','rb').read()).decode()+'">')
open('index.html','w',encoding='utf8').write(s)
open('t.js','w').write(s[s.rindex('<script>')+8:s.rindex('</script>')])
