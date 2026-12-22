/* ---------- menu look: the stage stays behind every menu (a blurred still of the band), and one of three styles dresses the panels ---------- */
const UI=(()=>{const bg=document.createElement('canvas');bg.id='uiBg';bg.setAttribute('aria-hidden','true');document.body.prepend(bg);let key='';
 const style=()=>{const u=new URLSearchParams(location.search).get('ui');document.body.dataset.ui=u||S.set.ui||'stage';const k=new URLSearchParams(location.search).get('skin')||S.set.skin||'glow';if(document.body.dataset.ui==='stage')document.body.dataset.skin=k;else delete document.body.dataset.skin};
 const paint=()=>{style();const on=x3()&&cur!=='home'&&!G;bg.hidden=!on;if(!on)return;const w=Math.round(innerWidth*.5),h=Math.round(innerHeight*.5),v=S.car?Math.min(VEN.length-1,Math.max(1,(S.car.gigs|0)%VEN.length)):4,k=w+'x'+h+'v'+v;if(k===key)return;key=k;bg.width=w;bg.height=h;try{X3.still(bg.getContext('2d'),w,h,v)}catch(e){console.error(e)}};
 addEventListener('resize',()=>{clearTimeout(UI.rt);UI.rt=setTimeout(paint,300)});
 return{paint,style}})();
