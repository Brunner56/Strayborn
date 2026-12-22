/* ---------- Strayborn's own tracks (the menu music) as playable songs ----------
   OST holds charts transcribed from the real recordings (tools/charts): beat grid, lead, rhythm, bass,
   and drums. Both are instrumentals: ev.v is empty and lyrics:false, so there is nothing to sing. The audio is the same MP3 the menus play, so nothing is stored twice. */
for(const[k,o]of Object.entries(OST)){const tr=MUSIC.find(m=>m[0]===k);if(!tr)continue;
 const id='ost-'+k.toLowerCase().replace(/[^a-z0-9]+/g,'-');Object.assign(o.plan,{id,real:1});
 SONGS.push({id,t:k,a:o.a,bpm:o.plan.bpm,dur:o.plan.dur,an:o.plan,secs:o.secs,mp3:tr[1],ost:1,lyrics:false})}
// the MP3 is a data: URL; decode it by hand, since a page's fetch() can be barred from data: URLs (the hosted test build is)
async function ostLoad(s,say){say?.('Loading the track');await nap();let raw;if(/^data:/.test(s.mp3)){const b64=s.mp3.slice(s.mp3.indexOf(',')+1),bin=atob(b64),u=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);raw=u.buffer}
 else{const q=await fetch(s.mp3);if(!q.ok)throw Error("That track's music file is missing. Reinstall the game to put it back.");raw=await q.arrayBuffer()} // the desktop app keeps its music as files
 const ctx=audio();const mix=await new Promise((ok,no)=>{const p=ctx.decodeAudioData(raw,ok,no);if(p?.then)p.then(ok,no)});return{mix,plan:s.an}}
