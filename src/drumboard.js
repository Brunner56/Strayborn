/* --- the drum note boards (S.set.drumBoard). "shell", the default: looking down the inside of a giant maple drum, lanes curving up its walls and
   kicks as glowing hoops. "deck": the shared highway with the cymbal lanes lifted on rails. Both have a small kit waiting at the strike line, and
   drums use them whatever the Note board setting says; that one is for guitar and bass.
   A board is a floor, a camera and at(x, z): where lane position x (-1..1) and distance z (0 strike line .. len far end) sit, with right, up and away there. --- */
const DB=(()=>{
const CY=.09,RAIL=.03,SA=1.22,SR=1.12;// cymbal rail height and wall width on the deck; the shell's half-angle and radius
// the kick owns orange: deep enough never to be mistaken for the yellow hi-hat, and nothing else on the board uses it
const KC=LCD[4],NC=[LCD[0],LCD[1],'#1558ff',LCD[3]],BLUE='#35c4ff',X=l=>-.75+l*.5,mode=()=>S.set.drumBoard==='deck'?'deck':'shell';
const FL=prog(`in vec3 p,n;in vec2 m;uniform mat4 VP;out vec3 W,N;out vec2 U;void main(){W=p;N=n;U=m;gl_Position=VP*vec4(p,1.);}`,
`in vec3 W,N;in vec2 U;out vec4 o;uniform float on,T,scr,out_,pulse,len,nb,nk,shell;uniform float g[5],f[5];uniform vec3 lc[5];uniform vec2 bz[24],kz[16];${NOISE}
void main(){bool in_=abs(U.x)<=1.;float z=U.y,x=U.x*.5+.5,l=clamp(floor(x*4.),0.,3.),fx=fract(x*4.);int i=int(l);vec3 n=normalize(N);float s=z*len+scr,cy=mod(l,2.),fw=fwidth(x*4.),near=max(z,-z*4.),d=clamp(dot(n,normalize(vec3(-.35,.8,-.45))),0.,1.);
 vec3 c;if(shell>.5){// lacquered maple, its grain running round the drum
  float a=U.x*1.22,gr=ns(vec2(s*1.6+a*.3,a*1.1))*.5+ns(vec2(s*13.,a*2.6))*.3+ns(vec2(s*60.,a*5.))*.2,pl=smoothstep(.02,.0,abs(fract(s*.23)-.5));c=mix(vec3(.03,.0125,.0055),vec3(.115,.05,.02),gr*gr*1.5);c*=(.8+.6*d)*(1.-.5*pl);c+=vec3(.05,.03,.017)*pow(max(0.,1.-abs(a+.42)*3.),3.)*(.5+.5*gr);if(in_)c=c*.77+lc[i]*.012;}
 else{// matte stage vinyl in the drum lanes, brushed metal on the raised cymbal rails
 float br=ns(vec2(x*210.,s*.35))*.6+ns(vec2(x*46.,s*.2))*.4,pb=ns(vec2(x*190.,s*24.));c=mix(vec3(.0055,.006,.0085)*(.6+.8*pb),vec3(.022,.023,.028)*(.45+1.1*br),cy);c*=.45+.9*d;c+=lc[i]*(cy>.5?.022:.014)*exp(-near*2.2);
 if(n.y<.6)c=lc[int(clamp(floor(x*4.+(n.x<0.?.12:-.12)),0.,3.))]*.09+vec3(.004);}
 if(on>.5){c=mix(c,c*.5+vec3(.002,.02,.055)*(.8+.4*pulse),.85);c+=vec3(.04,.25,.6)*pow(max(0.,ns(vec2(U.x*5.+T,s*.8))*ns(vec2(U.x*3.-T*.7,s*1.4-T*2.))*1.9-.5),2.)*.4;}
 if(in_){if(shell>.5){float b=min(fx,1.-fx)/fw;c=mix(c,vec3(.42,.36,.28),smoothstep(1.7,.4,b)*step(.002,x)*step(x,.998)*.7);}
 c+=lc[i]*(g[i]*exp(-near*6.5)*.08+f[i]*exp(-near*9.)*.26+(shell>.5?.1:.16)*smoothstep(1.5,.4,abs(fx-.5)/fw)*(1.-z));
 // beat lines, bar lines stronger; a soft pool of light under each kick
 for(int j=0;j<24;j++){if(float(j)>=nb)break;float w=bz[j].y>.5?.0055:.0026,a=smoothstep(w+fwidth(z)*.8,w-fwidth(z)*.2,abs(z-bz[j].x));c=mix(c,bz[j].y>.5?vec3(.42,.44,.5):vec3(.13,.14,.17),a*(bz[j].y>.5?.85:.75));}
 for(int j=0;j<16;j++){if(float(j)>=nk)break;float q=abs(z-kz[j].x)*7.;c+=(kz[j].y>.5?vec3(.05,.35,.8):lc[4])*exp(-q*q*26.)*.13;}}
 c=mix(c,vec3(dot(c,vec3(.3))),out_*.8);float a=smoothstep(1.,.84,z)*(1.-out_*.3);o=vec4(c*a,a*.99);}`);
/* strips: the floor's cross-section, each one [lane x, x, y] to [lane x, x, y] with a normal for either side. y: how high drums and cymbals sit (targets, then notes) */
const arc=x=>{const a=x*SA;return[SR*sin(a),SR-SR*cos(a)]},arn=x=>[-sin(x*SA),cos(x*SA),0];
const BD={
 deck:{len:5.6,z0:-.17,r:.185,cs:.86,ds:.9,cam:[[0,2.15,-3],[0,0,1.6],50],wide:[1,1],drop:[0,0],base:[0,CY],ty:[.05,CY+.045],ny:[.03,CY+.075],
  at:(x,z)=>({p:[x,0,z],r:[1,0,0],u:[0,1,0]}),
  strips(){const o=[];for(let l=0;l<4;l++){const a=-1+l*.5,b=a+.5,U=[0,1,0],A=nrm([-1,.2,0]),B=nrm([1,.2,0]);if(l&1)o.push([[a+.001,a,0],[a+.002,a+RAIL,CY],A,A],[[a+RAIL,a+RAIL,CY],[b-RAIL,b-RAIL,CY],U,U],[[b-.002,b-RAIL,CY],[b-.001,b,0],B,B]);else o.push([[a,a,0],[b,b,0],U,U])}return o}},
 shell:{len:6.2,z0:-.03,r:.2,cs:.86,ds:.92,cam:[[0,1.72,-2.9],[0,.3,1.6],50],wide:[1.12,.98],drop:[.03,-.035],base:[0,0],ty:[.1,.125],ny:[.05,.075],
  at(x,z){const[a,b]=arc(x),n=arn(x);return{p:[a,b,z],r:[n[1],-n[0],0],u:n}},
  strips:()=>[...Array(72)].map((_,i)=>{const a=(i/36-1)*1.155,b=((i+1)/36-1)*1.155;return[[a,...arc(a)],[b,...arc(b)],arn(a),arn(b)]})}};
const floor=B=>{if(B.fl)return B.fl;const D=[],Z=B.z0,J=24;for(const[a,b,n,m]of B.strips())for(let j=0;j<J;j++){const u=Z+(1-Z)*j/J,v=Z+(1-Z)*(j+1)/J;for(const[q,z,k]of[[a,u,n],[b,u,m],[b,v,m],[a,u,n],[b,v,m],[a,v,n]])D.push(q[1],q[2],z*B.len,...k,q[0],z)}
 const vao=gl.createVertexArray();gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(D),gl.STATIC_DRAW);[[0,3,0],[1,3,12],[3,2,24]].forEach(([l,c,f])=>{gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,c,gl.FLOAT,false,32,f)});gl.bindVertexArray(null);return B.fl={vao,n:D.length/8}};
const on_=(B,x,y,z,m)=>{const q=B.at(x,z);return mm([...q.r,0,...q.u,0,0,0,1,0,q.p[0]+q.u[0]*y,q.p[1]+q.u[1]*y,q.p[2],1],m)};
const HOOP=[.075,.045,.02],hoopN=h=>h>.07?0:h>.042?1:2;let made=false;function meshes(){if(made)return;made=true;const DK=K_('#050507',.3),CR=K_('#7f858f',.96),INK=K_('#08080b',.55),HULL=K_('#121318',.8),DIM=K_('#1b1c22',.9),WH=K_('#fff6e6',.3,.12),GV=K_('#6a6a6a',.6,0,1),T=T_(.8,.1),RIM=T_(.6,.2),TOP=T_(.7,.4);
 // drum note: a short lacquered shell, chrome hoop, coloured head with a white dot. Cymbal note: a wide thin grooved disc with a bright bell
 mesh('dbDr',join3(lathe([[0,-.02],[1.2,-.02],[1.2,.05],[0,.05]],40,DK),lathe([[1,.03],[1,.36]],40,T_(.75,.2)),lathe([[1,.32],[1.1,.33],[1.12,.38],[1.1,.47],[1.02,.49],[.97,.44,INK],[.9,.43,T],[.66,.44,GV],[.62,.44,T],[.36,.45,INK],[.3,.455,WH],[0,.46]],40,CR),...[0,1,2,3,4,5].map(i=>at(mm(ry(i*PI/3+PI/6),tr(1.05,.2,0)),box(.09,.24,.1,CR,.02)))));
 mesh('dbCy',join3(lathe([[0,-.05],[1.42,-.05],[1.42,0],[1.36,.03]],44,DK),lathe([[1.34,.02],[1.3,.07],[1.12,.125,GV],[1.08,.13],[.86,.19,GV],[.82,.195],[.6,.24,GV],[.56,.245,INK],[.47,.26,WH],[.42,.36,WH],[.28,.47,WH],[0,.51]],44,T)));
 mesh('dbGl',lathe([[0,0],[1.5,0],[1.5,.03],[0,.03]],40,T_(.4,1)));mesh('dbHit',lathe([[0,.02],[.9,.02],[.9,.05],[0,.05]],40,T_(.3,.9)));mesh('dbPole',lathe([[0,0],[1,0],[1,1],[0,1]],10,T_(.5,.6)));
 // strike targets: an open drum with lugs and a dark head, and a dark cymbal with a coloured edge
 mesh('dbTD',join3(lathe([[1.16,-.5],[1.16,.06]],48,HULL),lathe([[1.16,.02,CR],[1.24,.02,CR],[1.27,.08,CR],[1.24,.17,CR],[1.17,.19,CR],[1.12,.12,RIM],[.94,.11],[.5,.11,T_(.5,0)],[.44,.11],[0,.11]],48,INK),...[...Array(8)].map((_,i)=>at(mm(ry(i*PI/4+PI/8),tr(1.21,-.12,0)),box(.12,.3,.13,CR,.03)))));
 mesh('dbTC',join3(lathe([[0,-.04],[1.4,-.04],[1.46,-.01]],52,DK),lathe([[1.46,-.01,RIM],[1.45,.05,RIM],[1.26,.08,INK],[1,.13,DIM],[.96,.14,INK],[.72,.18,DIM],[.68,.19,INK],[.42,.23,T_(.5,.1)],[.38,.34,T_(.5,.1)],[.22,.44],[0,.46]],52,CR)));
 // the kick: a bevelled beam with a pale core line. The resting strike line has no core, so it never looks like a note
 for(const[nm,core]of[['dbK',K_('#ffd9b8',.4,.1)],['dbKi',TOP]]){const s=S_(),P=[[-1,0,DK],[-.96,.5,TOP],[-.6,1,TOP],[-.24,1.02,core],[.24,1.02,TOP],[.6,1,TOP],[.96,.5,DK],[1,0]];for(let j=0;j<7;j++)quad(s,[-1,P[j][1],P[j][0]],[-1,P[j+1][1],P[j+1][0]],[1,P[j+1][1],P[j+1][0]],[1,P[j][1],P[j][0]],P[j][2]);for(const x of[-1,1])for(let j=1;j<7;j++){const q=[P[0],P[j],P[j+1]].map(p=>[x,p[1],p[0]]);x<0?tri(s,q[0],q[2],q[1],TOP):tri(s,...q,TOP)}mesh(nm,s)
  // the same beam bent into a hoop round the shell, in three heights: a hoop can't be scaled flat, so fast double kicks pick a lower one
  HOOP.forEach((H,n)=>{const h=S_(),V=(i,j)=>{const a=(i/24-1)*SA,r=SR-P[j][1]*H;return[r*sin(a),SR-r*cos(a),P[j][0]]};for(let i=0;i<48;i++)for(let j=0;j<7;j++)quad(h,V(i,j),V(i,j+1),V(i+1,j+1),V(i+1,j),P[j][2]);mesh(nm+'o'+n,h)})}
 // the shell's chrome hoop, with tension lugs and bolts
 const CRs=K_('#7f858f',.96),HP=[[-.09,-.03],[-.09,.075],[-.06,.1],[.03,.1],[.05,.06]],W=(i,j)=>{const a=(i/28-1)*(SA+.2),r=SR+.085-HP[j][1];return[r*sin(a),SR-r*cos(a),HP[j][0]]},h=S_();for(let i=0;i<56;i++)for(let j=0;j<4;j++)quad(h,W(i,j),W(i,j+1),W(i+1,j+1),W(i+1,j),CRs);for(const i of[0,56])for(let j=1;j<4;j++)i?tri(h,W(i,0),W(i,j),W(i,j+1),CRs):tri(h,W(i,0),W(i,j+1),W(i,j),CRs);
 mesh('dbHoop',join3(h,...[-1.28,-.98,-.62,-.32,0,.32,.62,.98,1.28].map(a=>at(mm(tr((SR+.12)*sin(a),SR-(SR+.12)*cos(a),-.02),rz(a)),join3(box(.07,.09,.2,CRs,.02),at(tr(0,0,-.11),lathe([[0,-.02],[.024,-.02],[.024,.02],[0,.02]],8,CRs)))))))}
const pj=(m,p)=>{const w=m[3]*p[0]+m[7]*p[1]+m[11]*p[2]+m[15];return[(m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12])/w,(m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13])/w]};
// the board's camera, then moved and scaled so the strike line meets this player's (geo) and the far end stays inside their space
const view=(B,g)=>{if(!B.c){const[e,a,f]=B.cam,V=mul(mm(sc(-1,1,1),persp(f*PI/180,1,.1,60)),look(e,a)),y=p=>pj(V,p)[1];B.c={V,s:y(B.at(0,0).p),f:Math.max(y(B.at(0,B.len).p),y(B.at(1,B.len).p)),e:Math.max(...[1,.9,.8].map(x=>pj(V,B.at(x,0).p)[0]))}}
 const{V,s,f,e}=B.c,m=G.P.length>1?1:0,sy=g.sy+B.drop[m]*g.H,kx=g.hw*B.wide[m]/g.W*2/e,ky=Math.min(kx*g.W/g.H,(sy-g.hy*(m||B===BD.deck?1:.68))*2/g.H/(f-s));return mul([kx,0,0,0,0,ky,0,0,0,0,1,0,g.cx/g.W*2-1,1-2*sy/g.H-s*ky,0,1],V)};
const px=(g,VP,p)=>{const[a,b]=pj(VP,p);return[(a+1)/2*g.W,(1-b)/2*g.H]},top=(B,l)=>{const q=B.at(l===4?0:X(l),0),y=l===4?.03:B.ty[l&1]+.05;return[q.p[0]+q.u[0]*y,q.p[1]+q.u[1]*y,0]};
// notes never overlap: each one knows how long it is (in seconds) to the nearest note in its own lane, and to the nearest kick that isn't struck with it
const HALF=[1.2,1.42,1.2,1.42],TALL=[.5,.51,.5,.51],KW=.095;
const gaps=p=>{const N=p.notes,near=l=>{let q=-1e9;const o=N.map(n=>{const d=n.t-q;if(n.l.includes(l))q=n.t;return d});q=1e9;for(let i=N.length-1;i>=0;i--){o[i]=Math.min(o[i],q-N[i].t);if(N[i].l.includes(l))q=N[i].t}return o},L_=[0,1,2,3,4].map(near);return{N,own:L_,kick:L_[4]}};
// and is drawn as big as that gap allows. "back" is how much board a raised point hides behind it from the player's eye, so notes lie flatter toward the far end
// Of the gap between two notes, the far one's front edge gets 36% and the near one's back edge, with whatever its height hides, gets 64%
const fit=(room,back,a0,h0)=>{const n=.36*room,f=.64*room,a=Math.min(a0,n),h=Math.min(h0,(f-a)/back);return{a,h,tilt:clamp(Math.min(n-a,f-a-h*back)/(a*back),0,.2)}};
function draw(p,t,use,bt){meshes();const B=BD[mode()],{len:LEN,z0:Z0,r:R}=B,shell=B===BD.shell,KH=.075,F=floor(B),g=geo(p),VP=view(B,g),VIS=(p.diff===4?1.6:1.9)/S.set.speed*G.rate,zf=q=>(q-t)/VIS,P=performance.now(),on=p.on?1:0,fl=p.flash.map(f=>Math.max(0,1-(P-f)/190)),beat=calm?.3:1-(bt-Math.floor(bt)),N=p.notes,ex=[],edge=on?'#57d0ff':G.P.length>1?PC[p.i]:'#7d879c';
 let e=p.idx;while(e<N.length&&N[e].t<t+VIS)e++;
 const bz=[],kz=[],BT=G.plan.beats,b0=CHART.bar0(G.plan);for(let i=Math.max(0,G.bi-1);i<BT.length&&bz.length<48;i++){const z=zf(BT[i]);if(z>1)break;if(z>0)bz.push(z,(i-b0)%4?0:1)}for(let i=Math.max(0,p.idx-2);i<e&&kz.length<32;i++){const o=N[i];if(o.l.includes(4)&&!(o.hit>>4&1)&&o.st!==3&&o.st!==2)kz.push(zf(o.t),on||o.v&&!o.v.dead&&!o.st?1:0)}
 // the board draws over the stage, so it starts from a clean depth buffer
 gl.depthMask(true);gl.clear(gl.DEPTH_BUFFER_BIT);gl.depthMask(false);gl.useProgram(FL.p);const u=FL.u,nb=bz.length/2,nk=kz.length/2;while(bz.length<48)bz.push(9,0);while(kz.length<32)kz.push(9,0);
 gl.uniformMatrix4fv(u.VP,false,VP);gl.uniform1f(u.on,on);gl.uniform1f(u.T,calm?0:P/1e3%1e3);gl.uniform1f(u.scr,t/VIS*LEN%997);gl.uniform1f(u.out_,p.out?1:0);gl.uniform1f(u.pulse,beat);gl.uniform1f(u.len,LEN);gl.uniform1f(u.shell,shell?1:0);gl.uniform1f(u.nb,nb);gl.uniform1f(u.nk,nk);gl.uniform1fv(u.g,p.held.slice(0,5).map((h,i)=>h?1:fl[i]*.7));gl.uniform1fv(u.f,fl.slice(0,5));gl.uniform3fv(u.lc,[...NC,KC].flatMap(L3));gl.uniform2fv(u.bz,bz);gl.uniform2fv(u.kz,kz);gl.bindVertexArray(F.vao);gl.drawArrays(gl.TRIANGLES,0,F.n);
 Q={};const cue=[0,0,0,0,0];for(let i=p.idx;i<N.length;i++){const o=N[i];if(o.st)continue;const k=Math.max(0,1-(o.t-t)/.55);if(k>0)for(const q of o.l)cue[q]=Math.max(cue[q],k);break}
 const GP=p.dbGap?.N===N?p.dbGap:p.dbGap=gaps(p),wz=LEN/VIS;
 // edges, rail lights and the resting kick line
 const zm=LEN*(1+Z0)/2,zl=LEN*(1-Z0),kf=clamp(Math.max(fl[4],p.held[4]?.5:0)+cue[4]*cue[4]*.7,0,1);
 if(shell){put('dbHoop',tr(0,0,Z0*LEN-.03),WHT,0);for(const s of[-1,1])put('cube',on_(B,s*1.03,.02,LEN/2,sc(.02,.03,LEN)),edge,.05+on*.7+beat*.15)}
 else for(const s of[-1,1]){put('cube',mm(tr(s*1.06,0,zm),sc(.12,.2,zl)),'#24262e',0);put('cube',mm(tr(s*1.09,.11,zm),sc(.022,.05,zl)),'#b5bcc8',0);put('cube',mm(tr(s*1.02,.1,zm),sc(.018,.04,zl)),edge,.05+on*.7+beat*.15);for(const l of[1,3])put('cube',mm(tr(X(l)+s*.222,CY+.006,LEN/2),sc(.012,.018,LEN)),NC[l],.35+fl[l]*.8+beat*.12)}
 put(shell?'dbKio2':'dbKi',shell?sc(1,1,.05):sc(.985,.055,.05),mix3(L3('#2a1109'),L3(KC),kf),-.35+kf*.5+fl[4]*.7);
 // the kit at the strike line. Yellow and blue glow hotter than red and green, so they get a little less
 for(let l=0;l<4;l++){const f=fl[l],h=p.held[l],c=NC[l],k=(1+cue[l]*.06)*R,em=(h?.45:0)+f*.55+cue[l]*cue[l]*.45-(l===1?.12:l===2?.1+cue[2]*cue[2]*.25+f*.15:0),he=(h?.3:f*.45)-(l===1?.15:l===2?.2:0),lit=h||f>0;
  if(l&1){const tilt=mm(rx(-.16+(calm?0:f*.35*sin(P/28))),rz(calm?0:f*.17*sin(P/28)));put('cyl',on_(B,X(l),0,0,sc(.013,B.ty[1]+.045,.013)),'#9aa0ab',.02);put('dbTC',on_(B,X(l),B.ty[1],0,mm(tilt,sc(k*1.02,k,k*1.02))),c,em);if(lit)put('dbHit',on_(B,X(l),B.ty[1]+k*.24,0,mm(tilt,sc(k*1.1,k,k*1.1))),c,he)}
  else{put('dbTD',on_(B,X(l),B.ty[0]-f*.03,0,sc(k*.98)),c,em);if(lit)put('dbHit',on_(B,X(l),B.ty[0]+k*.1,0,sc(k)),c,he)}
  if(f>0&&!calm){const[x,y]=px(g,VP,top(B,l)),w=g.hw*R;ex.push([x,y,0,w*1.7,0,0,-w*1.3,L3(c).map(v=>v*1.3+.05),f*.2,0])}}
 const kick=(z,c,em,w=KW,h=KH)=>shell?put('dbKo'+hoopN(h),mm(tr(0,0,z*LEN),sc(1,1,w)),c,em):put('dbK',mm(tr(0,.004,z*LEN),sc(1,h,w)),c,em);
 // a drum fill opens between two bright gates
 if(p.fw)for(const z of[zf(p.fw.a),zf(p.fw.b)])if(z>Z0&&z<1)kick(z,BLUE,1.2+.5*sin(P/70),KW,KH*.6);
 // two layers: board, kit and kicks first, then the hand notes over a fresh depth buffer, so a note is still in plain view as it lands on its pad
 const Q1=Q,Q2={};for(let i=e-1;i>=Math.max(0,p.idx-14);i--){const o=N[i],z=zf(o.t);if(o.st===3||z<-.045)continue;const gw=o.v&&!o.v.dead&&!o.st,dd=o.st===2,lit=(gw||on)&&!dd,bob=gw&&!calm?.02+.015*sin(P/90+i):0,ge=gw?1.5+.5*sin(P/90):1,zw=z*LEN,kg=o.l.includes(4)?1e9:GP.kick[i]*wz;
  for(const l of o.l){if(o.hit>>l&1)continue;const c=dd?'#4f423f':L3(l===4?KC:NC[l]).map(v=>Math.pow(v,1.2)),at_=(y,m)=>on_(B,X(l),y,zw,m),bk=l===4?0:X(l),qb=B.at(bk,zw),eye=sub(B.cam[0],qb.p),back=Math.max(.8,-eye[2]/dot(eye,qb.u));
   Q=l===4?Q1:Q2;if(l===4){const q=fit(GP.own[4][i]*wz*.9,back,lit?KW*1.45:KW,KH),w=lit?q.a/1.45:q.a;if(lit)shell?put('dbKo2',mm(tr(0,-.006,zw),sc(1,1,q.a)),BLUE,1.3):put('dbK',mm(tr(0,.002,zw),sc(1,q.h*.4,q.a)),BLUE,1.3);kick(z,c,dd?-.4:.1,w,q.h);continue}
   // the notes may use 68% (shell) or 80% (deck) of the gap, so bare board always shows between them. Half-depth a and height h come from that; width only gives a little, so a tight roll still reads as full notes
   const k0=R*(l&1?B.cs:B.ds),gl_=lit?1.18:1,room=Math.min(GP.own[l][i]*wz*(shell?.68:.8),Math.max(.1,2*(kg-KW*1.3))),q=fit(room,back,k0*HALF[l]*gl_,k0*TALL[l]),kz_=q.a/HALF[l]/gl_,kx=k0*(shell?.72+.28*kz_/k0:.86+.14*kz_/k0),ky=q.h/TALL[l],m=mm(rx(-q.tilt),sc(kx,ky,kz_)),y=B.ny[l&1]+(room<.5?0:bob*.5),gm=mm(rx(-q.tilt),sc(k0*HALF[l]*1.18/1.5,ky,q.a/1.5));
   if(l&1&&!shell)put('dbPole',at_(B.base[1],sc(.012,y-B.base[1],.012)),c,dd?-.3:.2);if(lit)put('dbGl',at_(y-.012,gm),BLUE,o.act?1.8+.8*sin(P/60):ge);put(l&1?'dbCy':'dbDr',at_(y,m),c,dd?-.3:l&1?.12:l===2?.08:.2)}}
 gl.depthMask(true);for(const q of[Q1,Q2]){load(q);use(1,VP,LEN);run(q);gl.clear(gl.DEPTH_BUFFER_BIT)}gl.depthMask(false);
 if(on&&!calm)for(const s of[-1,1])ex.push(...bolt(...px(g,VP,B.at(s*1.09,0).p),...px(g,VP,B.at(s*1.09,LEN*.75).p),5,[.25,.9,2],R_(.4,1)));
 return ex}
// where a pad (or the kick line, 4) is on screen: sparks, key names and taps all use it
const spot=(p,l)=>{const g=geo(p),B=BD[mode()];return px(g,view(B,g),top(B,l))};
return{draw,spot}})();
