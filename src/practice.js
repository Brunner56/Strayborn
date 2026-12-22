/* ---------- practice: loop one stretch of a song, slow it down, speed up as you nail it ---------- */
// sections: the house band's own song parts; uploaded songs are cut into 8-bar pieces from their beat grid
function secsOf(id){const s=SONGS.find(x=>x.id===id);if(s?.secs)return s.secs.map(x=>({...x}));if(s){const br=240/s.bpm,out=[];let b=0;for(const[n,bars]of s.sec){out.push({n,a:b*br,b:(b+bars)*br});b+=bars}out.at(-1).b=s.dur;return out}
 const m=mine.find(x=>x.id===id);if(!m)return[];const an=m.an,B=an.beats||[],br=240/(an.bpm||120),out=[];let a=B[0]||0,k=1;const b0=B[CHART.bar0(an)]||a; // pieces end on bar lines
 while(a<m.dur-4){const b=Math.min(m.dur,(k===1?b0:a)+br*8);out.push({n:'Part '+k++,a,b:m.dur-b<br*2?m.dur:b});a=out.at(-1).b}return out.length?out:[{n:'Whole song',a:0,b:m.dur}]}
const PRAC={};
function practice(id){const L=secsOf(id),P=S.set.prac||(S.set.prac={rate:.8,loop:true,ramp:true}),last=PRAC[id]||[0,L.length-1];
 const op=v=>L.map((x,i)=>`<option value="${i}"${i===v?' selected':''}>${i+1}. ${esc(x.n)} · ${mmss(x.a)}</option>`).join('');
 panel(`<h2>Practice</h2><p style="margin:6px 0 18px">${esc(info(id)?.t)} · ${crewTxt(line(S.set))}. Pick a stretch, slow it down and loop it. Practice scores aren't saved.</p>
<div class="opts"><label>From<select id="prA">${op(last[0])}</select></label><label>To<select id="prB">${op(last[1])}</select></label>
<label>Speed<select id="prR">${[.5,.6,.7,.8,.9,1].map(r=>`<option value="${r}"${r===P.rate?' selected':''}>${r===1?'Full speed':r*100+'%'}</option>`).join('')}</select></label>
<label class="c"><input type="checkbox" id="prL"${P.loop?' checked':''}>Loop it</label><label class="c"><input type="checkbox" id="prU"${P.ramp?' checked':''}>Speed up 5% after each pass of 90% or better</label></div>`,
 [['Start practising',()=>{let a=+$('prA').value,b=+$('prB').value;if(b<a)[a,b]=[b,a];PRAC[id]=[a,b];Object.assign(P,{rate:+$('prR').value,loop:$('prL').checked,ramp:$('prU').checked});save();
   const o={song:id,crew:line(S.set),rate:P.rate,nofail:true,venue:Math.floor(Math.random()*6),title:a===b?L[a].n:`${L[a].n} to ${L[b].n}`,practice:{a:L[a].a,b:L[b].b,loop:P.loop,ramp:P.ramp},quit:()=>practice(id)};
   o.done=r=>result(r,o,[['Again',()=>start(o),1],['Change the stretch',()=>practice(id)],['Pick another song',()=>show('quick')]],"Practice scores aren't saved.");start(o)},1],
  ['Back',()=>show('quick')]])}
