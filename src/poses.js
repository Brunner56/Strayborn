/* ---------- performances: what each player does with the music ----------
   A performance is layered so nobody repeats one loop:
   - choreo() reads the part and gives every two bars a move (groove, headbang, lunge, step-touch, stomp ...) that suits it:
     fast riffs get crouches and headbangs, long notes get lean-backs, gaps get the crowd going
   - MOVES says what the body does during a move; moves cross-fade, and the feet walk from one stance to the next instead of sliding
   - each player adds what is theirs: strumming, the microphone and the free hand, the sticks
   Everything is a pure function of the beat, so clip_test.js and wrist_test.js can play it outside the game. */
function POSES(K){const{sin,cos,abs,max,min,PI,exp,pow,sqrt,floor,hypot}=Math,{ap,mm,tr,rx,ry,rz,nz,add,sub,mix,cl,grip,guitar,fret,strum,basis,orth,colm}=K,sm=(a,b,x)=>{x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x)},lerp=(a,b,t)=>a+(b-a)*t,frac=x=>x-floor(x);
const hash=n=>{n=Math.imul(n^n>>>16,0x45d9f3b)>>>0;n=Math.imul(n^n>>>16,0x45d9f3b)>>>0;return((n^n>>>16)>>>0)/4294967296};
/* --- timing shapes, all in beats --- */
const dip=b=>.5+.5*cos(b*2*PI+.35);                                             // knees give on the beat
const whip=b=>{const f=frac(b);return f<.58?1-1.1*sm(0,.58,f):-.1+1.1*sm(.58,1,f)}; // a headbang: thrown down onto the beat, slower back up, a touch past upright
const sway=b=>{const s=sin(b*PI/2);return s/sqrt(.22+.78*s*s)};                    // weight goes over one leg and stays there a moment
const pulse=(b,a,c)=>b<=a||b>=c?0:sin((b-a)/(c-a)*PI);
/* --- the moves. b beat, u beats into this move, m which side the rest of the band is on, h a random number for this phrase.
   x y z pelvis, lean/side chest over pelvis, tw/hip twist of chest and hips, roll shoulders, hp hy hr head (nod, turn, tilt), ga gy guitar: neck up, whole thing up,
   R L feet: [heel up, toe up, lift, sideways, forward] --- */
const KEYS=['x','y','z','lean','side','tw','hip','roll','hp','hy','hr','ga','gy'];
const MOVES={
 groove:(b,u,m,h)=>{const s=sway(b+h*4),d=dip(b);return{x:s*.065,y:-d*.036,lean:.05+d*.03,side:s*-.012,tw:s*.08,hip:s*-.12,roll:s*.06,hp:.04+whip(b)*.17,hy:m*.1,hr:s*.07,R:[max(0,s)*(.12+.2*dip(b+.5)),0,0,0,0],L:[max(0,-s)*(.12+.2*dip(b+.5)),0,0,0,0]}},
 bang:(b,u,m,h)=>{const g=sm(3.4,4.4,u),w=lerp(whip(b/2),whip(b)*.72,g),l=lerp(whip(b/2-.05),whip(b-.07)*.72,g),s=sin(b*PI/4);return{gy:.03+w*.05,y:-.015-w*.02,z:-w*.06,lean:.09+w*.17,tw:s*.06,roll:s*.03,hp:-.04+l*.5,hr:s*.12,hy:s*.08}},
 lunge:(b,u,m,h)=>{const s=sin(b*PI-.4),g=sm(1.5,2.5,u);return{z:s*.085,y:-.035-abs(s)*.02,lean:.05+s*.12,tw:-.3,hip:-.2,hp:.06+whip(b/2)*.24,hy:.2,ga:-s*.05,R:[max(0,s)*.42*g,0,0,0,0],L:[0,max(0,-s)*.3*g,0,0,0]}},
 leanback:(b,u,m,h)=>{const s=sin(b*PI/4+h*6),g=dip(b/2);return{z:.055,y:-.06-g*.015,x:s*.03,lean:-.13-g*.015,side:s*.02,tw:.06+s*.08,roll:-.05*m,hp:-.24+s*.04,hr:.1*s,hy:.1+s*.12,ga:.17+s*.05,R:[.12,0,0,0,0]}},
 crouch:(b,u,m,h)=>{const d=dip(b),s=sin(b*PI/4+h*6);return{x:s*.03,gy:.075,y:-.03-d*.018,z:-.07,lean:.16+d*.025,tw:s*.09,hip:s*.04,roll:s*.04,hp:-.02+d*.1,hy:.3+s*.1,hr:-.08}},
 mate:(b,u,m,h)=>{const s=sway(b),d=dip(b);return{x:s*.035,y:-d*.03,lean:.06+d*.025,tw:m*.38+s*.05,hip:m*.27,roll:s*.04,hp:.03+whip(b)*.2,hy:m*.36,hr:-m*.05+s*.05,R:[0,m<0?dip(b)*.18:0,0,0,0],L:[0,m>0?dip(b)*.18:0,0,0,0]}},
 stomp:(b,u,m,h)=>{const g=u>=2?1:0,f=frac(b/2),up=g*(f>.45?pulse(f,.45,1.0):0),hit=(u>3?1:0)*(f<.5?1-sm(0,.4,f):sm(.86,1,f)),lift=[max(0,f>.45?sin((f-.45)/.55*PI):0)*.7*g,0,pow(up,.8)*.13,0,up*.05];return{x:h<.5?up*.05:-up*.05,y:-dip(b)*.02-hit*.04+up*.01,lean:.05+hit*.08,roll:(h<.5?-1:1)*up*.05,tw:(h<.5?1:-1)*up*.08,hp:.02+hit*.3+whip(b)*.05,hr:(h<.5?1:-1)*up*.08,R:h<.5?lift:0,L:h<.5?0:lift}},
 step:(b,u,m,h)=>{const q=h<.5?1:-1,st=a=>sm(a+.1,a+.8,u),lf=a=>pulse(u,a+.1,a+.8),D=.17*q,o1=st(1.9),o2=st(2.9),c1=st(3.9),c2=st(4.9),A=[lf(1.9)*.3+lf(4.9)*.3,0,(lf(1.9)+lf(4.9))*.055,D*(o1-c2),0],B=[lf(2.9)*.3+lf(3.9)*.3,0,(lf(2.9)+lf(3.9))*.055,D*(o2-c1),0],k=u>5.8?dip(b)*sm(5.8,6.2,u)*sm(8,7.6,u):0,t=lf(1.9)+lf(2.9)-lf(3.9)-lf(4.9);A[1]+=k*.22;return{y:-dip(b)*.035,lean:.055,side:-q*t*.015,tw:q*t*.09,hip:q*t*-.05,roll:-q*t*.045,hp:.04+whip(b)*.17,hy:m*.08+q*t*.1,hr:q*t*.06,L:q>0?A:B,R:q>0?B:A}},
 drive:(b,u,m,h)=>{const d=dip(b),s=sin(b*PI/4);return{x:s*.03,y:-.03-d*.045,lean:.1+d*.03,tw:s*.06,roll:sin(b*PI)*.02,hp:.05+whip(b)*.24,hy:s*.15,hr:s*.06,R:[(1-d)*.17,0,0,0,0],L:[(1-dip(b+.06))*.17,0,0,0,0]}},
 hype:(b,u,m,h)=>{const d=dip(b),s=sway(b/2+h*3);return{x:s*.03,y:.005-d*.05,lean:.03+d*.04,tw:s*.08+.05,roll:.03+s*.02,hp:-.08+whip(b)*.12,hy:s*.22,hr:s*.05,R:[(1-d)*.3,0,0,0,0],L:[(1-d)*.3,0,0,0,0]}},
 sing:(b,u,m,h)=>{const s=sway(b/2+h*3),d=dip(b);return{x:s*.05,y:-d*.022,lean:.06+d*.015,side:s*-.01,tw:s*.12,hip:s*-.08,roll:s*.04,hp:.02+d*.05,hy:s*.2,hr:s*.08,R:[max(0,s)*.22,0,0,0,0],L:[max(0,-s)*.22,0,0,0,0]}},
 reach:(b,u,m,h)=>{const s=sin(b*PI/4+h*6),d=dip(b/2);return{x:s*.02,y:-.05-d*.03,z:.06,lean:.15+d*.03,tw:.1+s*.08,roll:s*.03,hp:-.12,hy:s*.22,hr:s*.08,R:[.3,0,0,0,0]}},
 belt:(b,u,m,h)=>{const s=sin(b*PI/4),d=dip(b/2);return{y:-.07-d*.02,z:.02,lean:-.03+s*.02,x:s*.03,tw:s*.1,roll:s*.04,hp:-.16-d*.05,hy:s*.12,hr:.08*s}}};
/* where the feet stand in each move: right [x, z, turn-out], left [x, z, turn-out]; w widens it for guitarists, who plant themselves */
const STAND={base:[[-.35,-.09,-.12],[.35,.07,.05]],wide:[[-.41,-.05,-.14],[.41,.03,.1]],front:[[-.29,-.25,-.25],[.27,.25,0]],near:[[-.25,-.03,-.06],[.25,.04,.06]]},STANCE={bang:'wide',lunge:'front',leanback:'front',crouch:'wide',step:'near',drive:'wide',hype:'near',sing:'base',reach:'front',belt:'wide'};
// how far the whole body turns: towards the rest of the band, or side-on to the crowd
const TURN={mate:.4,lunge:-.3,crouch:.14};
/* --- choosing the moves: one per eight beats, never the same twice running --- */
const POOLS={g:{fast:['crouch','bang','drive','stomp','bang'],mid:['groove','lunge','step','mate','stomp','bang','groove','drive'],long:['leanback','lunge','leanback'],rest:['hype','step']},
 b:{fast:['drive','groove','bang','mate'],mid:['groove','step','mate','lunge','groove','stomp'],long:['leanback','groove','mate'],rest:['hype','step']},
 v:{fast:['sing','reach','stomp','sing'],mid:['sing','step','reach','groove','belt'],long:['belt','reach'],rest:['bang','hype','step','groove']},
 d:{fast:['drive','bang','groove'],mid:['groove','mate','bang','drive'],long:['groove'],rest:['hype','groove']}};
const SPAN=8,ALL={g:['groove','bang','lunge','leanback','crouch','mate','stomp','step','drive','hype'],v:['sing','reach','belt','step','stomp','groove','bang','hype'],d:['groove','bang','drive','mate','hype']};ALL.b=ALL.g;
// ev: the part's notes, beats: when each beat falls. Very fast songs are felt at half speed, so nobody thrashes about like a cartoon
const choreo=(kind,ev,beats,seed=0)=>{const n=beats.length,sp=(beats[n-1]-beats[0])/max(1,n-1)||.5,rate=sp<.4?.5:1,out=[],at=i=>i<0?beats[0]+i*sp:i>=n?beats[n-1]+(i-n+1)*sp:beats[i];let j=0,last='',lx=0;
 for(let i=0;i*SPAN/rate<n+SPAN;i++){const t0=at(i*SPAN/rate),t1=at((i+1)*SPAN/rate);while(j<ev.length&&ev[j].t<t0)j++;let c=0,long=0;for(let q=j;q<ev.length&&ev[q].t<t1;q++){c++;long=max(long,ev[q].d||0)}
  const beat=sp/rate,h=hash(i*31+seed*977+7),P=POOLS[kind][c<2&&long<beat*3?'rest':long>beat*2.5&&c<SPAN*1.5?'long':c/SPAN>(kind==='v'?1.6:2.4)?'fast':'mid'];let k=floor(h*P.length);for(let q=0;q<P.length&&P[k]===last;q++)k=(k+1)%P.length;last=P[k];
  const r=hash(i*17+seed*131+3);lx=abs(r-lx)<.25?1-r:r;out.push({m:last,h:hash(i*13+seed*57+1),x:kind==='v'?-.3+lx*.36:(lx-.5)*.3})}
 return{rate,out}};
// without a song (tests, the locker): every move in turn
const tour=kind=>({rate:1,out:ALL[kind].map((m,i)=>({m,h:hash(i+5),x:0}))}),TOUR={g:tour('g'),b:tour('b'),v:tour('v'),d:tour('d')};
// in a small portrait or with reduced motion there is just the groove
const PORT={rate:1,out:[{m:'groove',h:0,x:0}]};
/* --- the body at one moment: this move over the last one, feet stepping across --- */
const at=(kind,s,side)=>{const C=s.ch||TOUR[kind],b=s.bt*C.rate,n=C.out.length,i=s.ch?cl(floor(b/SPAN),0,n-1):((floor(b/SPAN)%n)+n)%n,A=C.out[i],Z=C.out[s.ch?max(0,i-1):(i-1+n)%n],u=s.ch?b-i*SPAN:b-floor(b/SPAN)*SPAN,k=s.ch&&!i?1:sm(0,1.6,u),V={};
 const a=MOVES[A.m](b,u,side,A.h),z=k<1?MOVES[Z.m](b,u+SPAN,side,Z.h):a;for(const q of KEYS)V[q]=lerp(z[q]||0,a[q]||0,k);
 const w=kind==='b'?.84:kind==='v'?.92:1.02,first=A.x<Z.x?0:1;V.ft=[0,1].map(f=>{const S=STAND[STANCE[A.m]||'base'][f],Q=STAND[STANCE[Z.m]||'base'][f],t0=f===first?0:.8,r=s.ch&&!i?1:cl((u-t0)/.8,0,1),e=r*r*(3-2*r),face=(S,M)=>{const a=(TURN[M.m]||0)*(M.m==='mate'?side:1),c=cos(a),n=sin(a);return[S[0]*w*c+S[1]*n+M.x,S[1]*c-S[0]*w*n,S[2]+a]},p=face(S,A),o=face(Q,Z),D=hypot(p[0]-o[0],p[1]-o[1]),lf=sin(r*PI)*min(1,D*7),X=a[f?'L':'R']||[0,0,0,0,0],X0=z[f?'L':'R']||[0,0,0,0,0],kx=sm(1.4,2,u)||(s.ch&&!i?1:0),k0=1-sm(0,.3,u);
  return{x:lerp(o[0],p[0],e)+X[3],z:lerp(o[1],p[1],e)+X[4]*kx,yaw:lerp(o[2],p[2],e),y:lf*.055+X[2]*kx,heel:lf*.3+X[0]*kx+X0[0]*k0,toe:X[1]*kx+X0[1]*k0}});return V};
const HIPX=.095,LEG=.775*1.12;
// leaning back adds up (a long note, in Voltage, in a jump): this eases it off before it breaks the neck
const soft=(x,m)=>x<-m/2?-m/2-m/2*(1-exp((x+m/2)/(m/2))):x;
/* turn a moment into rig numbers. e: how big (0..1); base: the player's own posture on top */
const body=(V,e,q={})=>{const c=[0,1].map(i=>V.ft[i]),pe=sqrt(e),mx=(c[0].x+c[1].x)/2,mz=(c[0].z+c[1].z)/2,lean=soft(V.lean*e+(q.lean||0),.17),side=V.side*e,hp=V.hp*e+(q.hp||0),x=mx+V.x*e,z=mz+V.z*e-.01-max(0,lean)*.22;
 // each foot rolls over the ball when the heel comes up and over the heel when the toe does
 const ft=c.map(f=>{const h=f.heel*pe,t=f.toe*pe,o=q.foot||0;return[f.x,f.y*(.4+.6*e)+.1*sin(h)+.05*sin(t),f.z+.1*(1-cos(h))-.05*(1-cos(t)),h-t,f.yaw]});
 let y=q.h||.955;const tw=V.tw*e+(q.tw||0);
 // the hips never go higher than both legs can reach
 for(const i of[0,1]){const F=ft[i],d=hypot(F[0]-(x+(i?HIPX:-HIPX)),F[2]-.02-z),top=F[1]+.12+sqrt(max(.01,LEG*LEG-d*d));y=min(y,top)}y+=V.y*e-.012+(q.y||0);
 const pel=[x,y,z],ch=[x+side,y+sqrt(max(.1,.265-lean*lean-side*side)),z+lean];
 return{leg:1.12,pel,ch,tw,hipTw:tw*.3+V.hip*e,roll:V.roll*e+(q.roll||0),ft,hp:soft(hp,.3),hy:V.hy*e+(q.hy||0),hr:V.hr*e+(q.hr||0)}};
// slow, uneven drift so a held pose still breathes
const drift=(b,k)=>.6*sin(b*.41+k)+.4*sin(b*.67+k*2.3);
// a hand turned from one hold to another, on a path that swings out by arc
const hand=(a,b,t,arc)=>{if(t<=0)return a;if(t>=1)return b;const p=add(mix(colm(a,3),colm(b,3),t),arc||[0,0,0],sin(t*PI));return orth(p,mix(colm(a,1),colm(b,1),t),mix(colm(a,0),colm(b,0),t))};
const chestF=p=>{const C=chest(p);return colm(C,2)},chest=p=>guitar(p,{x:0,y:0,z:0,t:0,a:0,yw:0,s:1}),palm=(M,p,y,z)=>{const u=nz(y),w=nz(add(z,u,-K.dot(z,u))),R=basis([0,0,0],K.cr(u,w),u,w),B=mm(basis([0,0,0],colm(M,0),colm(M,1),colm(M,2)),R);B[12]=0;const q=ap(M,p);B[12]=q[0];B[13]=q[1];B[14]=q[2];return B};
/* a jump: crouch, fly, land into bent knees. j runs 1 to 0 */
const leap=j=>{const q=1-j,on=j>0;return{air:on?pulse(q,.16,.8):0,sq:on?pulse(q,0,.3)*.8+pulse(q,.68,1):0}};
/* --- guitar and bass. free 0..1: nothing to play, so the picking hand goes up and pumps with the crowd --- */
// a guitar hangs on a strap, so a raised knee or a hip pushes it out: how far it has to swing forward to rest on the legs instead of in them
const BACK=[];for(const x of[-.5,-.38,-.26,-.14,-.02,.1,.22])for(const y of[-.24,-.12,0,.12])if(hypot(x/.56,y/.27)<1.12)BACK.push([x,y,-.074]);
const swing=(p,G,w)=>{const R=K.pose({...p,hd:[tr(-.3,1,.2),tr(.3,1,.2)]}),f=R.f,r=w||1,C=[];for(const i of[0,1])C.push([ap(R.M[i?10:13],[i?.095:-.095,.9,0]),R.kn[i],.1*r,.08]);C.push([ap(R.M[0],[-.07*r,.96,.0]),ap(R.M[0],[.07*r,.96,.0]),.128*r,.128*r],[ap(R.M[1],[-.06*r,1.14,0]),ap(R.M[1],[.06*r,1.14,0]),.125*r,.125*r]);let t=0;
 for(const q of BACK){const P=ap(G,q);for(const[a,b,r0,r1]of C){const d=sub(b,a),L=K.dot(d,d);let v=t;for(let it=0;it<3;it++){const X=add(P,f,v),u=cl(K.dot(sub(X,a),d)/L,0,1),o=sub(X,add(a,d,u)),R_=lerp(r0,r1,u),of=K.dot(o,f),n2=K.dot(o,o)-of*of;if(n2>=R_*R_)break;v=max(v,v+(sqrt(R_*R_-n2)-of)*min(1,3*(1-n2/R_/R_)))}t=max(t,v)}}return t<.07?t:.07+.06*(1-exp((.07-t)/.06))};
const picker=(k,s)=>{const{bt,hy,on=0,out=0,jump=0,calm,fb=0}=s,B_=k==='b'?1:0,m=B_?-1:1,pt=s.port?.3:1,e=calm?0:lerp(.5+.5*hy,.12,out)*pt*(1-on*.3)*(1-max(0,jump>0?leap(jump).air:0)*.85),J=leap(jump),A=J.air*.42,free=(s.free||0)*(1-out)*(calm?.6:1);
 const V=at(k,calm||s.port?{bt:calm?0:bt,ch:PORT}:s,m),dr=calm?0:drift(bt,B_*3)*pt;
 const p=body(V,e,{h:.955,y:-on*.045-out*.03-J.sq*.1+J.air*.06,lean:out*.11-on*.13+J.sq*.07-fb*.03,tw:m*.13*(1-on*.4)+on*m*.1+dr*.03,roll:-on*.05*m+free*.05,hp:out*.46+(.05+B_*.08)*(1-on)-on*.24-free*.12-J.air*.15+fb*.14+dr*.03,hy:(B_?.17:.2)*(1-out*.4)*(1-free*.8)+dr*.12*(1-out),hr:fb*.1+dr*.03+out*.06});p.kn=(s.kn??.62)+max(0,.86-p.pel[1])*6+J.air*.5+J.sq*.3;p.mo=out?.05:on?.5:.06+hy*.1*(1+sin(bt*PI/2))*.5;
 if(J.air>0){const R=p.ft[0],L=p.ft[1],a=J.air;R[0]-=.1*a;L[0]+=.1*a;R[1]+=A+.08*a;R[2]-=.27*a;R[3]+=.8*a;L[1]+=A;L[2]-=.16*a;L[3]+=.55*a;for(const c of[p.pel,p.ch])c[1]+=A*.12}
 let G=guitar(p,{a:(k==='g'?s.ga??.34:s.ba??.3)+(V.ga||0)*e+dr*.03+on*.1,y:(s.gy??-.395)+(B_?s.by||0:0)+(V.gy||0)*e+J.air*.07+max(0,.88-p.pel[1])*.7,t:s.gt??-.1,x:s.gx,z:(s.gz||.268)+on*-.03,s:s.gs||.93,yw:s.gw||0}),push=swing(p,G,s.w),since=s.since??9,dir=s.dir||1,fade=out?0:1-sm(.28,.6,since),st=.01+(dir*(.075-.15*sm(0,.085,since))-.01)*fade*(B_?.35:1)-B_*.03,w=dir*(.16-.32*sm(0,.085,since))*fade*(B_?.3:1);
 if(push>0)G=mm(tr(...chestF(p).map(v=>v*push)),G);
 let S0=strum(G,st-.005+(s.so||0),w,s.ht,s.ha),po=(B_?s.bsp:0)||s.sp||[-1,.18,.42];
 if(free>0){const f=sm(0,1,free),b=bt*(s.ch?.rate||1),pm=calm?.5:whip(b),C=chest(p),up=palm(C,[-.33,.5-pm*.1,.13+pm*.07],[-.1,.95,.16+pm*.25],[.35,-.1,1]);S0=hand(S0,up,f,[-.14,0,.1]);po=mix(po,[-1,-.35,.1],f)}
 p.hd=[S0,fret(G,(s.fx??.55)*(B_?.86:1))];p.po=[po,s.fp||[.75,-1,.12]];return{p,G}};
/* --- the singer: the mic comes down when there is nothing to sing, and the free hand talks to the crowd ---
   gestures for the free hand, in chest space: [wrist, fingers toward, palm toward, elbow] */
const GEST={rest:b=>[[-.24,-.5,.17],[-.14,-.92,.36],[1.075,.07,-.27],[-.9,-.6,-.5]],
 open:b=>[[-.42-.03*sin(b*PI/4),-.06+.04*sin(b*PI/2),.35],[-.45,.25,.85],[.25,.9,-.1],[-.9,-.7,-.2]],
 point:b=>[[-.3+.06*sin(b*PI/4),.1+.03*dip(b),.5],[-.12,.16,1],[.35,-1,.1],[-.8,-.8,-.1]],
 horns:b=>[[-.33,.5-.07*whip(b),.12+.05*whip(b)],[-.08,1,.12],[.2,-.1,1],[-1,-.4,.05]],
 wave:b=>[[-.26+.13*sway(b/2),.52-.03*abs(sway(b/2)),.1],[.38*sway(b/2),1,.08],[.1,-.05,1],[-1,-.2,.05]],
 fist:b=>[[-.38,.2-.12*whip(b),.3],[-.05,1,.1],[.7,0,-.4],[-.9,-.6,-.1]]};
const TALK={sing:['open','rest','fist'],reach:['point','open'],belt:['open','horns'],step:['fist','open'],stomp:['fist'],groove:['rest','open'],bang:['horns','fist'],hype:['wave','horns']};
const gest=(n,b,C)=>{const[p,y,z,o]=GEST[n](b);return{m:palm(C,p,y,z),o}};
const singer=s=>{const{bt,hy,on=0,out=0,o=0,ar=0,calm,jump=0,fb=0}=s,e=calm?0:lerp(.55+.45*hy,.1,out)*(s.port?.4:1),sing=o>0?1:0,St=s.st,q=min(1,(s.dt||.016)*7);St.l=(St.l||0)+(sing-(St.l||0))*q;const L=St.l,dn=(s.down||0),dr=calm?0:drift(bt,5),J=leap(jump);
 const S_=calm||s.port?{bt:calm?0:bt,ch:PORT}:s,V=at('v',S_,-1),p=body(V,e,{h:.955,y:-L*.012-on*.02-out*.03-J.sq*.09+J.air*.05,lean:L*.045*(1-ar)-on*.03+out*.1+J.sq*.06,tw:-.1+dr*.03,hp:lerp(.05,.5,out)-L*.07-ar*.1+dn*-.02+fb*.12,hy:.06*(1-L)+dr*.12,hr:L*.05+fb*.08+dr*.03,roll:dr*.012});p.kn=.55;p.mo=.05+o*.62;
 if(J.air>0){const a=J.air;for(const i of[0,1]){p.ft[i][1]+=.3*a;p.ft[i][2]-=(i?.08:.2)*a;p.ft[i][3]+=.6*a}for(const c of[p.pel,p.ch])c[1]+=.04*a}
 const R0=K.pose({...p,mo:.05+L*.22,hd:[tr(-.3,1,.2),tr(.3,1,.2)],meta:s.meta}),mouth=ap(R0.M[16],[0,s.meta?.my||1.6,(s.meta?.mz||.28)+.035]),hf=nz([R0.M[3][8],R0.M[3][9],R0.M[3][10]]),ax=nz(add(add([0,-.78,0],hf,.62),R0.r,.16)),C=chest(p);
 // resting, the mic drops to chest height, still pointing up at the chin
 const c=mix(add(mouth,ax,.145),ap(C,[.17,-.25,.37]),dn),micUp=nz(mix(ax.map(v=>-v),nz(add(add([0,.9,0],R0.f,.12),R0.r,-.3)),dn));p.wl=[.72,9];
 const mic=grip(1,c,micUp,nz(add(add([0,0,0],R0.r,-1),hf,-.45)));
 // the free hand: this phrase's gesture, over the last one; big moments throw horns
 const Cc=s.ch||TOUR.v,b=S_.bt*Cc.rate,n=Cc.out.length,i=s.ch?cl(floor(b/SPAN),0,n-1):0,G_=j=>{const P=Cc.out[cl(j,0,n-1)],T=TALK[P.m]||['rest'];return T[floor(P.h*T.length)]},half=floor(b/4),u=b/4-half,pick=h=>{const P=cl(floor(h/2),0,n-1);return h&1&&hash(P*7+3)<.45?'rest':G_(P)};
 let F;if(calm||s.port||out>.5)F=gest('rest',0,C);else{const a=gest(pick(half),b,C),z=gest(pick(half-1),b,C),k=sm(0,.3,u);F=k<1?{m:hand(z.m,a.m,k,[-.06,0,.07]),o:mix(z.o,a.o,k)}:a}
 if(ar>0){const h=gest('horns',b,C);F={m:hand(F.m,h.m,ar,[-.12,0,.08]),o:mix(F.o,h.o,ar)}}
 p.hd=[F.m,mic];p.po=[F.o,mix([.9,-.75,-.75],[.7,-.9,-.6],dn)];return{p,mic:{c,ax:micUp},ar}};
/* --- the drummer strikes from the shoulder: lift, whip, rebound. rest: nothing to hit, so the sticks go up. count: clicking the band in --- */
const drummer=s=>{const{bt,hy,out=0,calm,A,Z,kp=0,rest=0,count=0,fb=0}=s,e=calm?0:lerp(.55+.45*hy,.1,out)*(s.port?.5:1),V=at('d',calm||s.port?{bt:calm?0:bt,ch:PORT}:s,sin(bt*PI/16)>0?1:-1),b=bt*(s.ch?.rate||1),dr=calm?0:drift(bt,9),big=max(A.li,Z.li)*(1-rest),x=V.x*e*.35,reach=(Z.pt[0]+A.pt[0]+.35)*.05*(1-rest),lean=.05+V.lean*e*.42+out*.09-rest*.05-big*.1,
 pel=[x,.6+V.y*e*.12,-1.04],ch=[x+V.side*e+reach,pel[1]+sqrt(.268-lean*lean),pel[2]+lean],hat=calm?0:pow(max(0,sin(b*PI*2)),2)*.16*(1-out),p={pel,ch,tw:V.tw*e*.6+(Z.pt[0]-A.pt[0]-.6)*.09*(1-rest)+(A.li-Z.li)*.25,roll:V.roll*e*.7+(A.li-Z.li)*-.16,hipTw:0,ft:[[-.6,.05,-.45,.12-hat,-.1],[.2,.07,-.42,.3-kp*.3,0]],kn:.9,hp:lerp(-.02+V.hp*e*.85,.5,out)-big*.35-rest*.14+fb*.12,hy:V.hy*e*.8+(A.look||0)*.3+dr*.12,hr:V.hr*e+dr*.03+fb*.1,mo:hy>.6?.22:.06,po:[mix([-1,-.55,-.35],[-1,-.3,.1],rest),mix([1,-.55,-.35],[1,-.3,.1],rest)],hd:[],seat:1},st=[];
 [A,Z].forEach(({pt,li},i)=>{const q=i?1:-1,sh=[q*.2,1.08,-.97],fl=nz([sh[0]+q*.16-pt[0],0,sh[2]-pt[2]]),a=.1+li*1.9,tip=add(pt,[0,1,0],.012+li*.62);let d=nz([-fl[0]*cos(a),sin(a)-.25*(1-li*2),-fl[2]*cos(a)]),c=add(tip,d,-.335),pl=[q*-.45,-1,0];
  if(rest>0){const w=calm?0:whip(b),r=sm(0,1,rest);c=add(mix(c,[x+q*.4,1.56-w*.07,-.8+w*.04],r),[q*.1,0,.06],sin(r*PI));d=nz(mix(d,nz([q*-.42,1,.12+w*.2]),r));pl=mix(pl,[q*-.5,-.1,1],r)}
  if(count>0){const o=1-pow(abs(cos(b*PI)),6);c=mix(c,[q*(.2+.07*o),1.2+.03*o,-.62],count);d=nz(mix(d,nz([-q*.72,.62,.3-q*.1]),count));pl=mix(pl,[q*-.6,-.7,-.2],count)}
  p.hd[i]=grip(q,c,d,pl,s.meta?.grip);st.push({c,d})});return{p,st}};
/* --- at ease, for the mirror: weight from one leg to the other, a look around, now and then horns at the glass. T in seconds --- */
const stand=s=>{const calm=s.calm,T=calm?0:s.T??s.bt*.5,b=calm?0:sin(T*1.7)*.005,N=6.5,i=floor(T/N),u=T-i*N,sd=j=>calm?.25:(j&1?-1:1)*(.7+.3*hash(j*5+1)),w=lerp(sd(i-1),sd(i),sm(0,1.1,u)),go=[0,1].map(f=>pulse(u,f?.15:.35,f?.75:.95)*(calm?0:.6)),lookAt=j=>calm?-.04:(hash(j*9+2)-.5)*.9,g=lerp(lookAt(2*i-1+(u>N/2?1:0)),lookAt(2*i+(u>N/2?1:0)),sm(0,.45,u>N/2?u-N/2:u)),nod=calm?0:hash(i*3+8)<.4?pulse(u,3.4,4.6)*.22:0,act=!calm&&i%4===2?sm(1.6,2.3,u)*(1-sm(4.7,5.5,u)):0;
 const p={leg:1.12,pel:[.02+w*.045,.995-abs(w)*.006,.012],ch:[.012+w*.018,1.512+b,.014],tw:.04+w*-.05+g*.12,hipTw:w*.07,roll:w*-.035+act*.03,ft:[[-.2-(w>0?.02:0)*abs(w),go[0]*.03,.02+max(0,w)*.05,go[0]*.25,-.12],[.205,go[1]*.03,-.01+max(0,-w)*.05,go[1]*.25,.1]],kn:.35,hp:-.03+nod-act*.06+(calm?0:sin(T*.6)*.02),hy:g*(1-act*.7),hr:w*.05+g*-.08,mo:act*.35,td:1.12,tc:.06,po:[mix([-.5,-.2,-.9],[-1,-.45,.05],act),[.5,-.2,-.9]]},sg=calm?0:sin(T*1.7-.6)*.006;
 const h=(q,x,y,z)=>{const Y=nz([q*.16,-.97,.1+w*q*.03]),Z0=[-q*.86,-.1,-.5],Z=nz(add(Z0,Y,-K.dot(Z0,Y)));return basis([q*x+w*.028,y+b*1.4,z+sg+q*w*.014],K.cr(Y,Z),Y,Z)};let r=h(-1,.365,.955,.05);
 if(act>0){const m=chest(p),k=T*2*PI/1.1;r=hand(r,palm(m,[-.33,.36+sin(k)*.02,.2],[-.08,1,.1],[.2,-.1,1]),act,[-.13,0,.12])}
 p.hd=[r,h(1,.365,.95,.04)];return{p}};
return{picker,singer,drummer,stand,sm,choreo,ALL,SPAN}}
