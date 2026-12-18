/* ---------- menu music: shuffles the tracks in MUSIC and loops them while no song is being played ---------- */
const MENU=(()=>{
 const el=new Audio(),T=typeof MUSIC!=='undefined'?MUSIC:[];let bag=[],last=-1,on=false,unlocked=false,lvl=0,want=0,timer=0;
 el.preload='auto';
 const vol=()=>Math.min(1,(S.set.vol??1)*(S.set.mus??.7));
 const pick=()=>{if(!bag.length){bag=T.map((_,i)=>i);for(let i=bag.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[bag[i],bag[j]]=[bag[j],bag[i]]}if(bag.length>1&&bag[0]===last)bag.push(bag.shift())}return last=bag.shift()};
 const chip=document.createElement('div');chip.id='mChip';chip.hidden=true;
 chip.style.cssText='position:fixed;right:14px;top:12px;z-index:40;pointer-events:none;display:flex;gap:8px;align-items:center;padding:6px 8px 6px 12px;border-radius:999px;background:rgba(10,10,12,.72);color:#cfc8bf;font:600 13px system-ui,sans-serif;backdrop-filter:blur(6px)';
 chip.innerHTML='<span id="mName"></span><button id="mSkip" title="Next track" style="all:unset;pointer-events:auto;cursor:pointer;padding:2px 8px;border-radius:999px;background:rgba(255,255,255,.1)">&#9197;</button>';
 document.addEventListener('DOMContentLoaded',()=>document.body.appendChild(chip));if(document.body)document.body.appendChild(chip);
 const load=i=>{el.src=T[i][1];chip.querySelector('#mName').textContent='\u266A '+T[i][0]};
 const next=()=>{if(!T.length)return;load(pick());lvl=0;el.volume=0;if(on)el.play().catch(()=>{})};
 el.addEventListener('ended',next);el.addEventListener('error',()=>{if(T.length>1)setTimeout(next,500)});
 chip.querySelector('#mSkip').onclick=e=>{e.stopPropagation();next()};
 const tick=()=>{ // fade toward the target level, and start or pause the track
  const inGame=!!G;want=unlocked&&T.length&&!inGame&&(S.set.mus??.7)>0&&!document.hidden?1:0;
  if(want&&!on){on=true;if(!el.src)load(pick());el.play().catch(()=>{on=false})}
  lvl+=Math.max(-.08,Math.min(.04,want-lvl));if(lvl<0)lvl=0;
  el.volume=Math.max(0,Math.min(1,lvl*vol()));
  if(!want&&on&&lvl<=0){on=false;el.pause()}
  chip.hidden=!(on&&want&&cur==='home');
 };
 timer=setInterval(tick,50);
 const unlock=()=>{unlocked=true};addEventListener('pointerdown',unlock,true);addEventListener('keydown',unlock,true);addEventListener('gamepadconnected',unlock);
 // iOS: a tap has to start the track once before later plays are allowed
 const prime=()=>{unlocked=true;if(on||!T.length||(S.set.mus??.7)<=0||G)return;if(!el.src)load(pick());on=true;el.play().catch(()=>{on=false})};
 return{next,get playing(){return on},tracks:T.length,unlock,prime};
})();
