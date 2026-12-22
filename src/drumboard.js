/* --- drum boards: note boards made only for the drums. S.set.drumBoard picks one; anything else keeps the shared board.
   Each layout is a floor (a cross-section swept away from the player), a camera, and place(x, z): where lane position x (-1..1)
   and distance z (0 = strike line, 1 = far end) land, with the way "right, up, away" point there. Notes, targets and hits all go through place(). --- */
let DB=(()=>{
const FL=prog(`in vec3 p,n;in vec2 m;uniform mat4 VP;out vec3 W,N;out vec2 U;void main(){W=p;N=n;U=m;gl_Position=VP*vec4(p,1.);}`,
`in vec3 W,N;in vec2 U;out vec4 o;uniform float on,T,scr,out_,pulse,kind,len,nb,nk;uniform float g[5],f[5];uniform vec3 lc[5];uniform vec2 bz[24];uniform vec2 kz[16];${NOISE}
void main(){float z=U.y,x=U.x*.5+.5,ax=abs(U.x),l=clamp(floor(x*4.),0.,3.),fx=fract(x*4.);int i=int(l);vec3 n=normalize(N),c;float al=1.,s=z*len+scr,cy=mod(l,2.),fw=fwidth(x*4.),near=max(z,-z*4.);bool in_=ax<=1.;
 float d=clamp(dot(n,normalize(vec3(-.35,.8,-.45))),0.,1.);
 if(kind<1.5){// kit deck: matte stage vinyl in the drum lanes, brushed metal on the raised cymbal rails
  float br=ns(vec2(x*210.,s*.35))*.6+ns(vec2(x*46.,s*.2))*.4,pb=ns(vec2(x*190.,s*24.));c=mix(vec3(.0055,.006,.0085)*(.6+.8*pb),vec3(.022,.023,.028)*(.45+1.1*br),cy);c*=.45+.9*d;c+=lc[i]*(cy>.5?.022:.014)*exp(-near*2.2);
  if(n.y<.6)c=lc[int(clamp(floor(x*4.+(n.x<0.?.12:-.12)),0.,3.))]*.09+vec3(.004);}
 else if(kind<2.5){// shockwave: a dark speaker-cone skin, ripples running out from the kick drum
  float rp=.5+.5*sin(s*24.),pb=ns(vec2(x*150.,s*20.));c=vec3(.005,.0055,.0085)*(.65+.5*pb)+vec3(.0035)*rp*(1.-z)+lc[i]*(.008+.012*smoothstep(.5,.0,abs(fx-.5)))*(1.-z*.6);}
 else if(kind<3.5){// light rails: four tinted strips with open air between them
  float e=min(fx,1.-fx);if(e<.07||!in_)discard;float ed=smoothstep(.07+fw*1.6,.07+fw*.4,e)+smoothstep(.16,.07,e)*.12;c=vec3(.004,.0045,.007)+lc[i]*.018*(1.-z)+lc[i]*ed*(.55+.35*pulse);al=.965;}
 else{// shell: the lacquered maple inside of a drum
  float a=U.x*1.22,gr=ns(vec2(s*1.6+a*.3,a*1.1))*.5+ns(vec2(s*13.,a*2.6))*.3+ns(vec2(s*60.,a*5.))*.2,pl=smoothstep(.02,.0,abs(fract(s*.23)-.5));c=mix(vec3(.03,.0125,.0055),vec3(.115,.05,.02),gr*gr*1.5);c*=(.8+.6*d)*(1.-.5*pl);c+=vec3(.05,.03,.017)*pow(max(0.,1.-abs(a+.42)*3.),3.)*(.5+.5*gr);c=mix(c,c*.35,in_?.35:0.);if(in_)c+=lc[i]*.012;}
 if(on>.5){c=mix(c,c*.5+vec3(.002,.02,.055)*(.8+.4*pulse),.85);c+=vec3(.04,.25,.6)*pow(max(0.,ns(vec2(U.x*5.+T,s*.8))*ns(vec2(U.x*3.-T*.7,s*1.4-T*2.))*1.9-.5),2.)*.4;}
 if(in_){vec3 q=lc[i];float e=exp(-near*(kind>2.5&&kind<3.5?4.5:6.5));c+=q*g[i]*e*.08+q*f[i]*exp(-near*9.)*.26;
  if(kind<2.5||kind>3.5){float b=min(fx,1.-fx)/fw,dv=smoothstep(1.7,.4,b)*step(.002,x)*step(x,.998);if(kind<1.5)dv*=.0;c=mix(c,kind>3.5?vec3(.42,.36,.28):vec3(.2,.22,.27),dv*.7);}
  c+=q*(kind<1.5?.16:.1)*smoothstep(1.5,.4,abs(fx-.5)/fw)*(1.-z)*(kind>2.5&&kind<3.5?1.6:1.);
  // beat lines, bar lines stronger; a soft pool of light under each kick
  for(int j=0;j<24;j++){if(float(j)>=nb)break;float w=(bz[j].y>.5?.0055:.0026)*(kind>1.5&&kind<2.5?.8:1.),q2=abs(z-bz[j].x);float a=smoothstep(w+fwidth(z)*.8,w-fwidth(z)*.2,q2);c=mix(c,bz[j].y>.5?vec3(.42,.44,.5):vec3(.13,.14,.17),a*(bz[j].y>.5?.85:.75));}
  for(int j=0;j<16;j++){if(float(j)>=nk)break;float q2=abs(z-kz[j].x)*7.;c+=(kz[j].y>.5?vec3(.05,.35,.8):lc[4])*exp(-q2*q2*26.)*.13;}
 }
 float fade=kind>1.5&&kind<2.5?1.:smoothstep(1.,.84,z);c=mix(c,vec3(dot(c,vec3(.3))),out_*.8);al*=fade*(1.-out_*.3);o=vec4(c*al,al*.99);}`);
/* floors: a cross-section of [x across the lanes, x, y, normal x, normal y] swept from just in front of the strike line to the far end */
const floor=(sec,pos,z0,nz)=>{const D=[],V=(q,z)=>{const r=pos(q,z);D.push(...r.p,...r.n,q[0],z)};for(let i=0;i<sec.length-1;i+=1){if(sec[i].br)continue;for(let j=0;j<nz;j++){const a=z0+(1-z0)*j/nz,b=z0+(1-z0)*(j+1)/nz;V(sec[i],a);V(sec[i+1],a);V(sec[i+1],b);V(sec[i],a);V(sec[i+1],b);V(sec[i],b)}}
 const vao=gl.createVertexArray(),b=gl.createBuffer();gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(D),gl.STATIC_DRAW);[[0,3,0],[1,3,12],[3,2,24]].forEach(([l,c,f])=>{gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,c,gl.FLOAT,false,32,f)});gl.bindVertexArray(null);return{vao,n:D.length/8}};
/* a rounded bar bent along a curve, for kicks and rims. pt(u) gives point, out (away along the board) and up at u in 0..1 */
const sweep=(pt,n,prof,k)=>{const s=S_(),R=i=>{const q=pt(i/n);return prof.map(([a,b])=>add(add(q.p,q.o,a),q.u,b))};let A=R(0);for(let i=0;i<n;i++){const B=R(i+1);for(let j=0;j<prof.length-1;j++)quad(s,A[j],A[j+1],B[j+1],B[j],prof[j][2]||k);A=B}for(const[e,w]of[[R(0),0],[R(n),1]])for(let j=1;j<prof.length-1;j++)w?tri(s,e[0],e[j],e[j+1],k):tri(s,e[0],e[j+1],e[j],k);return s};
// the kick owns orange: deep enough never to be mistaken for the yellow hi-hat, and nothing else on the board uses it
const KC='#ff4d00',NC=['#f5222a','#ffcf14','#1558ff','#22cc33'],DK=()=>K_('#050507',.3),CR=()=>K_('#7f858f',.96),FTH=1.02,FR=1.75,SPH=1.22,SR=1.12;
let made=0;function meshes(){if(made)return;made=1;const T=T_(.8,.1),GV=K_('#6a6a6a',.6,0,1),WH=K_('#fff6e6',.3,.12),INK=K_('#08080b',.55);
 // drum note: a short lacquered shell, chrome hoop, coloured head with a white dot. Cymbal note: a wide thin hammered disc, bright bell
 mesh('dbDr',join3(lathe([[0,-.02],[1.2,-.02],[1.2,.05],[0,.05]],40,DK()),lathe([[1.0,.03],[1.0,.36]],40,T_(.75,.2)),lathe([[1.0,.32,CR()],[1.1,.33,CR()],[1.12,.38,CR()],[1.1,.47,CR()],[1.02,.49,CR()],[.97,.44,INK],[.9,.43,T],[.66,.44,GV],[.62,.44,T],[.36,.45,INK],[.3,.455,WH],[.0,.46]],40,CR()),...[0,1,2,3,4,5].map(i=>at(mm(ry(i*PI/3+PI/6),tr(1.05,.2,0)),box(.09,.24,.1,CR(),.02)))));
 mesh('dbCy',join3(lathe([[0,-.05],[1.42,-.05],[1.42,.0],[1.36,.03]],44,DK()),lathe([[1.34,.02,T],[1.3,.07,T],[1.12,.125,GV],[1.08,.13,T],[.86,.19,GV],[.82,.195,T],[.6,.24,GV],[.56,.245,INK],[.47,.26,WH],[.42,.36,WH],[.28,.47,WH],[0,.51]],44,T)));
 mesh('dbGl',lathe([[0,.0],[1.5,.0],[1.5,.03],[0,.03]],40,T_(.4,1)));mesh('dbPole',lathe([[0,0],[1,0],[1,1],[0,1]],10,T_(.5,.6)));
 // strike targets: an open drum with lugs and a dark head, and a dark cymbal with a lit edge
 mesh('dbTD',join3(lathe([[1.16,-.5,K_('#121318',.8)],[1.16,.06]],48,K_('#121318',.8)),lathe([[1.16,.02,CR()],[1.24,.02,CR()],[1.27,.08,CR()],[1.24,.17,CR()],[1.17,.19,CR()],[1.12,.12,T_(.6,.2)],[.94,.11,INK],[.5,.11,T_(.5,.0)],[.44,.11,INK],[0,.11]],48,INK),...[...Array(8)].map((_,i)=>at(mm(ry(i*PI/4+PI/8),tr(1.21,-.12,0)),box(.12,.3,.13,CR(),.03)))));
 mesh('dbTC',join3(lathe([[0,-.04],[1.4,-.04],[1.46,-.01]],52,DK()),lathe([[1.46,-.01,T_(.6,.2)],[1.45,.05,T_(.6,.2)],[1.26,.08,INK],[1.0,.13,K_('#1b1c22',.9)],[.96,.14,INK],[.72,.18,K_('#1b1c22',.9)],[.68,.19,INK],[.42,.23,T_(.5,.1)],[.38,.34,T_(.5,.1)],[.22,.44,CR()],[0,.46]],52,CR())));
 mesh('dbHit',lathe([[0,.02],[.9,.02],[.9,.05],[0,.05]],40,T_(.3,.9)));
 // kicks: a bevelled beam with a white core line, straight, bent round the blast, or bent round the shell
 const pf=(w,h,CO=K_('#ffd9b8',.4,.1))=>[[-w,0,DK()],[-w*.96,h*.5,T_(.7,.4)],[-w*.6,h,T_(.7,.4)],[-w*.24,h*1.02,CO],[w*.24,h*1.02,T_(.7,.4)],[w*.6,h,T_(.7,.4)],[w*.96,h*.5,DK()],[w,0]],k=T_(.7,.4);
 for(const[i,CO]of[['',undefined],['i',k]]){// "i": the resting strike line, without the bright core, so it never looks like a note
 mesh('dbK1'+i,sweep(u=>({p:[u*2-1,0,0],o:[0,0,1],u:[0,1,0]}),1,pf(1,1,CO),k));
 mesh('dbK2'+i,sweep(u=>{const a=(u*2-1)*FTH;return{p:[sin(a),0,-cos(a)],o:[-sin(a),0,cos(a)],u:[0,1,0]}},56,pf(.034,.036,CO),k))}
 mesh('dbR2',sweep(u=>{const a=(u*2-1)*(FTH+.045);return{p:[sin(a),0,-cos(a)],o:[-sin(a),0,cos(a)],u:[0,1,0]}},64,[[-.018,-.05],[-.018,.012],[-.012,.02],[.012,.02],[.018,.012],[.018,-.05]],CR()));
 const sh=(e,R)=>u=>{const a=(u*2-1)*(SPH+e);return{p:[R*sin(a),SR-R*cos(a),0],o:[0,0,1],u:[-sin(a),cos(a),0]}};
 for(const[i,c]of[['',K_('#ffd9b8',.4,.1)],['i',k]])mesh('dbK4s'+i,sweep(sh(0,SR),48,[[-.09,0,DK()],[-.085,.035,T_(.7,.4)],[-.055,.075,T_(.7,.4)],[-.022,.077,c],[.022,.077,T_(.7,.4)],[.055,.075,T_(.7,.4)],[.085,.035,DK()],[.09,0]],k));
 mesh('dbR4',join3(sweep(sh(.2,SR+.085),56,[[-.09,-.03],[-.09,.075],[-.06,.1],[.03,.1],[.05,.06]],CR()),...[-1.28,-.98,-.62,-.32,0,.32,.62,.98,1.28].map(a=>at(mm(tr((SR+.12)*sin(a),SR-(SR+.12)*cos(a),-.02),rz(a)),join3(box(.07,.09,.2,CR(),.02),at(tr(0,0,-.11),lathe([[0,-.02],[.024,-.02],[.024,.02],[0,.02]],8,CR())))))));
 // the kick drum that fires the shockwave: hoop, claws, front head with the Strayborn mark's fang chevrons
 {const F=ccw([[-1.2,.45],[0,-.35],[1.2,.45],[1.2,-.08],[0,-.9],[-1.2,-.08]]),up=rx(-PI/2),cv_=(k,y)=>at(tr(0,y,-.115),slab(F.map(p=>[p[0]*k,p[1]*k]),.02,.004,K_('#f4ecd8',.4,.25)));
  mesh('dbBD',join3(at(up,join3(lathe([[1,-.1],[1,.42]],56,K_('#17181d',.85)),lathe([[.93,.09,K_('#0c0d11',.5)],[.6,.095,K_('#0c0d11',.5)],[0,.1]],56,K_('#0c0d11',.5)),lathe([[.93,.06,T_(.6,.6)],[.93,.1,T_(.6,.6)],[.965,.12,CR()],[1.03,.12,CR()],[1.05,.09,CR()],[1.05,-.02,CR()],[1,-.04]],56,CR()))),cv_(.44,.2),cv_(.34,-.12)))}}
/* layouts */
const flat=(k,y=()=>0)=>(x,z)=>({p:[x,y(x),z*k.L],R:[1,0,0],U:[0,1,0],F:[0,0,1],k:1});
const L={
 // 1. the shared highway's shape, with the cymbal lanes lifted on rails and a real kit waiting at the strike line
 deck:{kind:1,L:5.6,cam:[[0,1.75,-3],[0,0,1.6],50],fit:[.4,.82,1],kick:'dbK1',r:.185,cs:.86,ds:.96,z0:-.17,cy:.09,
  sec:()=>{const o=[],w=.03;for(let l=0;l<4;l++){const a=-1+l*.5,b=a+.5;if(l&1){o.push([a+.001,a,0,-1,.2],[a+.002,a+w,.09,-1,.2]);o.at(-1).br=1;o.push([a+w,a+w,.09,0,1],[b-w,b-w,.09,0,1]);o.at(-1).br=1;o.push([b-.002,b-w,.09,1,.2],[b-.001,b,0,1,.2]);o.at(-1).br=1}else{o.push([a,a,0,0,1],[b,b,0,0,1]);o.at(-1).br=1}}return o},
  pos(q,z){return{p:[q[1],q[2],z*this.L],n:nrm([q[3],q[4],0])}},place(x,z){return{p:[x,0,z*this.L],R:[1,0,0],U:[0,1,0],F:[0,0,1],k:1}}},
 // 2. notes blast out of a kick drum along four wedges; a kick is a ring that sweeps the whole fan
 wave:{kind:2,L:1.36,cam:[[0,3.3,-4.1],[0,0,-.7],36],fit:[.4,.84,1.42],kick:'dbK2',r:.165,cs:.74,ds:.84,z0:-.05,
  sec:()=>[...Array(65)].map((_,i)=>[i/32-1]),
  pos(q,z){const r=FR-z*this.L,a=q[0]*FTH;return{p:[r*sin(a),0,FR-FR*0-r*cos(a)-FR],n:[0,1,0]}},
  place(x,z){const r=FR-z*this.L,a=x*FTH;return{p:[r*sin(a),0,-r*cos(a)],R:[cos(a),0,sin(a)],U:[0,1,0],F:[-sin(a),0,cos(a)],k:.3+.7*r/FR,rr:r}}},
 // 3. seen from above, with four separate rails of light dropping straight onto the kit; even spacing top to bottom
 drop:{kind:3,L:3.25,cam:[[0,12,-10],[0,0,1.6],17],fit:[.17,.8,.74],kick:'dbK1',r:.17,cs:.9,ds:.92,z0:-.0,cy:.1,
  sec:()=>[[-1,-1,0,0,1],[1,1,0,0,1]],pos(q,z){return{p:[q[1],0,z*this.L],n:[0,1,0]}},place(x,z){return{p:[x,0,z*this.L],R:[1,0,0],U:[0,1,0],F:[0,0,1],k:1}}},
 // 4. looking down the inside of a giant drum; lanes curve up its walls and a kick is a glowing hoop
 shell:{kind:4,L:6.2,cam:[[0,1.72,-2.9],[0,.3,1.6],50],fit:[.36,.85,1.12],kick:'dbK4s',r:.2,cs:.82,ds:.92,z0:-.03,
  sec:()=>[...Array(73)].map((_,i)=>[(i/36-1)*1.155]),
  pos(q,z){const a=q[0]*SPH;return{p:[SR*sin(a),SR-SR*cos(a),z*this.L],n:[-sin(a),cos(a),0]}},
  place(x,z){const a=x*SPH;return{p:[SR*sin(a),SR-SR*cos(a),z*this.L],R:[cos(a),sin(a),0],U:[-sin(a),cos(a),0],F:[0,0,1],k:1}}}};
const M=(q,x=0,y=0,z=0,s=I())=>mm([...q.R,0,...q.U,0,...q.F,0,q.p[0]+q.R[0]*x+q.U[0]*y+q.F[0]*z,q.p[1]+q.R[1]*x+q.U[1]*y+q.F[1]*z,q.p[2]+q.R[2]*x+q.U[2]*y+q.F[2]*z,1],s);
const pj=(m,p)=>{const w=m[3]*p[0]+m[7]*p[1]+m[11]*p[2]+m[15];return[(m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12])/w,(m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13])/w]};
// the layout's camera, then moved and scaled so the strike line and the far end land where this player's board belongs
function view(D,g){const[e,a,f]=D.cam,V=mul(mm(sc(-1,1,1),persp(f*PI/180,1,.1,60)),look(e,a)),s=pj(V,D.place(0,0).p),t=pj(V,D.place(0,1).p),b=Math.max(...[...Array(21)].map((_,i)=>pj(V,D.place(i/10-1,0).p)[0])),[hy,sy,wk]=D.fit,multi=G.P.length>1,Y0=1-2*(multi?g.sy:g.H*sy)/g.H,Y1=1-2*(multi?g.hy:g.H*hy)/g.H,kx=g.hw*wk/g.W*2/b,k1=kx*g.W/g.H,ky=multi?Math.min(k1,(Y1-Y0)/(t[1]-s[1])):k1;return mul([kx,0,0,0,0,ky,0,0,0,0,1,0,g.cx/g.W*2-1,Y0-s[1]*ky,0,1],V)}
function draw(p,t,use,bt){const D=L[S.set.drumBoard];if(!D)return null;meshes();D.fl??=floor(D.sec(),D.pos.bind(D),D.z0,D.kind===2?40:24);
 const g=geo(p),VP=view(D,g),VIS=(p.diff===4?1.6:1.9)/S.set.speed*G.rate,zf=q=>(q-t)/VIS,P=performance.now(),on=p.on?1:0,fl=p.flash.map(f=>Math.max(0,1-(P-f)/190)),beat=calm?.3:1-(bt-Math.floor(bt)),X=l=>-.75+l*.5,N=p.notes,r=D.r,kd=D.kind,ex=[],pc=on?'#57d0ff':G.P.length>1?PC[p.i]:'#7d879c',deck=kd===1,CY=D.cy||0,blue='#35c4ff';
 let e=p.idx;while(e<N.length&&N[e].t<t+VIS)e++;
 const bz=[],kz=[],BT=G.plan.beats,b0=CHART.bar0(G.plan);for(let i=Math.max(0,G.bi-1);i<BT.length&&bz.length<48;i++){const z=zf(BT[i]);if(z>1)break;if(z>0)bz.push(z,(i-b0)%4?0:1)}for(let i=Math.max(0,p.idx-2);i<e&&kz.length<32;i++){const o=N[i];if(o.l.includes(4)&&!(o.hit>>4&1)&&o.st!==3&&o.st!==2)kz.push(zf(o.t),on||o.v&&!o.v.dead&&!o.st?1:0)}
 gl.depthMask(true);gl.clear(gl.DEPTH_BUFFER_BIT);gl.depthMask(false);gl.useProgram(FL.p);const u=FL.u;gl.uniformMatrix4fv(u.VP,false,VP);for(const[k,v]of[['on',on],['T',calm?0:P/1e3%1e3],['scr',t/VIS*D.L%997],['out_',p.out?1:0],['pulse',beat],['kind',kd],['len',D.L],['nb',bz.length/2],['nk',kz.length/2]])u[k]&&gl.uniform1f(u[k],v);gl.uniform1fv(u.g,p.held.slice(0,5).map((h,i)=>h?1:fl[i]*.7));gl.uniform1fv(u.f,fl.slice(0,5));gl.uniform3fv(u.lc,[...NC,KC].flatMap(L3));while(bz.length<48)bz.push(9,0);while(kz.length<32)kz.push(9,0);gl.uniform2fv(u.bz,bz);gl.uniform2fv(u.kz,kz);gl.bindVertexArray(D.fl.vao);gl.drawArrays(gl.TRIANGLES,0,D.fl.n);
 Q={};const cue=[0,0,0,0,0];for(let i=p.idx;i<N.length;i++){const o=N[i];if(o.st)continue;const k=Math.max(0,1-(o.t-t)/.55);if(k>0)for(const q of o.l)cue[q]=Math.max(cue[q],k);break}
 const f4=Math.max(fl[4],p.held[4]?.5:0),kf=clamp(f4+cue[4]*cue[4]*.7,0,1),kc=mix3(L3('#2a1109'),L3(KC),kf),ke=-.35+kf*.5+f4*.7;
 // frame of the board
 if(kd===1){for(const s of[-1,1]){put('cube',mm(tr(s*1.06,.0,(D.L+D.z0*D.L)/2),sc(.12,.2,D.L*(1-D.z0))),'#24262e',0);put('cube',mm(tr(s*1.09,.11,(D.L+D.z0*D.L)/2),sc(.022,.05,D.L*(1-D.z0))),'#b5bcc8',0);put('cube',mm(tr(s*1.02,.1,(D.L+D.z0*D.L)/2),sc(.018,.04,D.L*(1-D.z0))),pc,.05+on*.7+beat*.15)}for(const l of[1,3])for(const s of[-1,1])put('cube',mm(tr(X(l)+s*.222,CY+.006,D.L/2),sc(.012,.018,D.L)),NC[l],.35+fl[l]*.8+beat*.12);put('dbK1i',mm(tr(0,.0,-.0),sc(.985,.055,.05)),kc,ke)}
 else if(kd===2){for(const s of[-1,1])put('cube',mm(tr(s*sin(FTH+.02)*(FR-D.L*.5),.02,-cos(FTH+.02)*(FR-D.L*.5)),mm(ry(s*(FTH+.02)*-1),sc(.03,.07,D.L+.06))),pc,.05+on*.7+beat*.15);put('dbR2',mm(tr(0,-.0,0),sc(FR+.0)),WHT,0);put('dbK2i',sc(FR,FR*.6,FR),kc,ke);
  const kp=f4*.07;put('dbBD',mm(tr(0,.17,-.04),sc((FR-D.L)*(.8+kp))),kc,.15+f4*1.6+cue[4]*.4)}
 else if(kd===3){put('dbK1i',mm(tr(0,-.02,0),sc(1.02,.05,.035)),kc,ke)}
 else{put('dbR4',tr(0,0,D.z0*D.L-.03),WHT,0);for(const s of[-1,1]){const q=D.place(s*1.03,.5);put('cube',M(q,0,.02,0,sc(.02,.03,D.L)),pc,.05+on*.7+beat*.15)}put('dbK4si',sc(1,.7,.6),kc,ke)}
 // the kit at the strike line
 for(let l=0;l<4;l++){const q=D.place(X(l),0),f=fl[l],h=p.held[l],c=NC[l],k=(1+cue[l]*.06)*r*q.k,em=(h?.45:0)+f*.55+cue[l]*cue[l]*.45-(l===1?.12:l===2?.1+cue[2]*cue[2]*.25+f*.15:0);if(l&1){const y=CY+.1,wob=calm?0:f*.35*sin(P/28);put('cyl',M(q,0,0,0,sc(.013,y+.05,.013)),'#9aa0ab',.02);put('dbTC',M(q,0,y,0,mm(rx(-.16+wob),rz(wob*.5),sc(k*1.02,k,k*1.02))),c,em);if(h||f>0)put('dbHit',M(q,0,y+k*.24,0,mm(rx(-.16+wob),sc(k*1.1,k,k*1.1))),c,(h?.3:f*.45)-(l===1?.15:l===2?.2:0))}else{const y=kd===3?.1:.12;put('dbTD',M(q,0,y-(f*.03),0,sc(k*.98)),c,em);if(h||f>0)put('dbHit',M(q,0,y+k*.1,0,sc(k)),c,(h?.3:f*.45)-(l===1?.15:l===2?.2:0))}
  if(f>0&&!calm){const[a,b]=pj(VP,M(q,0,.14,0).slice(12,15)),x=(a+1)/2*g.W,y=(1-b)/2*g.H,w=g.hw*r*D.fit[2];ex.push([x,y,0,w*1.7,0,0,-w*1.3,L3(c).map(v=>v*1.3+.05),f*.2,0])}}
 // a drum fill opens between two bright gates
 if(p.fw)for(const z of[zf(p.fw.a),zf(p.fw.b)])if(z>D.z0&&z<1)kick(z,blue,1.2+.5*sin(P/70),.6);
 function kick(z,c,em,h=1){const q=D.place(0,z);if(kd===2)put('dbK2',sc(q.rr,q.rr*1.15*h,q.rr),c,em);else if(kd===4)put('dbK4s',tr(0,.004,z*D.L),c,em);else put('dbK1',mm(tr(0,.004,z*D.L),sc(deck?1:.985,(deck?.075:.07)*h,deck?.095:.062)),c,em)}
 for(let i=e-1;i>=Math.max(0,p.idx-14);i--){const o=N[i],z=zf(o.t);if(o.st===3||z<Math.max(D.z0,-.045))continue;const gw=o.v&&!o.v.dead&&!o.st,dd=o.st===2,lit=(gw||on)&&!dd;
  for(const l of o.l){if(o.hit>>l&1)continue;const c=dd?'#4f423f':L3(l===4?KC:NC[l]).map(v=>Math.pow(v,1.2)),bob=gw&&!calm?.02+.015*sin(P/90+i):0;
   if(l===4){if(lit){const q=D.place(0,z);if(kd===2)put('dbK2',sc(q.rr+.035,q.rr*.5,q.rr+.035),blue,1.4);else if(kd===4)put('dbK4s',mm(tr(0,0,z*D.L-.05),sc(1,1,1.25)),blue,1.2);else put('dbK1',mm(tr(0,.002,z*D.L),sc(1.0,.03,.14)),blue,1.3)}kick(z,c,dd?-.4:.1);continue}
   const q=D.place(X(l),z),k=r*q.k*.94;
   if(l&1){const y=CY+.1*q.k+bob,k=r*q.k*D.cs;put('dbPole',M(q,0,CY,0,sc(.012*q.k,y-CY,.012*q.k)),c,dd?-.3:.2);if(lit)put('dbGl',M(q,0,y-.02,0,mm(rx(-.2),sc(k*1.12,k,k*1.12))),blue,gw?1.5+.5*sin(P/90):1);put('dbCy',M(q,0,y,0,mm(rx(-.2),sc(k))),c,dd?-.3:.12)}
   else{if(lit)put('dbGl',M(q,0,.012+bob,0,sc(k*.98,k,k*.98)),blue,gw?1.5+.5*sin(P/90):1);put('dbDr',M(q,0,.045*q.k+bob,0,mm(rx(-.2),sc(k*D.ds,k*1.05,k*D.ds))),c,dd?-.3:l===2?.08:.2)}
   if(o.act&&!dd)put('dbGl',M(q,0,.01,0,sc(k*1.3,k,k*1.3)),blue,1.8+.8*sin(P/60))}}
 load(Q);gl.depthMask(true);use(1,VP,kd===2?99:D.L);run(Q);gl.depthMask(false);
 return ex}
// where a hit lands on screen, for the sparks: [x, y, lane width]
const spot=(p,l)=>{const D=L[S.set.drumBoard];if(!D)return null;const g=geo(p),[a,b]=pj(view(D,g),M(D.place(l===4?0:-.75+l*.5,0),0,.1,0).slice(12,15));return[(a+1)/2*g.W,(1-b)/2*g.H,g.hw*D.r*D.fit[2]*2.5]};
return{draw,L,view,spot}})();
