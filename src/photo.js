/* ---------- photo mode: from the pause menu, freeze the gig, move the camera anywhere and save a picture ---------- */
const PHOTO={
 open(){if(!G||G.loading||!x3())return;ac.suspend(); // the menu click sound wakes the audio clock; the song stays stopped
  G.photo={T:performance.now()/1e3,freeze:true,board:false,snap:null};$('play').classList.add('photo');$('photoUI').hidden=false;
  $('phBoard').setAttribute('aria-pressed','false');$('phFreeze').setAttribute('aria-pressed','true');requestAnimationFrame(()=>{if(G?.photo?.o)$('phLens').value=Math.round(G.photo.o.f*180/Math.PI)});$('phSave').focus()},
 close(){if(!G?.photo)return;G.photo=null;$('play').classList.remove('photo');$('photoUI').hidden=true;$('resume').focus()},
 // the picture: what's on screen at full resolution, with a small Strayborn mark in the corner
 save(){const ph=G?.photo;if(!ph)return;ph.snap=async cv=>{const q=document.createElement('canvas');q.width=cv.width;q.height=cv.height;const c=q.getContext('2d');c.drawImage(cv,0,0);
   const k=q.height/1080;c.font=`700 ${Math.round(30*k)}px Shrikhand,Georgia,serif`;c.textAlign='right';c.shadowColor='#000a';c.shadowBlur=12*k;c.fillStyle='#fff8';c.fillText('STRAYBORN',q.width-28*k,q.height-26*k);
   const b=await new Promise(r=>q.toBlob(r,'image/png')),d=new Date(),name=`Strayborn ${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')} ${String(d.getHours()).padStart(2,'0')}${String(d.getMinutes()).padStart(2,'0')}${String(d.getSeconds()).padStart(2,'0')}.png`;
   PHOTO.last=b;const dl=await window.claude?.use?.('downloads').catch(()=>null);
   if(dl){try{await dl.save({filename:name,data:b});toast('Saved '+name+'.')}catch(e){if(e?.code!=='declined')toast("The picture couldn't be saved here.")}return}
   const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),6e4);toast('Saved '+name+'.')}},
 drag:null,pts:new Map()};
$('photoB').onclick=()=>PHOTO.open();$('phDone').onclick=()=>PHOTO.close();$('phSave').onclick=()=>PHOTO.save();
$('phBoard').onclick=e=>{const p=G?.photo;if(!p)return;p.board=!p.board;e.target.setAttribute('aria-pressed',p.board)};
$('phFreeze').onclick=e=>{const p=G?.photo;if(!p)return;p.freeze=!p.freeze;p.T=performance.now()/1e3;e.target.setAttribute('aria-pressed',p.freeze)};
$('phReset').onclick=()=>{const p=G?.photo;if(p?.home){p.o={...p.home,a:[...p.home.a]};$('phLens').value=Math.round(p.o.f*180/Math.PI)}};
$('phLens').oninput=e=>{const o=G?.photo?.o;if(o)o.f=+e.target.value*Math.PI/180};
{const el=$('play'),orbit=(dx,dy)=>{const o=G.photo.o;o.yaw-=dx*.006;o.pit=clamp(o.pit+dy*.005,-.35,1.35)},
  pan=(dx,dy)=>{const o=G.photo.o,s=o.dist*.0016,cx=Math.cos(o.yaw),sx=Math.sin(o.yaw);o.a[0]-=dx*s*cx;o.a[2]+=dx*s*sx;o.a[1]=clamp(o.a[1]+dy*s,.1,6)},
  zoom=k=>{const o=G.photo.o;o.dist=clamp(o.dist*k,.5,22)},ok=e=>G?.photo?.o&&!e.target.closest('#photoUI');
 el.addEventListener('pointerdown',e=>{if(!ok(e))return;PHOTO.pts.set(e.pointerId,[e.clientX,e.clientY]);PHOTO.drag={b:e.button,sh:e.shiftKey};el.setPointerCapture?.(e.pointerId);e.preventDefault()});
 el.addEventListener('pointermove',e=>{const q=PHOTO.pts.get(e.pointerId);if(!q||!G?.photo?.o)return;const dx=e.clientX-q[0],dy=e.clientY-q[1];
  if(PHOTO.pts.size===2){const[a,b]=[...PHOTO.pts.values()],d0=Math.hypot(a[0]-b[0],a[1]-b[1]);q[0]=e.clientX;q[1]=e.clientY;const[c,d]=[...PHOTO.pts.values()],d1=Math.hypot(c[0]-d[0],c[1]-d[1]);if(d0>0)zoom(d0/d1);return}
  q[0]=e.clientX;q[1]=e.clientY;PHOTO.drag.b===2||PHOTO.drag.sh?pan(dx,dy):orbit(dx,dy)});
 const up=e=>{PHOTO.pts.delete(e.pointerId);if(!PHOTO.pts.size)PHOTO.drag=null};el.addEventListener('pointerup',up);el.addEventListener('pointercancel',up);
 el.addEventListener('contextmenu',e=>{if(G?.photo)e.preventDefault()});
 el.addEventListener('wheel',e=>{if(!G?.photo?.o)return;e.preventDefault();zoom(Math.exp(e.deltaY*.0012))},{passive:false});
 addEventListener('keydown',e=>{if(!G?.photo?.o)return;const k={ArrowLeft:[-14,0],ArrowRight:[14,0],ArrowUp:[0,-12],ArrowDown:[0,12]}[e.code];if(e.code==='Escape'){e.preventDefault();e.stopImmediatePropagation();PHOTO.close()}else if(k&&!e.target.closest?.('input,select')){e.preventDefault();e.shiftKey?pan(k[0],k[1]):orbit(k[0],k[1])}else if(e.code==='Equal'||e.code==='Minus')zoom(e.code==='Equal'?.9:1.1)},true)}
