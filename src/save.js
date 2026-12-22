/* ---------- your save in a file: move it between the browser, the desktop app and other computers ---------- */
const SAVE={
 async out(){try{await SAVE.write()}catch(e){console.error(e);toast("The save file couldn't be made. If it includes uploaded songs, try again without them.")}},
 async write(){ // built piece by piece, one song at a time: a big library is too long for one string
  const parts=[],rd=m=>new Promise(r=>{const f=new FileReader();f.onload=()=>r(JSON.stringify({...m,blob:f.result}));f.onerror=()=>r(null);f.readAsDataURL(m.blob)});
  if($('svSongs').checked)for(const m of mine){const x=await rd(m);if(x)parts.push(new Blob([(parts.length?',':'')+x]))}
  const d=new Date(),name=`Strayborn save ${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}.json`,
   b=new Blob([JSON.stringify({game:'Strayborn',v:1,at:Date.now(),save:JSON.parse(pack())}).slice(0,-1)+',"songs":[',...parts,']}'],{type:'application/json'}),dl=await window.claude?.use?.('downloads').catch(()=>null);
  if(dl){try{await dl.save({filename:name,data:b});toast('Saved '+name+'.')}catch(e){if(e?.code!=='declined')toast("The save file couldn't be written here. Try the downloaded game or the desktop app.")}return} // inside Claude the page can't download on its own
  const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),6e4);toast('Saved '+name+'.')},
 async pick(f){let d;try{d=JSON.parse(await f.text())}catch(e){return toast("That file isn't a Strayborn save.")}
  if(d?.game!=='Strayborn'||!d.save?.set)return toast("That file isn't a Strayborn save.");
  const s=d.save,n=Object.keys(s.best||{}).length,ch=(s.chars||[]).length||(s.car?1:0),ns=(d.songs||[]).filter(m=>!mine.some(x=>x.id===m.id)).length;
  panel(`<h2>Load this save?</h2><p style="margin:6px 0 18px">Saved ${new Date(d.at||s.at||0).toLocaleString()}. It replaces the save in this ${window.desktop?'app':'browser'}: settings, best scores and career.</p><div class="stats"><div><b>${n}</b>best scores</div><div><b>${ch}</b>career character${ch===1?'':'s'}</div><div><b>${ns}</b>new songs</div></div>`,
   [['Load it',()=>SAVE.load(d),1],['Keep my current save',()=>show('setup')]])},
 async load(d){const keep=S.set.maps,kinds=S.set.kinds;S={at:0,set:{...S.set},best:{},car:null};adopt(d.save);if(!S.set.maps&&keep)S.set.maps=keep;if(!S.set.kinds&&kinds)S.set.kinds=kinds;save(); // controller setups on this computer stay if the file has none
  let k=0;for(const m of d.songs||[]){if(mine.some(x=>x.id===m.id)||typeof m.blob!=='string')continue;try{const blob=await(await fetch(m.blob)).blob(),x={...m,blob};await tx('readwrite',q=>q.put(x));mine.push(x);k++}catch(e){}}
  window.UI?.style?.();show('home');toast(k?`Save loaded, with ${k} song${k>1?'s':''}.`:'Save loaded.')}};
$('svOut').onclick=()=>SAVE.out();$('svIn').onclick=()=>$('svFile').click();$('svFile').onchange=e=>{const f=e.target.files[0];e.target.value='';if(f)SAVE.pick(f)};
