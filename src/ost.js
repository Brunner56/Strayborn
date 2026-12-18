/* ---------- Strayborn's own tracks (the menu music) as playable songs ----------
   OST holds charts transcribed from the real recordings (tools/charts): beat grid, lead, rhythm, bass,
   and drums. Both are instrumentals: ev.v is empty and lyrics:false, so there is nothing to sing. The audio is the same MP3 the menus play, so nothing is stored twice. */
for(const[k,o]of Object.entries(OST)){const tr=MUSIC.find(m=>m[0]===k);if(!tr)continue;
 SONGS.push({id:'ost-'+k.toLowerCase().replace(/[^a-z0-9]+/g,'-'),t:k,a:o.a,bpm:o.plan.bpm,dur:o.plan.dur,an:o.plan,secs:o.secs,mp3:tr[1],ost:1,lyrics:false})}
async function ostLoad(s,say){say?.('Loading the track');const buf=await(await fetch(s.mp3)).arrayBuffer();return{mix:await audio().decodeAudioData(buf),plan:s.an}}
