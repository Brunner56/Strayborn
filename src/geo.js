const strip=()=>W<700?54:64;
const lane=()=>{const solo=!G.ins.length;return solo?{y:Hh*.68,h:Hh*.2}:{y:strip()+8,h:clamp(Hh*.15,64,150)}};
// the stage's size on the page, measured once a frame (frame() and bg() drop it)
let box_=null;const geo=p=>{const r=box_||=$('play').getBoundingClientRect(),W=r.width,H=r.height,N=G?.ins?.length||1,band=(G?.P?.length||1)>1,i=p?Math.max(0,G.ins.indexOf(p)):0,cw=W/N,hw=Math.min(cw*(N>1?.425:.44),H*.4,380)*(p?.six?.82:1),L=G?.vx&&G.ins.length?lane():null;return{W,H,cw,cx:cw*(i+.5),hw,sy:band?H-Math.max(118,H*.17):H*.82,hy:L?L.y+L.h+(W<1000?76:46):band?strip()+30:H*.2}};
const lanes=p=>p.part==='d'?4:p.six?3:p.L;
