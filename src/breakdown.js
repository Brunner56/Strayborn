/* ---------- after a song: how each section went, and whether hits land early or late ---------- */
const BRK={
 secs(g,p){const L=secsOf(g.o.song).filter(s=>!g.pr||s.b>g.pr.a+.01&&s.a<g.pr.b-.01).map(s=>({n:s.n,a:s.a,b:s.b,h:0,t:0}));
  for(const n of p.notes){const s=L.find(s=>n.t>=s.a-.01&&n.t<s.b-.01);if(!s)continue;const k=p.vox?1:n.l.length;s.t+=k;s.h+=p.vox?n.st===1?1:0:n.l.filter(l=>n.hit>>l&1).length}
  return L.filter(s=>s.t).map(s=>({n:s.n,a:s.a,acc:s.h/s.t}))},
 col:a=>a>=.9?'#5fe08a':a>=.75?'#ffd24a':a>=.5?'#ff9a3c':'#ff4b4b',
 strip(p,i,multi){return`<div class="brkS"${multi?` style="border-left:5px solid ${PC[i]};padding-left:10px"`:''}>${multi?`<b>${PART[p.part]}</b>`:''}<div>${p.secs.map(s=>`<span style="--c:${BRK.col(s.acc)};--a:${Math.max(.04,s.acc)}"><i></i><em>${esc(s.n)}</em><b>${Math.floor(s.acc*100)}%</b></span>`).join('')}</div></div>`},
 // hits grouped every 8 ms from 120 early to 120 late; the bars are the share of hits in each group
 hist(tm){if(tm.length<12)return'';const B=30,c=new Array(B).fill(0);for(const v of tm)c[clamp(Math.floor((v+120)/8),0,B-1)]++;const mx=Math.max(...c),s=[...tm].sort((a,b)=>a-b),med=s[s.length>>1],sp=(s[Math.floor(s.length*.84)]-s[Math.floor(s.length*.16)])/2;
  const bars=c.map((v,i)=>{const h=v/mx*70,x=i*10+2,m=Math.abs(i*8-120+4);return`<rect x="${x}" y="${78-h}" width="8" height="${h}" rx="2" fill="${m<24?'#5fe08a':m<56?'#ffd24a':'#ff9a3c'}"/>`}).join('');
  const say=Math.abs(med)<6?'Your hits are centred on the beat':`Your hits land about ${Math.round(Math.abs(med))} ms ${med>0?'late':'early'}`;
  return`<div class="brkT"><svg viewBox="0 0 300 96" role="img" aria-label="${say}">${bars}<line x1="150" x2="150" y1="2" y2="80" stroke="#fff" stroke-width="1.5" stroke-dasharray="3 3"/><text x="2" y="94">Early</text><text x="150" y="94" text-anchor="middle">On the beat</text><text x="298" y="94" text-anchor="end">Late</text></svg><p>${say}, give or take ${Math.round(sp)} ms.</p></div>`},
 html(r,o){if(o.bot||!r.ps.some(p=>p.secs?.length))return'';const multi=r.ps.length>1,me=r.ps.find(p=>!p.vox);
  return`<section class="brk"><h3>Section by section</h3>${r.ps.map((p,i)=>p.secs?.length?BRK.strip(p,i,multi):'').join('')}${me&&!multi?`<h3>Timing</h3>${BRK.hist(me.tm)}`:''}</section>`},
 // the weakest section gets its own practice button (quick play and setlists, one player)
 acts(r,o,acts){if(o.bot||o.gear||r.ps.length>1)return acts;const p=r.ps[0],w=p.secs?.reduce((a,s)=>!a||s.acc<a.acc?s:a,null);if(!w||w.acc>=.9||p.secs.length<2)return acts;
  const L=secsOf(o.song),i=L.findIndex(s=>Math.abs(s.a-w.a)<.01);if(i<0)return acts;return[...acts,[`Practice the ${w.n.toLowerCase()}`,()=>{PRAC[o.song]=[i,i];practice(o.song)}]]}};
