/* ----- snap-on gear for the Tripo skins: each piece is sculpted against the real head (HEADFIT, a distance grid of the groomed skull), so one design fits every animal -----
   Built in the head's own frame: origin midway between the eyes, +x the character's left, +y up, +z where the face points. Bones are the model's own joints (JT), so a piece can follow the jaw or an arm too.
   Material code (what the skin shader reads): M.x = 1 + roughness for hard things, 3 for leather and cloth; the tint slot says which: 1 metal, .784 leather, 0 the rest. */
function SCULPT_SNAP(S){const{R,net,hair,pack,poly,glue,ell,bx,su,sx,cl,ss,mix,vn,ridge,H,lath,brick,tube,move,nz3,cr,cap}=S,{abs,min,max,sin,cos,PI,sqrt,hypot,pow,atan2,floor}=Math;
const unpack=(d,N)=>{const b=atob(d),D=new Int8Array(N);if(b.length===D.length)for(let i=0;i<b.length;i++)D[i]=b.charCodeAt(i);else for(let i=0,j=0;i<b.length;i++){const v=b.charCodeAt(i);if(v===128){const n=b.charCodeAt(++i),q=b.charCodeAt(++i);D.fill(q>127?q-256:q,j,j+=n)}else D[j++]=v}return D};
const field=F=>{const[nx,ny,nz]=F.n,D=unpack(F.d,nx*ny*nz);let E=D;if(F.blur){E=Float32Array.from(D);const st=[1,nx,nx*ny],N_=[nx,ny,nz];for(let p=0;p<F.blur;p++)for(let a=0;a<3;a++){const B=E.slice(),s=st[a],n=N_[a];for(let i=0;i<B.length;i++){const c=floor(i/s)%n;E[i]=(B[c?i-s:i]+2*B[i]+B[c<n-1?i+s:i])/4}}}
 const[lx,ly,lz]=F.lo,h=F.h,at=(i,j,k)=>E[i+nx*(j+ny*k)];
 // distance to the bare skin (or jacket), metres (exact near it, flat beyond 4 cm). A blurred field is read through a quadratic spline, so polished metal laid on it shows no facets
 const w3=t=>[.5*(.5-t)**2,.75-t*t,.5*(.5+t)**2],sd=F.blur?(x,y,z)=>{const u=(x-lx)/h,v=(y-ly)/h,w=(z-lz)/h,U=cl(u,1,nx-2.001),V=cl(v,1,ny-2.001),W=cl(w,1,nz-2.001),o=hypot(u-U,v-V,w-W)*h,i=floor(U+.5),j=floor(V+.5),k=floor(W+.5),a=w3(U-i),b=w3(V-j),c=w3(W-k);let q=0;for(let r=0;r<3;r++)for(let s=0;s<3;s++){const m=i-1+nx*(j+s-1+ny*(k+r-1));q+=c[r]*b[s]*(a[0]*E[m]+a[1]*E[m+1]+a[2]*E[m+2])}return q*.04/127+o}:(x,y,z)=>{let u=(x-lx)/h,v=(y-ly)/h,w=(z-lz)/h;const U=cl(u,0,nx-1.001),V=cl(v,0,ny-1.001),W=cl(w,0,nz-1.001),o=hypot(u-U,v-V,w-W)*h,i=floor(U),j=floor(V),k=floor(W);u=U-i;v=V-j;w=W-k;const g=(a,b,c)=>at(i+a,j+b,k+c);return mix(mix(mix(g(0,0,0),g(1,0,0),u),mix(g(0,1,0),g(1,1,0),u),v),mix(mix(g(0,0,1),g(1,0,1),u),mix(g(0,1,1),g(1,1,1),u),v),w)*.04/127+o};
 const gr=(x,y,z,e=.007)=>nz3([sd(x+e,y,z)-sd(x-e,y,z),sd(x,y+e,z)-sd(x,y-e,z),sd(x,y,z+e)-sd(x,y,z-e)]);
 // slide a point along the head's slope until it floats d above the skin
 const lift=(p,d,n=14)=>{let q=p.slice();for(let i=0;i<n;i++){const s=sd(...q),g=gr(...q);q=q.map((v,k)=>v+g[k]*(d-s)*.8)}return q};
 // from outside, along a ray leaving c: the first place d above the skin
 const hit=(c,dir,d=0,far=.26)=>{dir=nz3(dir);for(let t=far;t>0;t-=.002){const p=c.map((v,k)=>v+dir[k]*t);if(sd(...p)<d)return c.map((v,k)=>v+dir[k]*(t+.001))}return c};
 return{sd,gr,lift,hit}};
// how steeply a headband drops towards the nape: a long skull on a thick neck needs a flatter one, or the knot ends up in the collar
const BROW={panther_punk:.13,bear_punk:.17,rabbit_punk:.20,cat_punk:.18,raccoon_punk:.15};
// a thick neck that slopes straight into the shoulders: w = how much wider chains hang, y, dip = height of a dog collar and how far it drops at the throat, in = how far out from the middle the neck may be, open = the jacket hangs open: a chain across it stays in front of its edges instead of slipping behind them
// a slim neck under big cheeks: the dog collar sits lower, [height, how far out the search for the neck may start]
const SLIM={rabbit_punk:[.040,.105],cat_punk:[.040,.105]};
const NECK={bear_punk:{w:1.35,y:.120,dip:.105,z:0,in:.20},panther_punk:{w:1.35,y:.122,dip:.066,z:0,in:.118,open:1},raccoon_punk:{w:1.2,y:.100,dip:.085,z:0,in:.125,open:1}};
// small round ears low on the side of the head: [bottom, top, furthest back, furthest out, height share of the single ring on the right ear] of the rim the rings go through (tall pointed ears are found by themselves)
const LOWEAR={meerkat_punk:[.012,.088],bear_punk:[.090,.150,-.21,.20],rabbit_punk:[.115,.235,-.215,.17,.12],panther_punk:[.052,.118,-.18,.13],raccoon_punk:[.070,.150,-.18,.165]};
// the bone mask on a broad face: line = its outline seen from the side [forward, up], top and arch = the brow, nose = the nose hole (half width, height, depth, shift), teeth = [out, back, down from the nose], ties = [height, where it starts round the head]
// k = the size of the bones against the bear's. side = widest reach, where hair hangs beside the face. thin = how far the brow tapers down from its top, so that a low cap goes over it. Without nose or teeth the mask takes the plain ones, made for a short, narrow muzzle
// UNDERCLOTH: a bandana goes over hair that hangs beside the face. SKULL.tuck: where the mask's thongs come out from under that hair
const UNDERCLOTH={rabbit_punk:[1.45,.55,.012],cat_punk:[1.45,.55,.012]};
const SKULL={fox_punk:{k:.72,line:[[.20,-.070],[.075,-.071],[.042,-.069],[.020,-.061],[.002,-.049],[-.020,-.042],[-.044,-.035],[-.060,-.026],[-.046,-.018],[-.027,-.012],[-.019,.004],[-.023,.021],[-.034,.038],[-.039,.054],[-.030,.092],[.20,.092]],
  top:.064,arch:2.2,thin:.030,nose:[.0235,.0165,.032,-.003],arch_:-.027,ties:[[.044,.78],[-.027,1.00]],box:[-.115,-.092,-.090,.115,.090,.105]},
 wolf_punk:{k:.78,line:[[.20,-.082],[.085,-.083],[.046,-.080],[.022,-.070],[.002,-.056],[-.022,-.047],[-.048,-.039],[-.065,-.029],[-.050,-.020],[-.029,-.013],[-.020,.004],[-.024,.022],[-.036,.040],[-.041,.057],[-.032,.096],[.20,.096]],
  top:.079,arch:2.4,arch_:-.030,ties:[[.046,.78],[-.030,1.02]],box:[-.120,-.104,-.092,.120,.095,.118]},
 meerkat_punk:{k:.80,line:[[.20,-.079],[.072,-.081],[.034,-.080],[.014,-.070],[-.002,-.057],[-.022,-.049],[-.050,-.042],[-.072,-.033],[-.062,-.024],[-.048,-.016],[-.041,.003],[-.043,.022],[-.049,.040],[-.050,.057],[-.040,.096],[.20,.096]],
  top:.064,arch:2.0,thin:.030,arch_:-.030,ties:[[.046,.86],[-.030,1.20]],box:[-.120,-.101,-.092,.120,.095,.108]},
 rabbit_punk:{k:.80,side:.100,tuck:1.58,line:[[.20,-.0755],[.066,-.0775],[.036,-.0755],[.014,-.066],[-.004,-.054],[-.022,-.046],[-.042,-.039],[-.056,-.030],[-.053,-.021],[-.047,-.013],[-.044,.004],[-.046,.022],[-.049,.038],[-.049,.052],[-.040,.090],[.20,.090]],
  top:.062,arch:2.0,thin:.030,nose:[.0235,.0165,.032,-.003],arch_:-.027,ties:[[.042,.92],[-.027,1.20]],box:[-.125,-.095,-.100,.125,.090,.100]},
 bear_punk:{k:1,line:[[.20,-.118],[.12,-.120],[.060,-.117],[.026,-.108],[.004,-.085],[-.022,-.067],[-.055,-.052],[-.072,-.036],[-.058,-.024],[-.034,-.016],[-.024,.004],[-.030,.026],[-.044,.046],[-.050,.066],[-.040,.105],[.20,.105]],
  top:.084,arch:2.2,arch_:-.036,nose:[.040,.036,.055,-.002],teeth:[.014,-.030,.038],ties:[[.050,.88],[-.036,1.27]],box:[-.150,-.142,-.095,.150,.100,.165]},
 panther_punk:{k:.80,line:[[.20,-.093],[.080,-.094],[.046,-.092],[.022,-.087],[.000,-.066],[-.022,-.047],[-.050,-.039],[-.068,-.029],[-.054,-.020],[-.033,-.013],[-.024,.004],[-.028,.021],[-.038,.038],[-.042,.054],[-.033,.092],[.20,.092]],
  top:.064,arch:2.1,thin:.030,nose:[.0245,.0165,.034,-.002],teeth:[.006,-.010,.021],arch_:-.030,ties:[[.044,.84],[-.030,1.15]],box:[-.120,-.118,-.092,.120,.092,.112]},
 cat_punk:{k:.78,side:.100,tuck:1.58,line:[[.20,-.0755],[.066,-.0775],[.036,-.0755],[.014,-.066],[-.004,-.054],[-.022,-.046],[-.042,-.039],[-.056,-.030],[-.053,-.021],[-.047,-.013],[-.044,.004],[-.046,.022],[-.049,.038],[-.049,.052],[-.040,.090],[.20,.090]],
  top:.062,arch:2.0,thin:.030,nose:[.0235,.0165,.032,-.003],arch_:-.027,ties:[[.042,.92],[-.027,1.20]],box:[-.125,-.095,-.100,.125,.090,.100]},
 raccoon_punk:{k:.86,line:[[.20,-.097],[.120,-.098],[.085,-.096],[.055,-.090],[.026,-.070],[-.004,-.051],[-.040,-.042],[-.066,-.032],[-.056,-.022],[-.037,-.014],[-.027,.004],[-.031,.022],[-.041,.040],[-.045,.056],[-.036,.095],[.20,.095]],
  top:.070,arch:2.1,thin:.030,nose:[.0250,.0185,.036,-.002],teeth:[.006,-.010,.021],arch_:-.030,ties:[[.044,.84],[-.030,1.15]],box:[-.130,-.122,-.100,.130,.100,.150]}};
// a skull of another shape: x, z = scale across and front to back, h = scale in height, dx, dz = shift, y = height of the sweatband over the eyes, roll = lean to the side (as the head itself leans), tilt = lean back.
// The ear holes are cut on the skull as seen through that scale, so the hat is made to measure and not stretched afterwards
const wide=(o,L)=>Object.fromEntries(Object.entries(L).map(([k,[x,z,h,y,dz=o.dz]])=>[k,{...o,x,z,h,y,dz}]));
// ear = the box the ears need: inner side, front, back, top (each edge fades over a centimetre), and for ears that start above the sweatband their foot, so the band runs on under them
const WIDE={meerkat_punk:wide({dx:.006,cx:.006,dz:.008,roll:-.10,tilt:.08,ear:[.066,-.054,-.180,.101]},{outlaw:[1.22,1.27,1.15,.062],tophat:[1.27,1.33,1.05,.062],steam:[1.27,1.33,1.05,.062],cap:[1.17,1.23,1.35,.061],beanie:[1.12,1.17,1.22,.055],santa:[1.22,1.28,1.1,.061],crown:[1.72,1.76,1.45,.108,.064]}),
 bear_punk:wide({dx:0,cx:0,dz:-.028,roll:0,tilt:.08,ear:[.106,-.112,-.225,.170]},{outlaw:[1.62,1.36,1.35,.062],tophat:[1.66,1.42,1.2,.062],steam:[1.66,1.42,1.2,.062],cap:[1.57,1.44,1.5,.068,-.008],beanie:[1.52,1.40,1.4,.063,-.020],santa:[1.62,1.36,1.3,.060],crown:[2.2,2.2,1.6,.115,.040]}),
 // long ears close together on the crown: they come up through every hat
 rabbit_punk:wide({dx:.004,cx:0,dz:.012,roll:0,tilt:.17,ear:[.024,-.056,-.222,.40]},{outlaw:[1.24,1.26,1.2,.066],tophat:[1.28,1.32,1.1,.066],steam:[1.28,1.32,1.1,.066],cap:[1.2,1.24,1.35,.066],beanie:[1.16,1.2,1.3,.062],santa:[1.24,1.28,1.15,.066],crown:[1.7,1.7,1.4,.112,.050]}),
 panther_punk:wide({dx:.002,cx:.002,dz:-.004,roll:0,tilt:.08,ear:[.062,-.056,-.186,.130]},{outlaw:[1.20,1.27,1.05,.060],tophat:[1.25,1.33,1.0,.060],steam:[1.25,1.33,1.0,.060],cap:[1.16,1.25,1.2,.060],beanie:[1.12,1.20,1.12,.054],santa:[1.20,1.28,1.05,.059],crown:[1.72,1.80,1.35,.096,.050]}),
 // the scalp is lower than the sculpt's crown of hair, which stands under every hat as strands and is trimmed there
 cat_punk:wide({dx:0,cx:0,dz:.004,roll:0,tilt:.12,ear:[.045,-.012,-.200,.30]},{outlaw:[1.24,1.26,1.15,.062],tophat:[1.28,1.32,1.05,.062],steam:[1.28,1.32,1.05,.062],cap:[1.2,1.26,1.3,.071,.009],beanie:[1.16,1.2,1.25,.058],santa:[1.24,1.28,1.1,.062],crown:[1.7,1.7,1.4,.108,.050]}),
 raccoon_punk:wide({dx:0,cx:0,dz:.003,roll:0,tilt:.08,ear:[.066,-.056,-.178,.215,.088]},{outlaw:[1.38,1.46,1.15,.062],tophat:[1.42,1.50,1.05,.062],steam:[1.42,1.50,1.05,.062],cap:[1.33,1.42,1.3,.062],beanie:[1.28,1.36,1.2,.056],santa:[1.36,1.45,1.1,.061],crown:[1.95,2.0,1.4,.105,.050]})};
const scaled=(F,W)=>({...F,seat:W.y,roll:W.roll,tilt:W.tilt,ears:(x,y,z)=>{const X=abs(x*W.x+W.dx-W.cx),Z=z*W.z+W.dz,[ex,zf,zb,yt,yb]=W.ear,Y=(y-W.y)*W.h+W.y;return ss(ex,ex+.010,X)*ss(zf,zf-.010,Z)*ss(zb,zb+.012,Z)*ss(yt,yt-.010,Y)*(yb?ss(yb-.008,yb+.004,Y):1)},sd:(x,y,z)=>F.sd(x*W.x+W.dx,(y-W.y)*W.h+W.y,z*W.z+W.dz)/((W.x+W.z)/2)});
// ... and where such a skull is squarer than the hat's oval, the hat swells over it: distance to a shell g outside the skull, left open round the ears
const swell=(F,x,y,z,g)=>F.seat?F.sd(x,y,z)-g+.05*F.ears(x,y,z):9,cut=(F,x,y,z)=>F.seat?(1-F.ears(x,y,z))*.05:0;
// googly eyes: how far they are pressed into the coat, where a heavy brow would hold them off the face
const GOOG={panther_punk:.013,raccoon_punk:.012};
const FITS={},fit=k=>FITS[k]??=(()=>{const F=HEADFIT[k],{sd,gr,lift,hit}=field(F);
 const a=F.yaw*PI/180,co=cos(a),si=sin(a);return{...F,k,low:LOWEAR[k],sd,gr,lift,hit,put:q=>{const f=new Float32Array(q.v);for(let i=0;i<f.length;i+=18){const x=f[i],z=f[i+2],n=f[i+3],m=f[i+5];f[i]=co*x+si*z+F.o[0];f[i+1]+=F.o[1];f[i+2]=-si*x+co*z+F.o[2];f[i+3]=co*n+si*m;f[i+5]=-si*n+co*m}return q}}})();
const metal=(h,r=.3)=>[...H(h),1,1+r,0],hard=(h,r=.4,e=0)=>[...H(h),0,1+r,e],leather=h=>[...H(h),.784,3,0],lf=()=>[-1,-1,0],JT={hips:0,spine:1,chest:2,neck:3,head:4,earL:5,earR:6,jaw:7,shL:8,armL:9,foreL:10,handL:11,shR:12,armR:13,foreR:14,handR:15,tail:16,thighL:20,shinL:21,footL:22,thighR:23,shinR:24,footR:25},HEAD=()=>[[JT.head,1]],
 STL=metal('#b4b7bd',.3),DRK=metal('#4c4f56',.38),GLD=metal('#c79a56',.32),LTH=leather('#241d1b'),sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],add=(a,b,k=1)=>[a[0]+b[0]*k,a[1]+b[1]*k,a[2]+b[2]*k],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
// long or plush fur on a piece: the mesh underneath carries the colour and strand length (metres), the strands grow from it in R.snap
const fluff=(c,l)=>[...c,0,20,l/.03-1],furry=(M,o)=>(M.fur=o,M);
// a closed solid whose triangles face inward is turned right side out
const solid=T=>{let v=0;const o=T[0][0];for(const t of T){const[a,b,c]=[0,1,2].map(i=>sub(t[i],o));v+=dot(a,cr(b,c))}return v<0?T.map(t=>[t[0],t[2],t[1],t[3]]):T};
// sweep a closed outline [[across, out],...] along points with a normal at each: straps, bands
const sweep=(P,N,sec,k,o={})=>{const T=[],n=P.length,m=sec.length,A=P.map((p,i)=>{const a=P[o.loop?(i+n-1)%n:max(0,i-1)],b=P[o.loop?(i+1)%n:min(n-1,i+1)],t=nz3(sub(b,a)),x=nz3(cr(N[i],t)),y=cr(t,x),s=typeof o.w==='function'?o.w(i/(n-1)):1;return sec.map(([u,v])=>add(add(p,x,u*s),y,v))}),K=j=>typeof k==='function'?k(j):k;
 for(let i=0;i<(o.loop?n:n-1);i++)for(let j=0;j<m;j++){const a=A[i][j],b=A[i][(j+1)%m],c=A[(i+1)%n][(j+1)%m],d=A[(i+1)%n][j];T.push([a,b,c,K(j)],[a,c,d,K(j)])}
 if(!o.loop)for(const[i,s]of[[0,1],[n-1,-1]])for(let j=1;j<m-1;j++)T.push(s>0?[A[i][0],A[i][j+1],A[i][j],K(j)]:[A[i][0],A[i][j],A[i][j+1],K(j)]);return solid(T)};
const band=(w,t,r=.0009)=>{const a=w/2;return[[-a,0],[a,0],[a,t-r],[a-r,t],[-a+r,t],[-a,t-r]]},
 // a domed rivet and a cone stud, turned on a fine lathe
 rivet=(r,k=STL)=>lath([[r*1.25,-.002],[r*1.25,.0004],[r*1.12,.0009],[r,.0010],[r*.93,r*.42],[r*.72,r*.72],[r*.38,r*.93],[0,r]],20,k),cone=(r,l,k=STL)=>lath([[r*1.3,-.002],[r*1.3,.0008],[r*1.05,.0016],[r*.96,.002],[r*.5,l*.55],[r*.13,l*.95],[0,l]],20,k);
const BRS=metal('#b58642',.32),mix3=(a,b,t)=>a.map((v,i)=>mix(v,b[i],t)),
 // a gear wheel lying in the lathe's frame (axis up): toothed rim, spokes, hub
 cog=(r,n,t,k,sp)=>{const T=[],pr=[];for(let i=0;i<n;i++)for(const[a,q]of[[-.30,.86],[-.17,1.06],[.17,1.06],[.30,.86]]){const b=(i+a)/n*2*PI;pr.push([cos(b)*r*q,sin(b)*r*q])}const m=pr.length,ri=sp?r*.62:0,P=(p,y)=>[p[0],y,p[1]],in_=p=>{const l=hypot(...p);return[p[0]/l*ri,p[1]/l*ri]};
  for(let i=0;i<m;i++){const a=pr[i],b=pr[(i+1)%m],c=in_(b),d=in_(a),A=P(a,t),B=P(b,t);T.push([P(a,0),A,B,k],[P(a,0),B,P(b,0),k],[A,P(d,t),B,k]);if(ri)T.push([B,P(d,t),P(c,t),k],[P(d,0),P(c,t),P(d,t),k],[P(d,0),P(c,0),P(c,t),k])}
  for(let i=0;i<sp;i++){const a=i/sp*2*PI;T.push(...move(brick(r*.075,t*.42,r*.30,t*.12,k),[cos(a)*r*.38,t*.5,sin(a)*r*.38],[0,1,0],[cos(a),0,sin(a)]))}if(sp)T.push(...lath([[r*.24,0],[r*.24,t*1.15],[r*.18,t*1.4],[0,t*1.4]],20,k));return T},
 // a goggle cup: p = middle of the glass rim, n = where it looks, r = radius, h = depth
 cup=(p,n,r,h,k,gl,k2)=>[...move(lath([[r*.98,-h],[r*1.06,-h],[r*1.06,-h*.35,k2||k],[r*1.02,-h*.30],[r*1.02,-h*.02],[r*1.15,0],[r*1.15,.0030],[r*1.10,.0042],[r*.98,.0044],[r*.93,.0030],[r*.90,.0008]],48,k),p,n),...move(lath([[r*.92,.0010],[r*.6,.0024],[r*.3,.0032],[0,.0034]],48,gl),p,n),...[...Array(8)].flatMap((_,i)=>{const y=nz3(n),x=nz3(cr(y,abs(y[1])>.9?[0,0,1]:[0,1,0])),z=cr(x,y),a=(i+.5)/8*2*PI;return move(rivet(r*.055,k2||k),add(add(add(p,x,cos(a)*r*1.06),z,sin(a)*r*1.06),y,.0040),y)})];
const crv=(Q,n)=>{const o=[];for(let i=0;i<=n;i++){const u=i/n*(Q.length-1),j=min(Q.length-2,floor(u)),t=u-j,a=Q[max(0,j-1)],b=Q[j],d=Q[j+1],e=Q[min(Q.length-1,j+2)];o.push(b.map((_,k)=>.5*(2*b[k]+(d[k]-a[k])*t+(2*a[k]-5*b[k]+4*d[k]-e[k])*t*t+(3*b[k]-a[k]-3*d[k]+e[k])*t*t*t)))}return o};
// a cloth or leather sheet from a grid of points: two faces a thickness apart, hemmed all round. Shared corners, so a fine weave stays light
const sheet=(P,col,o={})=>{const J=P.length,I=P[0].length,v=[],ix=[],th=(o.th||.001)/2,wf=o.wf||HEAD,ring=hypot(...sub(P[J>>1][0],P[J>>1][I-1]))<1e-5,N=P.map((r,j)=>r.map((p,i)=>{const l=i?r[i-1]:ring?r[I-2]:p,q=i<I-1?r[i+1]:ring?r[1]:p,u=P[max(0,j-1)][i],d=P[min(J-1,j+1)][i],n=cr(sub(q,l),sub(d,u));return hypot(...n)>1e-12?nz3(n):null})),sm=o.out||null;
 for(let j=0;j<J;j++)for(let i=0;i<I;i++)N[j][i]??=N[min(J-1,j+1)][i]||N[max(0,j-1)][i]||o.out||[0,0,1];
 // which way is out: away from the head's middle, or as told
 let f=0;for(let j=0;j<J;j+=3)for(let i=0;i<I;i+=5)f+=dot(N[j][i],o.out||sub(P[j][i],o.mid||[0,P[j][i][1],-.1]));f=f<0?-1:1;const n0=v.length;
 // the hem is rounded off over the outermost row
 for(const s of[1,-1])for(let j=0;j<J;j++)for(let i=0;i<I;i++){const n=N[j][i].map(x=>x*f*s),k=col(j,i),e=(j===0||j===J-1&&!o.closed)?.35:1,p=add(P[j][i],n,th*e),h=s>0?1:.55;v.push(...p,...n,k[0]*h,k[1]*h,k[2]*h,k[3],k[4],k[5],o.ao?o.ao(j,i):s>0?1:.6)}
 const S_=J*I,q=(a,b,c,d,fl)=>fl?ix.push(a,b,c,a,c,d):ix.push(a,c,b,a,d,c);for(let j=0;j<J-1;j++)for(let i=0;i<I-1;i++){const a=j*I+i;q(a,a+1,a+I+1,a+I,f>0);q(S_+a,S_+a+1,S_+a+I+1,S_+a+I,f<0)}
 for(let i=0;i<I-1;i++){q(i,i+1,S_+i+1,S_+i,f<0);const a=(J-1)*I+i;q(a,a+1,S_+a+1,S_+a,f>0)}if(!ring)for(let j=0;j<J-1;j++){const a=j*I;q(a,a+I,S_+a+I,S_+a,f>0);const b=a+I-1;q(b,b+I,S_+b+I,S_+b,f<0)}
 const M=pack(v,ix,wf,lf);if(o.uv){const f=new Float32Array(M.v);for(let k=0,n=J*I;k<n*2;k++){const u=o.uv(floor(k%n/I),k%n%I);for(let c=0;c<3;c++)f[k*18+12+c]=u[c]}}return M};
// printed cotton: the vertices carry where they are on the cloth and the skin shader draws the print there, so it stays sharp close up.
// uv: s along the cloth, t across it, e distance to the nearest hem (metres). wd: a narrow strip of that width gets one row of teardrops down its middle
const cotton=(c0,wd=0)=>{const f=(p,g=1)=>{const k=g*(.6+.6*vn(p[0]*38,p[1]*38,p[2]*38)+.12*(vn(p[0]*400,p[1]*400,p[2]*400)-.5));return[...c0.map(v=>v*k),0,wd?5:4,cl(k)]};f.uv=(s,t,e)=>[-3-s,wd?t+.011-wd/2:t,e];return f};
// a knot and its two loose ends, hanging at the back of the head
const knot=(F,p,cloth,s=1)=>{const L=[],nb=[0,0,-1];p=add(p,nb,.004);const f=(x,y,z)=>{const X=x-p[0],Y=y-p[1],Z=z-p[2],w=.0016*sin(X*420+Y*260)+.0010*sin(Y*700);return su(su(ell(X,Y,Z,.0105*s,.0125*s,.0095*s),ell(X-.013*s,Y+.001,Z-.003,.012*s,.0085*s,.0065*s),.004),ell(X+.013*s,Y-.001,Z-.003,.012*s,.0085*s,.0065*s),.004)+w};
 L.push(net([p[0]-.036*s,p[1]-.022*s,p[2]-.02*s,p[0]+.036*s,p[1]+.022*s,p[2]+.018*s],.0013,f,(x,y,z)=>cloth([x,y,z]),HEAD,{local:(x,y,z)=>cloth.uv(x*1.3+.4,y-p[1]+.017,.015)}));
 for(const q of[1,-1]){const n=34,m=14,l=(q>0?.098:.08)*s,R_=[];for(let i=0;i<=n;i++){const t=i/n,wd=mix(.006,.0185,pow(t,.7))*s,ang=q*(.42+.14*sin(t*3)),cx=p[0]+q*.006+sin(ang)*l*t,cy=p[1]-.004-cos(ang)*l*t;let cz=p[2]-.006-.012*sin(t*2.2);R_.push([...Array(m+1)].map((_,j)=>{const u=j/m*2-1,cut=t>.75?(1-abs(u))*0:0,x=cx+u*wd*cos(ang),y=cy+u*wd*sin(ang)*.9-(t*.016*(1-u*q))*s*t,fz=.0045*sin(u*4.2+t*5+q)*t+.003*sin(u*9)*(1-t);let z=cz+fz;for(let k=0;k<30&&F.sd(x,y,z)<.007;k++)z-=.0025;return[x,y,z]}))}
  for(let k=0;k<3;k++)for(let i=1;i<n;i++)for(let j=0;j<=m;j++)R_[i][j][2]=min(R_[i][j][2],(R_[i-1][j][2]+R_[i+1][j][2])/2);L.push(sheet(R_,(i,j)=>cloth(R_[i][j]),{th:.0013,out:nb,uv:(i,j)=>cloth.uv(i/n*l+.03*q,j/m*.034,min(j,m-j)/m*.034)}))}return L};
// hats: a crown and brim in one skin, cut by the ears themselves so they always come through clean, stitched holes
const hat=(F,o)=>{const ro=o.roll+(F.roll||0),cr_=cos(ro),sr=sin(ro),tl=o.tilt+(F.tilt||0),ct=cos(tl),st=sin(tl),{ax,az}=o,O=[0,0,-.093],mn=min(ax,az),hf=max(.002,.0022*S.dt()), // the brim is never thinner than the mesh can hold
  // hat frame: u right, h up, w front
  loc=(x,y,z)=>{const X=x-O[0],Y=y-O[1],Z=z-O[2],y1=Y*ct-Z*st,z1=Y*st+Z*ct;return[X*cr_-y1*sr,X*sr+y1*cr_,z1]},out=(u,h,w)=>{const X=u*cr_+h*sr,y1=-u*sr+h*cr_;return[O[0]+X,O[1]+y1*ct+w*st,O[2]-y1*st+w*ct]};
 // seat it: down until the sweatband touches the skull (the ears don't count)
 for(O[1]=.18;O[1]>.02;O[1]-=.001){let q=0,b=0;for(let i=0;i<64;i++){const a=i/64*2*PI,x=sin(a),z=cos(a);if(abs(x)<.55&&F.sd(...out(x*(ax-.002),.004,z*(az-.002)))<-.004)q++;
   // at the back the skull must stay under the brim, or its fur would lie on top
   if(z<-.45&&abs(x)<.82)for(const[e,h]of[[0,.014],[.014,-.002],[.032,-.002]])if(F.sd(...out(x*(ax+e),h,z*(az+e)))<.003)b++}if(q>3||b>1)break}
 if(F.seat)O[1]=F.seat;
 const sc=h=>1+o.flare*pow(cl(h/o.H),1.5),wall=(u,h,w)=>{const k=sc(h);const d=(hypot(u/(ax*k),w/(az*k))-1)*mn*k+o.pinch(u,h,w);return F.seat?su(d,swell(F,...out(u,h,w),.0055),.006):d},
 f=(x,y,z)=>{const[u,h,w]=loc(x,y,z);if(h>o.H+.03||h<-.07)return.03;const lid=o.H+o.lid(u,w),d=wall(u,h,w),
   // crown: solid under a creased lid (the skull hides the inside)
   sol=sx(d,F.seat?min(h-lid,max(swell(F,x,y,z,.0055),.02-h)):h-lid,.009),cw=max(sol,-h-.001),
   rr=hypot(u/o.Rx,w/o.Rz),hb=o.brim(u,w),br=max(max(max(o.front?(.018-w)*.8:-9,(abs(h-hb)-hf)*.86),(rr-1)*min(o.Rx,o.Rz)),-(d+.001)),roll=max(o.front?(.018-w)*.8:-9,hypot((rr-1)*min(o.Rx,o.Rz)+.001,h-hb)-hf*1.25);
   let q=su(cw,min(br,roll),.006);const bd=max(abs(d-.0012)-.0016,abs(h-o.bh/2-.0015)-o.bh/2);q=min(q,bd);if(q>.02)return q;const s=F.sd(x,y,z),lip=.0011*ss(.0035,.0012,abs(s-.0068))*ss(.035,.045,abs(u));return max(q-lip,(.0028-s)-max(0,.04-abs(u))*3-max(0,-w-.04)*3-cut(F,x,y,z))},
 cc=H(o.c),bc=H(o.bandC),t0=o.lea?.784:0,col=(x,y,z)=>{const[u,h,w]=loc(x,y,z),d=wall(u,h,w),s=F.sd(x,y,z),rr=hypot(u/o.Rx,w/o.Rz),g=.68+.55*vn(x*48,y*48,z*48)+.25*(vn(x*190,y*190,z*190)-.5),band=d>.0012&&d<.0045&&h>.001&&h<o.bh+.0015;
   if(band){const e=min(h-.0015,o.bh+.0015-h),r=(o.lea?1:.8+.35*sin(h*1500));return[...bc.map(v=>v*g*r*(e<.002?.6:1)),o.lea?.784:0,3,0]}
   const wear=ss(.93,1,rr)*.8+ss(.006,.0,abs(h-o.H))*.35*vn(x*70,y*70,z*70)+(s<.009&&abs(u)>.04?.7:0),dust=.5*ss(.45,.8,vn(x*22+4,y*22,z*22)),k=1+wear+dust*.6,tn=[1.15,1,.86];return[...cc.map((v,i)=>v*g*k*mix(1,tn[i],.5*wear+.5*dust)),t0,3,0]};
 const E=o.Rx+.015,lo=[-E,O[1]-.065,O[2]-o.Rz-.03],hi=[E,O[1]+o.H+.05,O[2]+o.Rz+.03],L=[net([...lo,...hi],.0021,f,col,HEAD,{local:lf,occ:(x,y,z)=>min(f(x,y,z),F.sd(x,y,z))})],T=[];
 // points on the band: angle round the crown (0 front), height, how far out. Those an ear comes through are left off
 const at=(a,h,d)=>{let r=.2;for(;r>.03;r-=.0004)if(wall(sin(a)*r*ax/mn,h,cos(a)*r*az/mn)<d)break;const p=(q,k)=>out(sin(q)*r*ax/mn,k,cos(q)*r*az/mn),P=p(a,h),n=nz3(cr(sub(p(a+.02,h),p(a-.02,h)),sub(p(a,h+.002),p(a,h-.002))));return[P,dot(n,sub(P,out(0,h,0)))<0?n.map(v=>-v):n]};
 const A=[];o.trim({push:(...t)=>A.push(...t)},(a,h,d)=>{const r=at(a,h,d);return r},0);
 // drop any stud that sits in an ear hole
 const near=t=>F.sd(...t[0])<.0065;const G=new Map();for(const t of A)T.push(t);const keep=T.filter(t=>!near(t));if(keep.length)L.push(poly(keep,HEAD,lf,1));return L};
const near_=(Q,x,y,z)=>{let b=9,k=0;for(let i=0;i<Q.length-1;i++){const a=Q[i],d=sub(Q[i+1],a),p=[x-a[0],y-a[1],z-a[2]],t=cl(dot(p,d)/dot(d,d)),e=hypot(p[0]-d[0]*t,p[1]-d[1]*t,p[2]-d[2]*t);if(e<b){b=e;k=(i+t)/(Q.length-1)}}return[b,k]};
const PIECE={
 /* a plush Santa hat, its tip flopped over behind the left ear, with a deep band of white fur */
 santa:(F,o)=>{const ax=.075,az=.090,tl=-.10+(F.tilt||0),ro=-.05+(F.roll||0),O=[0,0,-.093],ct=cos(tl),st=sin(tl),cr_=cos(ro),sr=sin(ro),kz=ax/az,
   loc=(x,y,z)=>{const X=x-O[0],Y=y-O[1],Z=z-O[2],y1=Y*ct-Z*st,z1=Y*st+Z*ct;return[X*cr_-y1*sr,X*sr+y1*cr_,z1]},out=(u,h,w)=>{const X=u*cr_+h*sr,y1=-u*sr+h*cr_;return[O[0]+X,O[1]+y1*ct+w*st,O[2]-y1*st+w*ct]};
  for(O[1]=.18;O[1]>.02;O[1]-=.001){let q=0,b=0;for(let i=0;i<64;i++){const a=i/64*2*PI,x=sin(a),z=cos(a);if(abs(x)<.55&&F.sd(...out(x*(ax-.002),.0,z*(az-.002)))<-.003)q++;if(z<-.45&&abs(x)<.82&&F.sd(...out(x*(ax+.012),-.004,z*(az+.012)))<-.004)b++}if(q>4||b>2)break}
  if(F.seat)O[1]=F.seat;
  const Q=crv([[0,-.01,0],[0,.04,0],[.006,.082,-.012],[.036,.112,-.034],[.082,.104,-.052],[.118,.064,-.062],[.128,.020,-.062]],60),rq=[.076,.0745,.062,.047,.035,.026,.0165],rad=t=>{const u=cl(t)*(rq.length-1),i=min(rq.length-2,floor(u));return mix(rq[i],rq[i+1],ss(0,1,u-i)*.5+(u-i)*.5)},pm=Q[60],P0=[pm[0]+.004,pm[1]-.026,pm[2]/kz-.004],
   body=(u,h,w)=>{const[d,t]=near_(Q,u,h,w*kz),bn=ss(.3,.5,t)*ss(1,.85,t);// the plush gathers where it folds over, and sags in soft dents lower down
     return(d-rad(t))+.0042*bn*sin(t*88+vn(u*30,h*30,w*30)*5)*vn(t*9,u*14,w*14+3)*1.6+.007*ss(.05,.2,t)*(vn(u*20+5,h*24,w*20)-.5)*1.4},
   ear=s=>max(0,s),f=(x,y,z)=>{const[u,h,w]=loc(x,y,z),q=max(body(u,h,w),-h-.004);if(q>.02)return q;const s=F.sd(x,y,z);return max(q,(.0035-s)-max(0,.04-abs(u))*3-max(0,-w-.045)*3-cut(F,x,y,z))},
   red=H(o.c||'#8a0c14'),col=(x,y,z)=>{const g=.72+.4*vn(x*55,y*55,z*55)+.2*vn(x*170,y*170,z*170),d=ss(.55,.85,vn(x*26+2,y*26,z*26));return[...red.map((v,i)=>v*g*(1-.35*d)),0,3,0]},
   lo=[-.105,O[1]-.03,-.23],hi=[.175,O[1]+.17,.02],L=[net([...lo,...hi],.0022,f,col,HEAD,{local:lf,occ:(x,y,z)=>min(f(x,y,z),F.sd(x,y,z))})],
   // the band is a fat ring that the ears push through, the bobble a ball
   ring=(x,y,z)=>{const[u,h,w]=loc(x,y,z),k=hypot(u/ax,w/az)||1e-6,r=(k-1)*mix(ax,az,abs(w/az/k)**2),q=hypot(r-.0035,(h-.007)*.72)-.0125-.0035*(vn(x*62,y*62,z*62)-.5);if(q>.02)return q;return max(q,.0045-F.sd(x,y,z)-cut(F,x,y,z))},wh=l=>(x,y,z)=>{const g=.72+.3*vn(x*70,y*70,z*70);return fluff([.80*g,.775*g,.73*g],l)};
  L.push(furry(net([-.12,O[1]-.05,-.215,.12,O[1]+.05,.03],.0028,ring,wh(.0165),HEAD,{local:lf,occ:(x,y,z)=>min(ring(x,y,z),F.sd(x,y,z))}),{cov:2.6,max:70000,comb:(x,y,z,nx,ny,nz)=>[vn(x*90,y*90,z*90)-.5,-.25+vn(x*80,y*80+4,z*80)-.5,vn(x*90+9,y*90,z*90)-.5],lift:()=>.62,cell:.004}));
  const pc=out(...P0),R0=.0235,pom=(x,y,z)=>hypot(x-pc[0],y-pc[1],z-pc[2])-R0-.004*(vn(x*70,y*70,z*70)-.5);
  L.push(furry(net([...pc.map(v=>v-.03),...pc.map(v=>v+.03)],.0028,pom,wh(.0165),HEAD,{local:lf}),{cov:2.6,max:26000,comb:(x,y,z)=>[vn(x*90,y*90,z*90)-.5,-.2+vn(x*80,y*80+4,z*80)-.5,vn(x*90+9,y*90,z*90)-.5],lift:()=>.7,cell:.004}));return L},
 /* a full Santa beard: cheeks to chin to chest in long waved locks, with a curled moustache under the nose */
 beard:(F,o)=>{const[,ny,nzz]=F.nose,c0=H('#f3f0ea'),k=ny/-.058,T=nzz-.077,
   // locks: slow waves running down, each one swelling and thinning
   wave=(x,y,z)=>sin(x*150+sin(y*48+x*22)*1.5+z*60)*.5+sin(x*310-sin(y*70+2)*1.3+z*90)*.25,
   lip=z=>ny-.030-.10*max(0,-z-.0), // the mouth stays clear above this
   hang=(x,y,z)=>{const t=cl((ny-.036-y)/.165),w=mix(.044,.060,ss(0,.3,t))*pow(1-t*.985,.62),dp=mix(.034,.034,t)*pow(1-t*.985,.55),cz=.018+T+.012*sin(t*2.6),cx=.004*sin(t*5),e=hypot((x-cx)/w,(z-cz)/dp);return max((e-1)*min(w,dp)*.8,y-(ny-.034))},
   ck=(x,y,z)=>{const X=abs(x),p=F.gr(X,y,z),B=NECK[F.k],a=B?[.132,ny+.030,-.088]:[.098,ny+.022,-.078],b=B?[.100,ny-.010,-.045]:[.082,ny-.012,-.040],c=[.046,ny-.050,.012+T];const q=su(cap(X,y,z,...a,...b,B?.017:.010,.024),cap(X,y,z,...b,...c,.024,.027),.02);/* sideburns taper off up a broad cheek */return B?su(q,cap(X,y,z,.150,ny+.095,-.128,...a,.003,.017),.015):q},
   f=(x,y,z)=>{let q=su(hang(x,y,z),ck(x,y,z),.026);if(q>.03)return q;q+=wave(x,y,z)*.0036;const s=F.sd(x,y,z);
     // cheeks lie flat on the face, no further out than a pelt
     const X=abs(x),up=ss(ny-.05,ny+.0,y);q=max(q,s-mix(.2,.011,up));if(X<.055&&z>-.03)q=max(q,y-lip(z)-.25*max(0,X-.032));return max(q,.0012-s)},
   col=l=>(x,y,z)=>{const w=wave(x,y,z),g=(.74+.22*vn(x*60,y*20,z*60))*(1-.22*ss(-.1,.6,w)),t=cl((ny-.03-y)/.18);return fluff(c0.map((v,i)=>v*g*mix(1,[.97,.95,.92][i],1-t)),l(x,y,z))},
   // the ends rest on the chest, so they follow it more than the chin does
   wf=(x,y,z)=>{const j=.62*ss(ny-.018,ny-.045,y)*ss(-.05,-.005,z),t=ss(ny-.06,ny-.2,y)*.5;return[[JT.head,(1-j)*(1-t)],[JT.jaw,j*(1-t)],[JT.neck,t*.4],[JT.chest,t*.6]]},
   L=[furry(net([-.175,ny-.225,-.15,.175,.045,.10+T],.0026,f,col((x,y,z)=>mix(.024,.050,ss(ny-.0,ny-.09,y))),wf,{local:lf,occ:(x,y,z)=>min(f(x,y,z),F.sd(x,y,z))}),{cov:4.5,max:130000,comb:(x,y,z)=>{const q=x<0?-1:1,u=ss(ny-.06,-.0,y);return[cos(y*62+x*34+z*20)*.6+q*.5*u-x*2.2*ss(ny-.09,ny-.2,y),-1,-.7*u+.35*sin(y*70+x*60)]},lift:(x,y,z)=>.10,cell:.006})];
  for(const q of[1,-1]){const S_=[[.002,ny-.0145,nzz-.002],[.018,ny-.022,nzz-.004],[.040,ny-.034,nzz-.022],[.063,ny-.040,nzz-.044],[.084,ny-.028,nzz-.060],[.092,ny-.008,nzz-.062],[.082,ny+.004,nzz-.058]].map((p,i)=>{const l=F.lift([p[0]*q,p[1],p[2]],[.005,.009,.013,.018,.024,.028,.026][i]);return l}),Q=crv(S_,50),r=t=>.0142*pow(sin(PI*cl(.14+t*.84)),.7)*(1-.35*t)+.0008,
    g=(x,y,z)=>{const[d,t]=near_(Q,x,y,z);return d-r(t)+.0012*sin((y*.9+z*.4)*420+t*9)*(1-t)};const lo=[0,1,2].map(k=>min(...Q.map(v=>v[k]))-.018),hi=[0,1,2].map(k=>max(...Q.map(v=>v[k]))+.018);
    L.push(furry(net([...lo,...hi],.0019,g,col(()=>.019),HEAD,{local:lf,occ:(x,y,z)=>min(g(x,y,z),F.sd(x,y,z))}),{cov:2.6,max:16000,comb:(x,y,z)=>{const[,t]=near_(Q,x,y,z),i=min(48,floor(t*50));return add(sub(Q[i+2],Q[i]).map(v=>v*60),[0,-.05,0])},lift:()=>.10,stiff:()=>1,cell:.004}))}
  return L},
 /* aviators: wire rims, a double bridge over the muzzle, arms that vanish into the cheek fur */
 aviator:(F,o)=>{const rd=o.m==='shades',fr=metal(o.c||'#c79a56',.24),T=[],G=[],out=[...Array(56)].map((_,i)=>{const a=i/56*2*PI,c=cos(a),s=sin(a);if(rd)return[c*.0268+.0015,s*.0268];const r=1/pow(pow(abs(c),2.5)+pow(abs(s),2.5),1/2.5);let x=c*r*.0315,y=s*r*.0255;if(s<0){x+=.0055*s*s;y*=1.12;if(c<0)x+=.0075*s*s*-c*1.3}return[x,y]});
  // the glasses are as wide as the eyes are apart, and wrap further round a broad face
  const wide=F.eye[1][0]>.048,ex=wide?F.eye[1][0]-.0025:.0405;let dz=wide?-.03:-.01;const at=(q,u,v,b=0)=>{const wr=wide?.42:.3,tl=-.12,x=u*q,z0=-(u*u+v*v)*(rd?2.6:4.2)+b,X=x*cos(wr)+q*z0*sin(wr)*1,Z=-abs(0)+z0*cos(wr)-u*sin(wr);return[q*ex+X,.0015+v*cos(tl)-Z*sin(tl)*.0,Z+v*sin(-tl)*1+dz]};
  for(;dz<.05;dz+=.001){let m=9;for(const[u,v]of out)for(const q of[1,-1])m=min(m,F.sd(...at(q,u,v)));for(const[u,v]of out)for(const q of[1,-1])m=min(m,F.sd(...at(q,u*.5,v*.5)));if(m>.0032)break}
  for(const q of[1,-1]){const L=out.map(([u,v])=>at(q,u,v));T.push(...tube([...L,L[0],L[1]],rd?.0018:.00125,10,fr));
   // the lens: a shallow dish in two skins, tinted darker toward the top
   for(const[b,s]of[[.0006,1],[-.0006,-1]])for(let i=0;i<56;i++)for(let j=0;j<10;j++){const r0=j/10,r1=(j+1)/10,P=(k,r)=>{const e=out[k%56];return at(q,e[0]*r,e[1]*r,b)},A=P(i,r0),B=P(i+1,r0),C=P(i+1,r1),D=P(i,r1),k=hard(o.l||'#120d0a',.05),f=s*q>0;if(j)G.push(f?[A,C,B,k]:[A,B,C,k]);G.push(f?[A,D,C,k]:[A,C,D,k])}
   // hinge and arm
   const h=at(q,.0315,.009),a=[h];for(let i=1;i<=14;i++){const t=i/14;a.push(F.lift([q*mix(abs(h[0]),.1,min(1,t*1.3)),mix(h[1],-.004,t),mix(h[2],-.13,t)],mix(.0045,.001,t)))}const S_=a.map((p,i)=>i<1||i>13?p:[0,1,2].map(k=>(a[i-1][k]+p[k]*2+a[i+1][k])/4)),pth=crv(S_,40);T.push(...tube(pth,.0013,10,fr));G.push(...move(brick(.0024,.0042,.0032,.0007,fr),h,sub(S_[2],S_[0]),[0,1,0]))}
  const b1=at(1,-.0275,.0125),b2=at(1,-.0305,.003),arc=(p,up)=>{const n=16,L=[];for(let i=0;i<=n;i++){const t=i/n*2-1,x=-t*p[0],l=[x,p[1]+up*(1-t*t),p[2]+.004*(1-t*t)];const s=F.sd(...l);L.push(s<.004?[l[0],l[1]+(.004-s)*.8,l[2]+(.004-s)*.8]:l)}return L};if(rd)T.push(...tube(arc(at(1,-.0245,.006),.006),.0017,10,fr));else T.push(...tube(arc(b1,.0015),.0012,10,fr),...tube(arc(b2,.0045),.0013,10,fr));
  return[poly(T,HEAD,lf,1),poly(G,HEAD,lf,1)]},
 /* a strap over the crown carrying a row of forged fins */
 blades:(F,o)=>{const C=[0,-.005,-.11],st=metal(o.c||'#9ea2a9',.33),ed=metal('#d5d8dd',.2),dk=metal('#33353a',.4),N=64,P=[],Q=[],a0=.86,a1=-1.12,A=t=>mix(a0,a1,t);for(let i=0;i<=N;i++){const a=A(i/N),d=[0,cos(a),sin(a)];P.push(F.hit(C,d,.0055))}
  for(let k=0;k<6;k++)for(let i=1;i<N;i++)P[i]=P[i].map((v,j)=>(P[i-1][j]+v*2+P[i+1][j])/4);const nrm=P.map((p,i)=>{const t=sub(P[min(N,i+1)],P[max(0,i-1)]);return nz3(cr(t,[1,0,0])).map(v=>v)}),up=nrm[N/2][1]<0?-1:1,n=nrm.map(v=>v.map(x=>x*up));
  // the strap bends across the skull too: three strips, each laid on its own line
  const T=[],lay=(x,w,th,k,d=.0045)=>{const p=P.map((q,i)=>{const e=F.hit([x,C[1],C[2]],[0,cos(A(i/N)),sin(A(i/N))],d);return e});for(let k=0;k<5;k++)for(let i=1;i<N;i++)p[i]=p[i].map((v,j)=>(p[i-1][j]+v*2+p[i+1][j])/4);const nn=p.map(q=>F.gr(...q,.012));T.push(...sweep(p,nn,band(w,th),k));return[p,nn]};
  const[sp,sn]=lay(0,.034,.0036,LTH);const W=[];const M=13;for(let i=0;i<M;i++){const t=(i+.75)/(M+.5),j=t*N,a=floor(j),p=[0,1,2].map(k=>mix(sp[a][k],sp[a+1][k],j-a)),y=n[a],z=nz3(sub(sp[a+1],sp[a])),l=(o.l||.092)*(.42+.58*pow(sin(PI*pow(t,.85)),.8)),lean=.32+.35*t,w=.0105,
    // one fin: a hollow-ground diamond that sweeps back to a point
    R_=[[0,1.0,.0042],[.12,.98,.0036],[.3,.86,.0031],[.52,.66,.0026],[.74,.42,.0019],[.9,.19,.0012],[1,.004,.0003]].map(([u,ww,h])=>{const c=add(add(p,y,.003+u*l),z,lean*l*u*u);return[[0,ww*w],[h*.42,ww*w*.42],[h,0],[h*.42,-ww*w*.42],[0,-ww*w],[-h*.42,-ww*w*.42],[-h,0],[-h*.42,ww*w*.42]].map(([x,f])=>add(add(c,[1,0,0],x),z,f))});
   const fin=[];for(let r=0;r<R_.length-1;r++)for(let j=0;j<8;j++){const A=R_[r][j],B=R_[r][(j+1)%8],D=R_[r+1][j],E=R_[r+1][(j+1)%8];const kk=j===3||j===4||j===0||j===7?ed:st;fin.push([A,B,E,kk],[A,E,D,kk])}W.push(...solid(fin));
   T.push(...move(brick(.0068,.0042,.0098,.0012,dk),add(p,y,.0042),y,z));for(const q of[1,-1])T.push(...move(rivet(.0017,st),add(add(p,y,.0045),[q*.0067,0,0]),[q,0,0]))}
  for(let i=0;i<=22;i++){const j=min(N,Math.round(i/22*N)),y=sn[j];for(const q of[1,-1])T.push(...move(rivet(.0024,st),add(add(sp[j],[q*.0132,0,0]),y,.0034),y))}
  return[poly(T,HEAD,lf,1),poly(W,HEAD,lf,1)]},
 /* horns: ridged, growing out of the brow fur */
 horns:(F,o)=>{const L=[];for(const q of[1,-1]){const b=F.hit([q*.03,.02,-.06],[q*.1,1,.12],-.013),Q=crv([[0,0,0],[.016,.034,.006],[.034,.072,-.004],[.04,.112,-.03],[.028,.146,-.058]].map(v=>[b[0]+v[0]*q,b[1]+v[1],b[2]+v[2]]),90),r0=.0165,bk=H(o.c||'#2a2320'),tp=H(o.t||'#0c0a0a'),bs=H(o.b||'#3a2f28');
   const f=(x,y,z)=>{let d=9,i0=0,i1=90;{let b=9,k=0;for(let i=0;i<=90;i+=6){const e=hypot(x-Q[i][0],y-Q[i][1],z-Q[i][2]);if(e<b){b=e;k=i}}i0=max(0,k-8);i1=min(90,k+8)}for(let i=i0;i<i1;i+=2){const t=i/90,t2=(i+2)/90,a=Q[i],c=Q[min(90,i+2)],R=u=>r0*pow(1-u*.985,.78);const e=cap(x,y,z,...a,...c,R(t),R(t2));if(e<d){d=e;f.t=t}}const t=f.t,rg=abs(sin(t*34+vn(x*60,y*60,z*60)*1.1));return d+.0017*(1-t)*(1-pow(rg,.55))+.0005*ridge(x*160,y*24,z*160)-.0018*ss(.12,.03,t)};
   const lo=[0,1,2].map(k=>min(...Q.map(v=>v[k]))-.024),hi=[0,1,2].map(k=>max(...Q.map(v=>v[k]))+.024);
   L.push(net([...lo,...hi],.0017,f,(x,y,z)=>{f(x,y,z);const t=f.t,g=.75+.5*vn(x*220,y*40,z*220),rg=pow(abs(sin(t*34+vn(x*60,y*60,z*60)*1.1)),.6),k=ss(.0,.2,t),e=ss(.45,.95,t),c=[0,1,2].map(i=>mix(mix(bs[i],bk[i],k),tp[i],e)*g*mix(.5,1.1,rg));return[...c,0,1+mix(.5,.24,e),0]},HEAD,{local:lf}))}return L},
 /* a small battered crown worn crooked between the ears */
 crown:(F,o)=>{const g=metal(o.c||'#bd8c48',.33),dg=metal('#6e4f28',.5),r=o.r||.045,T=[],G=[],ro=o.ro??-.2,ptc=-.1,c=[.004,0,-.088],ax=nz3([sin(ro)*-1,cos(ro),sin(ptc)]),X=nz3(cr(ax,[0,0,1])),Z=cr(X,ax),P=(a,h,R_)=>add(add(add(c,X,sin(a)*R_),Z,cos(a)*R_),ax,h);
  for(c[1]=.05;c[1]<.2;c[1]+=.001){let m=9,q=0;for(let i=0;i<40;i++){const s=F.sd(...P(i/40*2*PI,0,r));m=min(m,s);q+=s<.004?1:0}if(m>-.010&&q<16)break}
  if(F.seat)c[1]=F.seat;
  const n=7,rs=120,prof=[[-.0032,0],[.0008,-.001],[.0018,.0012],[.001,.0034],[.0004,.005],[.0004,.0150],[.001,.0166],[.0018,.0186],[.0008,.0206]],top=(a)=>{const u=((a/(2*PI)*n)%1+1)%1,k=floor(((a/(2*PI)*n)%n+n)%n),hh=[.043,.03,.038,.027,.041,.031,.036][k],v=abs(u-.5)*2;return .0206+hh*pow(1-v,1.55)+.0015*sin(a*23)};
  // band and points are one sheet, double walled; hammer marks come from pushing the wall in and out
  const dent=(a,h)=>.0011*(vn(sin(a)*5+9,h*110,cos(a)*5+9)-.5)*2,ring=(h,R_)=>[...Array(rs)].map((_,i)=>{const a=i/rs*2*PI;return[a,h,R_]}),rows=[];for(const[d,h]of prof)rows.push([...Array(rs)].map((_,i)=>{const a=i/rs*2*PI;return P(a,h,r+d+dent(a,h)*(h>.005&&h<.016?1:.3))}));for(let k=1;k<=12;k++)rows.push([...Array(rs)].map((_,i)=>{const a=i/rs*2*PI,h=mix(.0206,top(a),k/12);return P(a,h,r+.0004+(h-.02)*.24+dent(a,h))}));
  for(let k=12;k>=0;k--)rows.push([...Array(rs)].map((_,i)=>{const a=i/rs*2*PI,h=mix(.0,top(a)-.0004,k/12);return P(a,h,r-.0018+max(0,h-.02)*.24+dent(a,h))}));rows.push(rows[0]);
  for(let j=0;j<rows.length-1;j++)for(let i=0;i<rs;i++){const A=rows[j][i],B=rows[j][(i+1)%rs],C=rows[j+1][(i+1)%rs],D=rows[j+1][i],k=j>9+12?dg:g;T.push([A,B,C,k],[A,C,D,k])}
  for(let k=0;k<n;k++){const a=(k+.5)/n*2*PI,h=top(a),b=P(a,h+.0018,r+.0004+(h-.02)*.24),y=nz3(sub(P(a,1,r),P(a,0,r)));G.push(...move(lath([[.0,-.0036],[.002,-.003],[.0033,-.0014],[.0036,0],[.0033,.0014],[.002,.003],[0,.0036]],18,g),b,y));const p=P(a,.0102,r+.0012),d=nz3(sub(P(a,0,1),P(a,0,0))),big=k%2===0,m=hard(big?'#8c0814':'#141318',.12),s=big?.0062:.0044;G.push(...move(lath([[s*1.28,-.002],[s*1.28,.0008],[s*1.12,.0018],[s*.98,.0014]],22,g),p,d),...move(lath([[s*1.0,.0006],[s*.96,.0018],[s*.78,.0032],[s*.45,.0043],[0,.0047]],22,m),p,d))}
  return[poly(solid(T),HEAD,lf,1),poly(G,HEAD,lf,1)]},
 /* a bandana tied over the muzzle: one folded square, taut from nose to cheeks, hanging to a point under the chin, knotted at the nape */
 bandana:(F,o)=>{const[,ny,nzz]=F.nose,C=-.085,NA=144,NY=46,y1=.05,y0=-.2,yy=j=>mix(y0,y1,j/NY),an=i=>i/NA*2*PI-PI,G=[];
  // what the cloth lies on, level by level: the head, with every hollow bridged (cloth can't dip into one)
  for(let j=0;j<=NY;j++){const y=yy(j),r=[...Array(NA)].map((_,i)=>{const a=an(i),d=[sin(a),0,cos(a)],p=F.hit([0,y,C],d,.0075,.28);return max(.02,hypot(p[0],p[2]-C))}),q=[];for(let i=0;i<NA;i++){let m=r[i];for(let u=1;u<20;u++)for(let v=1;v<20;v+=2){const A=r[(i-u+NA)%NA],B=r[(i+v)%NA],a=u/NA*2*PI,b=v/NA*2*PI,h=A*B*sin(a+b)/(A*sin(a)+B*sin(b));if(h>m)m=h}q.push(mix(r[i],m,abs(an(i))<1.9?.8:.4))}G.push(q)}
  // below the jaw it hangs from whatever sticks out above it
  for(let j=NY-1;j>=0;j--)for(let i=0;i<NA;i++)G[j][i]=max(G[j][i],G[j+1][i]-(y1-y0)/NY*mix(.42,1.6,ss(-.115,-.05,yy(j))));
  for(let k=0;k<5;k++)for(let j=0;j<=NY;j++){const r=G[j].slice();for(let i=0;i<NA;i++)G[j][i]=(r[(i+NA-1)%NA]+2*r[i]+r[(i+1)%NA]+(j?G[j-1][i]:r[i])+(j<NY?G[j+1][i]:r[i]))/6}
  // room for long hair that hangs down one side of the face: [direction, width, how much]
  if(UNDERCLOTH[F.k]){const[a0,w,h]=UNDERCLOTH[F.k];G.forEach(r=>{for(let i=0;i<NA;i++)r[i]+=h*Math.exp(-(((an(i)-a0)/w)**2))})}
  const rad=(a,y)=>{const u=((a+PI)/(2*PI)*NA+NA*2)%NA,v=cl((y-y0)/(y1-y0))*NY*.9999,i=floor(u),j=floor(v),f=u-i,g=v-j,e=(j,i)=>G[j][i%NA];return mix(mix(e(j,i),e(j,i+1),f),mix(e(j+1,i),e(j+1,i+1),f),g)};
  const top=a=>{const x=abs(a);return mix(mix(-.024,-.03,ss(0,.35,x)),mix(-.012,.012,ss(1.7,2.9,x)),ss(.5,1.7,x))},bot=a=>{const x=abs(a);return top(a)-.036-.012*ss(2.2,1.4,x)-.105*pow(cl(1-x/1.75),.85)},U=520,V=110,AM=max(3,PI-.007/rad(PI,0)),W=[],aa=u=>{const x=u*2-1;return AM*Math.sign(x)*pow(abs(x),1.25)},S_=[0];for(let i=1;i<=U;i++){const f=q=>{const a=aa(q/U),r=rad(a,-.07);return[sin(a)*r,0,cos(a)*r]};S_.push(S_[i-1]+hypot(...sub(f(i),f(i-1))))}
  const FO=[],at=(u,v,k)=>{const a=aa(u),x=abs(a),t=top(a),b=bot(a),y=mix(t,b,v),r=rad(a,y),dn=t-y,
    // creases run from the nose back to the knot, gathers fall under the chin
    w=vn(a*2.2+7,y*30,3)*3,f1=(pow(abs(sin(dn*(78-22*min(x,1.6))+w+x*2.5)),1.4)-.45)*.0075*ss(.2,.75,x)*ss(0,.012,dn)*ss(3.1,2.4,x),f2=sin(a*8.5+w*1.3)*.0065*ss(-.095,-.15,y)*ss(1.5,.9,x),f3=(vn(a*5,y*40,9)-.5)*.004*ss(0,.02,dn),R=r+.0012+f1+f2+f3;FO[k]=cl(1+(f1+f2*.7+f3)*120,.5,1.3);const p=[sin(a)*R,y,C+cos(a)*R],lim=mix(.0055,.0125,ss(.02,.05,p[2]));
   for(let k=0;k<14;k++){const s=F.sd(...p);if(s>=lim)break;const g=max(.0008,(lim-s)*.9);p[0]+=sin(a)*g;p[2]+=cos(a)*g}return p};
  for(let j=0;j<=V;j++)W.push([...Array(U+1)].map((_,i)=>at(i/U,j/V,j*(U+1)+i)));
  const c0=H(o.c||'#6a0c14'),jw=(x,y,z)=>{const k=.55*ss(ny-.02,ny-.055,y)*ss(-.06,-.01,z);return[[JT.head,1-k],[JT.jaw,k]]},cloth=cotton(c0);
  const L=[sheet(W,(j,i)=>cloth(W[j][i],FO[j*(U+1)+i]),{th:.0011,wf:jw,uv:(j,i)=>{const a=aa(i/U),l=bot(a)-top(a),v=j/V;return cloth.uv(S_[i]-S_[U]/2,-v*l,-min(v,1-v)*l)}})];
  return[...L,...knot(F,[0,mix(top(3),bot(3),.5),C-rad(PI,-.008)-.004],cotton(c0,.034),1)]},
 /* a bandana rolled into a band and tied round the brow */
 band:(F,o)=>{const U=360,V=30,C=-.1,wd=.041,mid=z=>.046+(BROW[F.k]||.44)*(z+.02),P=[];const ray=(a,v)=>{const s=(v-.5)*wd;let p=[0,.03,0];for(let k=0;k<4;k++)p=F.hit([0,mid(p[2])+s,C],[sin(a),0,cos(a)],.0052,.28);return hypot(p[0],p[2]-C)};
  const NA=120,NV=6,G=[...Array(NV+1)].map((_,j)=>[...Array(NA)].map((_,i)=>ray(i/NA*2*PI-PI,j/NV)));for(let k=0;k<4;k++)for(const r of G){const q=r.slice();for(let i=0;i<NA;i++){let m=q[i];for(let u=1;u<9;u++){const A=q[(i-u+NA)%NA],B=q[(i+u)%NA],h=A*B/(A+B)*2*cos(u/NA*2*PI);m=max(m,mix(q[i],h,.7))}r[i]=k<2?m:(q[(i+NA-1)%NA]+2*q[i]+q[(i+1)%NA])/4}}
  const rad=(a,v)=>{const u=((a+PI)/(2*PI)*NA+NA*2)%NA,w=v*NV*.9999,i=floor(u),j=floor(w);return mix(mix(G[j][i%NA],G[j][(i+1)%NA],u-i),mix(G[j+1][i%NA],G[j+1][(i+1)%NA],u-i),w-j)};
  const at=(a,v)=>{const x=abs(a),w=vn(a*3+4,v*2,5)*2.5,pin=ss(2.5,3.1,x),v_=mix(v,.5,.45*pin),r=rad(a,v_)+.0016*sin(PI*v)+(pow(abs(sin(v*8.4+w+a*.7)),1.5)-.5)*.0034*ss(0,.12,v)*ss(1,.88,v)+(vn(a*7,v*3,2)-.5)*.0025,z=C+cos(a)*r;return[sin(a)*r,mid(z)+(v_-.5)*wd+.0035*sin(a*1.3+1),z]};
  for(let j=0;j<=V;j++)P.push([...Array(U+1)].map((_,i)=>at(i/U*2*PI-PI,j/V)));const c0=H(o.c||'#17161a'),cloth=cotton(c0,wd);
  return[sheet(P,(j,i)=>cloth(P[j][i]),{th:.0022,uv:(j,i)=>cloth.uv((i/U-.5)*.62,j/V*wd,min(j,V-j)/V*wd)}),...knot(F,P[V>>1][0].map((v,i)=>v+(i===2?-.003:0)),cotton(c0,.034),1.1)]},
 /* a stitched leather patch over the left eye, its strap slanting across the brow */
 patch:(F,o)=>{const lth=H(o.c||'#1c1614'),e=F.eye[1],n0=nz3([.42,.02,1]),X=nz3(cr([0,1,0],n0)),Y=cr(n0,X),c0=add(e,n0,.0),W=.0335,Hh=.0285,T=[],J=28,U=72,
   out=a=>{const c=cos(a),s=sin(a),r=1/pow(pow(abs(c),2.4)+pow(abs(s),2.4),1/2.4);return[c*r*W*(s<0?1-.22*s*s:1),s*r*Hh*(s<0?1.12:1)]},lay=(x,y)=>{const p=add(add(c0,X,x),Y,y);let q=add(p,n0,.045);for(let t=0;t<.075;t+=.0008){const u=add(q,n0,-t);if(F.sd(...u)<.0042)return.045-t}return-.03};
  // the shell rests on the socket's rim and domes over the eye
  const rim=[...Array(U)].map((_,i)=>lay(...out(i/U*2*PI)));for(let k=0;k<6;k++){const r=rim.slice();for(let i=0;i<U;i++)rim[i]=(r[(i+U-1)%U]+2*r[i]+r[(i+1)%U])/4}const P=[];
  const hub=max(...[0,1,2,3,4,5,6,7].map(i=>lay(cos(i)*W*.4,sin(i)*Hh*.4)),lay(0,0))+.0035,mean=rim.reduce((a,b)=>a+b)/U,hb=max(hub,mean+.006);
  for(let j=0;j<=J;j++)P.push([...Array(U+1)].map((_,i)=>{const r=j/J,[x,y]=out(i/U*2*PI),b=lay(x*r,y*r),d=max(mix(hb,rim[i%U],pow(r,2.1)),b>-.02?b-.0006:-1);return add(add(add(c0,X,x*r),Y,y*r),n0,d)}));
  const col=(j,i)=>{const r=j/J,g=.8+.5*vn(P[j][i][0]*130,P[j][i][1]*130,P[j][i][2]*130),k=r>.93?.7:r>.9?1.5:1;return[...lth.map(v=>v*g*k),.784,3,0]},L=[sheet(P,col,{th:.0026,out:n0})];
  // stitches just inside the rim, a claw mark scored across the middle
  const on=(x,y)=>{const a=atan2(y/Hh,x/W);let u=((a/(2*PI)+1)%1)*U;const ex=out(u/U*2*PI),r=min(1,hypot(x,y)/hypot(...ex))*J*.999,i=floor(u),j=floor(r);const m=(k,l)=>[0,1,2].map(q=>mix(P[k][l%U][q],P[k][(l+1)%U][q],u-i));return[0,1,2].map(q=>mix(m(j,i)[q],m(j+1,i)[q],r-j))},th=[...H('#8d7f66'),0,3,0],sc=[...H('#5e4637'),0,3,0];
  for(let i=0;i<30;i++){const p=[0,.33,.66,1].map(t=>{const[x,y]=out((i+.18+t*.6)/30*2*PI);return add(on(x*.845,y*.845),n0,.0012+.0009*sin(PI*t))});T.push(...tube(p,.00062,6,th))}
  for(const k of[-1,0,1]){const p=[...Array(13)].map((_,i)=>{const t=i/12*2-1;return add(on(k*.0085+t*.0062+.001,t*.0165*(1-.18*abs(k))+k*.001),n0,.0010)});T.push(...tube(p,t=>.0002+.00125*pow(sin(PI*cl(t,.02,.98)),.6),8,sc))}
  // the strap: over the brow, inside the far ear, round the back and up under the near ear
  const A=add(on(-W*.80,Hh*.62),n0,.0002),B=add(on(W*.88,-Hh*.05),n0,.0002),N=84,Q=[],C=[0,.0,-.1],ta=atan2(A[0],A[2]+.1),tb=atan2(B[0],B[2]+.1)-2*PI;for(let i=0;i<=N;i++){const t=i/N,a=mix(ta,tb,t),y=crv([[A[1]],[.05],[.046],[.012],[-.03],[-.045],[-.036],[-.018],[B[1]]],100)[Math.round(t*100)][0];Q.push(F.hit([0,y,C[2]],[sin(a),0,cos(a)],.0040,.28))}
  for(let k=0;k<7;k++)for(let i=1;i<N;i++)Q[i]=Q[i].map((v,j)=>(Q[i-1][j]+v*2+Q[i+1][j])/4);Q[0]=A;Q[N]=B;const M=Q.map((p,i)=>i===0||i===N?n0:F.gr(...p,.014));for(let k=0;k<4;k++)for(let i=1;i<N;i++)M[i]=nz3(M[i].map((v,j)=>M[i-1][j]+v*2+M[i+1][j]));T.push(...sweep(Q,M,band(.0088,.0024,.0007),LTH));
  for(const p of[A,B])T.push(...move(rivet(.0026,STL),add(p,n0,.0022),n0));{const i=32,p=add(Q[i],M[i],.0026),t=nz3(sub(Q[i+1],Q[i-1])),x=nz3(cr(M[i],t)),q=(a,b)=>add(add(p,x,a),t,b);T.push(...tube([q(-.0066,-.0055),q(0,-.0055),q(.0066,-.0055),q(.0068,0),q(.0066,.0055),q(0,.0055),q(-.0066,.0055),q(-.0068,0),q(-.0066,-.0055),q(0,-.0055)],.0011,10,STL),...tube([q(-.0064,0),q(0,.0003),q(.0064,0)],.0009,8,STL))}
  return[...L,poly(T,HEAD,lf,1)]},
 /* a road-worn hat in black leather, creased and curled, with holes for the ears and a band of silver conchos */
 outlaw:(F,o)=>hat(F,{ax:.074,az:.090,H:.1,tilt:-.11,roll:.05,flare:-.13,c:o.c||'#1d1715',lea:1,bandC:'#3a2418',bh:.021,
   lid:(u,w)=>-.021*Math.exp(-(u*u)/.00042)*ss(-.09,-.03,w)-.010*ss(.02,.075,w)-.004*ss(-.04,-.09,w),pinch:(u,h,w)=>.013*Math.exp(-pow((w-.048)/.026,2))*ss(.03,.085,h),
   Rx:.172,Rz:.170,brim:(u,w)=>{const x=abs(u);return.052*pow(ss(.075,.17,x),1.35)*(1-.25*ss(.05,.17,w))-.018*ss(.09,.18,w)-.012*ss(-.1,-.18,w)+.0022*sin(u*31+w*17)},
   trim:(T,at,B)=>{for(let i=0;i<18;i++){const a=i/18*2*PI,[p,n]=at(a,.0125,.0022);if(i%3===0)T.push(...move(lath([[.0098,-.002],[.0098,.0006],[.0092,.0014],[.0084,.0012],[.0078,.0020],[.0052,.0034],[.0044,.0030],[.0034,.0042],[0,.0048]],24,STL),p,n),...[...Array(8)].flatMap((_,k)=>{const y=nz3(n),x=nz3(cr(y,[0,1,0])),z=cr(x,y),b=k/8*2*PI;return move(rivet(.00105,STL),add(add(add(p,x,cos(b)*.0067),z,sin(b)*.0067),y,.0022),y)}));else T.push(...move(cone(.0030,.0058,STL),p,n))}}}),
 /* a battered felt top hat, crumpled at the crown */
 tophat:(F,o)=>hat(F,{ax:.071,az:.086,H:.13,tilt:-.08,roll:-.09,flare:.13,c:o.c||'#232026',bandC:'#6d0c14',bh:.030,
   lid:(u,w)=>-.007*Math.exp(-(u*u+w*w)/.0022)+.0025*sin(u*40+1),pinch:(u,h,w)=>.0065*(vn(u*17+3,h*26,w*17)-.42)*2*ss(.03,.06,h)+.0045*sin(h*86+vn(u*20,2,w*20)*4)*ss(.035,.06,h)*ss(.125,.09,h)*vn(u*11+5,h*8,w*11),
   Rx:.130,Rz:.140,brim:(u,w)=>.03*pow(ss(.06,.13,abs(u)),1.4)-.010*ss(.08,.14,abs(w))+.0018*sin(u*37+w*23),
   trim:(T,at)=>{for(let i=0;i<30;i++){const a=i/30*2*PI,[p,n]=at(a,.0355,.0004);T.push(...move(lath([[.0044,-.002],[.0044,.0007],[.0038,.0011],[0,.0056]],4,STL),p,n))}
    // safety pins through the band
    for(const[a,r]of[[.62,.5],[.84,-.35],[1.02,.25]]){const[p,n]=at(a,.0165,.0022),x=nz3(cr([0,1,0],n)),y=cr(n,x),q=(u,v,d=0)=>add(add(add(p,x,u*cos(r)-v*sin(r)),y,u*sin(r)+v*cos(r)),n,d);T.push(...tube(crv([q(-.0125,-.0018,.001),q(0,-.0022,.0016),q(.0115,-.002,.001),q(.0142,0,.001),q(.0115,.0022,.001),q(0,.0026,.0016),q(-.012,.002,.001)],40),.00072,8,STL),...move(brick(.0026,.0036,.0014,.0009,STL),q(-.0135,.0001,.001),y.map((v,k)=>v*cos(r)-x[k]*sin(r)),n))}}}),
 shades:(F,o)=>PIECE.aviator(F,o),
 /* a tall brown leather topper with brass clockwork on the band and a pair of goggles pushed up on it */
 steam:(F,o)=>{let OUT,AT;const L=hat(F,{ax:.071,az:.086,H:.142,tilt:-.09,roll:.07,flare:.16,c:'#4a2c18',lea:1,bandC:'#191210',bh:.034,
   lid:(u,w)=>-.005*Math.exp(-(u*u+w*w)/.0030),pinch:(u,h,w)=>.0030*(vn(u*17+3,h*22,w*17)-.42)*2*ss(.04,.07,h)+.0030*Math.exp(-pow((h-.132)/.0022,2)),
   Rx:.134,Rz:.146,brim:(u,w)=>.034*pow(ss(.062,.134,abs(u)),1.35)-.012*ss(.08,.146,abs(w))+.0012*sin(u*33+w*21),
   trim:(T,at)=>{AT=at;const br=BRS,cu=metal('#9c5a34',.36),dk=metal('#4f3c28',.42);
     // edge wires above and below the band, rivets between
     for(const h of[.0008,.0348])for(let i=0;i<96;i++){const a=i/96*2*PI,[p]=at(a,h,.0022),[q]=at(a+2*PI/96,h,.0022);if(F.sd(...p)>.007&&F.sd(...q)>.007)T.push(...tube([p,q],.0015,8,br))}
     const lay=(a,h,d,M,sp=0)=>{const[p,n]=at(a,h,d),z=nz3(cr(n,[0,1,0])),y=cr(z,n);T.push(...move(M,p,n,add(z.map(v=>v*cos(sp)),y,sin(sp))))};
     // the train of gears runs round the right side of the crown
     lay(-.62,.036,.0030,cog(.0215,16,.0030,br,5),.1);lay(-.62,.036,.0066,cog(.0100,10,.0026,cu,0),.3);lay(-1.02,.022,.0034,cog(.0125,11,.0028,cu,4),.2);lay(-.98,.058,.0030,cog(.0150,13,.0026,dk,4),0);lay(-.27,.020,.0034,cog(.0105,10,.0026,cu,0),.35);
     for(const[a,h,d]of[[-.62,.036,.0088],[-1.02,.022,.0056],[-.98,.058,.0050],[-.27,.020,.0056]])lay(a,h,d,rivet(.0030,STL));
     for(const a of[2.2,2.6,3.0,3.4,3.8])lay(a,.0175,.0022,rivet(.0027,br));
     // a pressure gauge on the other side
     lay(.95,.050,.0022,lath([[.0165,-.003],[.0165,.0036],[.0152,.0048],[.0142,.0042],[.0140,.0028]],36,br));lay(.95,.050,.0022,lath([[.0141,.0024],[.0,.0024]],36,hard('#e4dcc4',.35)));for(let k=0;k<9;k++){const[p,n]=at(.95,.050,.0050),z=nz3(cr(n,[0,1,0])),y=cr(z,n),b=-2.3+k*.575,d=add(z.map(v=>v*sin(b)),y,cos(b));T.push(...tube([add(p,d,.0098),add(p,d,.0124)],.00042,5,hard('#15110e',.5)))}
     {const[p,n]=at(.95,.050,.0053),z=nz3(cr(n,[0,1,0])),y=cr(z,n),d=nz3(add(z.map(v=>v*.75),y,.65));T.push(...tube([add(p,d,-.003),add(p,d,.0105)],u=>.0008*(1.1-u),6,hard('#8c1512',.4)),...move(rivet(.0018,br),p,n))}}});
  // goggles resting on the front of the crown
  const G=[],lea=LTH;for(const q of[1,-1]){const[p,n0]=AT(q*.30,.062,.0068),n=nz3(add(n0,[q*.10,.10,0]));G.push(...cup(p,n,.0205,.018,BRS,hard('#0f1a14',.05)))}
  {const pts=[],ns=[];for(let i=0;i<=80;i++){const a=.62+i/80*(2*PI-1.24),[p,n]=AT(a,.060-.004*sin((a-.62)/(2*PI-1.24)*PI),.0012);pts.push(p);ns.push(n)}const ok=pts.map(p=>F.sd(...p)>.006);let a=0;for(let i=1;i<=pts.length;i++)if(i===pts.length||!ok[i]){if(i-a>3)G.push(...sweep(pts.slice(a,i),ns.slice(a,i),band(.0125,.0022,.0006),lea));a=i+1}
   const[a1]=AT(.13,.060,.012),[a2]=AT(-.13,.060,.012);G.push(...tube([a1,mix3(a1,a2,.5).map((v,k)=>v+(k===2?.003:0)),a2],.0026,10,BRS))}
  L.push(poly(G,HEAD,lf,1));return L},
 /* a biker's leather cap: soft crown, short peak, rows of cone spikes */
 cap:(F,o)=>{const L=hat(F,{ax:.079,az:.094,H:F.k==='cat_punk'?.060:.050 /* room for her quiff */,tilt:-.13,roll:.0,flare:.10,c:o.c||'#1b1614',lea:1,bandC:'#120e0d',bh:.020,
   lid:(u,w)=>.020*(1-cl(hypot(u/.082,w/.097)))-.012*ss(.0,.09,w)+.002*sin(u*60)*ss(.02,.06,hypot(u,w)),pinch:(u,h,w)=>-.010*ss(.018,.034,h)*ss(.056,.040,h)+.0026*(vn(u*22,h*18,w*22)-.5)*2*ss(.02,.03,h),
   Rx:.092,Rz:.150,brim:(u,w)=>w<.03?.012:-.016*ss(.05,.150,w)-1.9*u*u*ss(.04,.12,w)+.004,front:1,
   trim:(T,at)=>{for(let i=0;i<26;i++){const a=i/26*2*PI,[p,n]=at(a,.0105,.0022);T.push(...move(cone(.0042,.0125,STL),p,n))}
     // chain across the front
     const n=30,P=[...Array(n+1)].map((_,i)=>{const t=i/n*2-1,[p,m]=at(t*.80,.0285-.010*(1-t*t),.0050);return[p,m]});for(let i=0;i<n;i++){const[a,m]=P[i],b=P[i+1][0],c=mix3(a,b,.5),t=nz3(sub(b,a)),l=hypot(...sub(b,a))*.78,s=i%2?m:nz3(cr(t,m));T.push(...tube([...Array(13)].map((_,k)=>{const w=k/12*2*PI;return add(add(c,t,cos(w)*l),s,sin(w)*.0031)}),.00095,7,STL))}
     for(const a of[-.82,.82]){const[p,m]=at(a,.0285,.0024);T.push(...move(rivet(.0040,STL),p,m))}}});return L},
 /* a knitted beanie: deep ribs, a turned-up cuff, holes for the ears */
 beanie:(F,o)=>{const ax=.083,az=.100,top=.080,tl=-.16+(F.tilt||0),ro=.03+(F.roll||0),O=[0,0,-.093],ct=cos(tl),st=sin(tl),cr_=cos(ro),sr=sin(ro),mn=ax,kn=H(o.c||'#22242a'),cf=H(o.k||'#7a0f16'),
   loc=(x,y,z)=>{const X=x-O[0],Y=y-O[1],Z=z-O[2],y1=Y*ct-Z*st,z1=Y*st+Z*ct;return[X*cr_-y1*sr,X*sr+y1*cr_,z1]},out=(u,h,w)=>{const X=u*cr_+h*sr,y1=-u*sr+h*cr_;return[O[0]+X,O[1]+y1*ct+w*st,O[2]-y1*st+w*ct]};
  // pulled down until the cuff meets the skull; at the back the skull has to stay under it, or its fur would lie on top
  for(O[1]=.18;O[1]>.02;O[1]-=.001){let q=0,b=0;for(let i=0;i<64;i++){const a=i/64*2*PI,x=sin(a),z=cos(a);if(abs(x)<.55&&F.sd(...out(x*(ax-.001),.0,z*(az-.001)))<-.002)q++;if(z<-.45&&abs(x)<.82)for(const h of[-.006,.012])if(F.sd(...out(x*(ax+.004),h,z*(az+.004)))<-.001)b++}if(q>3||b>1)break}
  if(F.seat)O[1]=F.seat;
  const ribs=a=>pow(abs(sin(a*30)),.7),crn=(u,h,w)=>{const a=atan2(u/ax,w/az),H_=max(0,h-.012)/(top-.012),k=pow(pow(hypot(u/ax,w/az),2.3)+pow(H_,2.3),1/2.3)-1;return[k*mn*.9,a,H_]},
   parts=(x,y,z)=>{const[u,h,w]=loc(x,y,z),[d,a,q]=crn(u,h,w),fd=1-.75*ss(.75,1,q),sag=.0035*(vn(u*26+3,h*26,w*26)-.5)*2,dome=max((F.seat?su(d,swell(F,x,y,z,.004),.008):d)-.0010-.0021*ribs(a)*fd+sag*ss(.3,.6,q),-h),r0=(hypot(u/ax,w/az)-1)*mix(ax,az,abs(w/az)),rr=F.seat?su(r0,swell(F,x,y,z,.003),.008):r0,e=abs(h-.0125)-.0165,cu=hypot(max(0,abs(rr-.0052)-.0012-.0017*ribs(a)),max(0,e+.0028))-.0028;return[dome,cu,a,h]},
   f=(x,y,z)=>{const[d,c]=parts(x,y,z),q=min(d,c);if(q>.02)return q;const[u,,w]=loc(x,y,z);return max(q,(.0034-F.sd(x,y,z))-max(0,.04-abs(u))*3-max(0,-w-.045)*3-cut(F,x,y,z))},
   col=(x,y,z)=>{const[d,c,a,h]=parts(x,y,z),k=c<d,v=.56+.6*ribs(a)*(.78+.22*sin(h*1900+(ribs(a)>.5?1.6:0)))+.22*(vn(x*140,y*140,z*140)-.5);return[...(k?cf:kn).map(q=>q*v),0,3,0]};
  return[net([-.115,O[1]-.05,-.225,.115,O[1]+.105,.035],.0018,f,col,HEAD,{local:lf,occ:(x,y,z)=>min(f(x,y,z),F.sd(x,y,z))})]},
 /* welder's goggles: two deep steel cups on leather pads, near-black glass, a wide strap */
 weld:(F,o)=>{const T=[],G=[],fr=metal(o.c||'#8f8a80',.38),dk=metal('#3b3d42',.42),ax={},R0=.0255;let zz=0;
  for(const q of[1,-1]){const n=nz3([q*.36,.05,1]),X=nz3(cr([0,1,0],n)),Y=cr(n,X),e=F.eye[q>0?1:0],c=add([e[0]+q*.002,e[1]+.0015,e[2]],n,0);
   let d=.02;for(;d<.07;d+=.001){let m=9;for(let i=0;i<24;i++){const a=i/24*2*PI;m=min(m,F.sd(...add(add(add(c,X,cos(a)*R0),Y,sin(a)*R0),n,d)))}if(m>.006)break}const p=add(c,n,d);ax[q]=[p,n,X,Y];
   T.push(...cup(p,n,R0,.012,fr,hard('#07120c',.05),dk));
   // the pad follows the face from the cup's back edge down to the skin
   const U=64,J=6,P=[];for(let j=0;j<=J;j++)P.push([...Array(U+1)].map((_,i)=>{const a=i/U*2*PI,b=add(add(p,X,cos(a)*(R0+.0005+.0045*sin(j/J*PI*.55))),Y,sin(a)*(R0+.0005+.0045*sin(j/J*PI*.55)));let t=0;for(;t<.06;t+=.001)if(F.sd(...add(b,n,-t))<.0030)break;return add(b,n,-t*j/J)}));
   const lc=H('#2a1a12');T.pad=[...(T.pad||[]),sheet(P,(j,i)=>{const g=.8+.5*vn(P[j][i][0]*150,P[j][i][1]*150,P[j][i][2]*150);return[...lc.map(v=>v*g),.784,3,0]},{th:.004,mid:p})]}
  // nose bridge: a short bar on two hinges
  {const a=add(ax[1][0],ax[1][2],-R0-.0015),b=add(ax[-1][0],ax[-1][2],R0+.0015),m=mix3(a,b,.5);let k=0;while(F.sd(m[0],m[1],m[2]+k)<.006&&k<.04)k+=.001;T.push(...tube(crv([a,[mix(a[0],m[0],.6),m[1]+.002,m[2]+k*.9],[m[0],m[1]+.003,m[2]+k],[mix(b[0],m[0],.6),m[1]+.002,m[2]+k*.9],b],24),.0030,10,dk))}
  // strap
  const A=add(ax[1][0],ax[1][2],R0+.004),B=add(ax[-1][0],ax[-1][2],-R0-.004),N=84,Q=[],ta=atan2(A[0],A[2]+.1),tb=atan2(B[0],B[2]+.1)+2*PI;for(let i=0;i<=N;i++){const t=i/N,a=mix(ta,tb,t),y=mix(A[1],-.012,sin(t*PI)*.9);Q.push(F.hit([0,y,-.1],[sin(a),0,cos(a)],.0046,.28))}
  for(let k=0;k<8;k++)for(let i=1;i<N;i++)Q[i]=Q[i].map((v,j)=>(Q[i-1][j]+v*2+Q[i+1][j])/4);Q[0]=A;Q[N]=B;const M=Q.map((p,i)=>i<2?nz3(add(ax[1][1],ax[1][2],1.2)):i>N-2?nz3(add(ax[-1][1],ax[-1][2],-1.2)):F.gr(...p,.016));for(let k=0;k<6;k++)for(let i=1;i<N;i++)M[i]=nz3(M[i].map((v,j)=>M[i-1][j]+v*2+M[i+1][j]));T.push(...sweep(Q,M,band(.0185,.0026,.0008),LTH));
  for(const i of[7,N-7]){const p=add(Q[i],M[i],.0028),t=nz3(sub(Q[i+1],Q[i-1])),x=nz3(cr(M[i],t)),q=(a,b)=>add(add(p,x,a),t,b);T.push(...tube([q(-.0112,-.006),q(0,-.006),q(.0112,-.006),q(.0114,0),q(.0112,.006),q(0,.006),q(-.0112,.006),q(-.0114,0),q(-.0112,-.006),q(0,-.006)],.0014,10,fr))}
  return[poly(T,HEAD,lf,1),...T.pad]},
 /* googly eyes: two loose-pupilled plastic domes. The pupils are drawn and swung about by the skin shader (code 7) */
 googly:(F,o)=>{const L=[];for(const[q,r]of[[1,.0315],[-1,.0285]]){const e=F.eye[q>0?1:0],n=nz3([q*.30,.10,1]),X=nz3(cr([0,1,0],n)),Y=cr(n,X);let d=.0;for(;d<.07;d+=.001){let m=9;for(let i=0;i<24;i++)for(const k of[1,.6]){const a=i/24*2*PI;m=min(m,F.sd(...add(add(add(e,X,cos(a)*r*k),Y,sin(a)*r*k),n,d)))}if(m>.001)break}d-=GOOG[o.set]||0;const c=add([e[0]+q*.003,e[1]+.004,e[2]],n,d),v=[],ix=[],U=56,J=20,wh=H('#f4f2ec');
   for(let j=0;j<=J;j++){const b=j/J,rr=j<3?r*(1-.06*pow(1-j/2,2)*(j<2?1:0)):r*cos((j-2)/(J-2)*PI/2),h=j<3?mix(-.010,.0045,j/2):.0045+r*.50*sin((j-2)/(J-2)*PI/2);for(let i=0;i<=U;i++){const a=i/U*2*PI,p=add(add(add(c,X,cos(a)*rr),Y,sin(a)*rr),n,h),k=j<3?[0,1]:[cos((j-2)/(J-2)*PI/2),sin((j-2)/(J-2)*PI/2)*2],m=nz3(add(add(X.map(w=>w*cos(a)*k[0]),Y,sin(a)*k[0]),n,j<3?.15:k[1]));v.push(...p,...m,...wh,0,7,0,1)}}
   for(let j=0;j<J;j++)for(let i=0;i<U;i++){const a=j*(U+1)+i;ix.push(a,a+1,a+U+2,a,a+U+2,a+U+1)}
   const M=pack(v,ix,HEAD,lf),f=new Float32Array(M.v);for(let k=0,j=0;j<=J;j++)for(let i=0;i<=U;i++,k++){const a=i/U*2*PI,rr=j<3?1.02:cos((j-2)/(J-2)*PI/2);f[k*18+12]=cos(a)*rr+(q>0?10:20);f[k*18+13]=sin(a)*rr;f[k*18+14]=0}
   L.push(M)}return L},
 /* half a skull: a cracked bone faceplate over brow, sockets and muzzle, the jaw left free to scream */
 skull:(F,o)=>{const[,ny,nzz]=F.nose,bone=H(o.c||'#d8ceb4'),dirt=H('#2a1d12'),E=F.eye,L=[],W=SKULL[F.k],
   // cut like a real skull seen from the side: along the lip, up under the cheek, back along the cheekbone to a point, in behind the socket and round over the brow
   OL=W&&(Q=>{const n=Q.length,o=[];for(let i=0;i<n;i++){const s=crv([Q[(i+n-1)%n],Q[i],Q[(i+1)%n],Q[(i+2)%n]],15);o.push(...s.slice(5,10))}return o})(W.line),
   line=(z,y)=>{let d=9,c=-1;for(let i=0,n=OL.length;i<n;i++){const a=OL[i],b=OL[(i+1)%n],ez=b[0]-a[0],ey=b[1]-a[1],wz=z-a[0],wy=y-a[1],t=cl((wz*ez+wy*ey)/(ez*ez+ey*ey));d=min(d,hypot(wz-ez*t,wy-ey*t));if(a[1]>y!==b[1]>y&&z<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])c=-c}return d*-c},
   edge=W?(x,y,z)=>{const e=sx(line(z,y),y-W.top+W.arch*x*x,.012);return W.side?sx(e,abs(x)-W.side,.012):e}:(x,y,z)=>{const X=abs(x);// lower edge: along the lip, up across the cheekbone, over the brow
     const lo=ny-.012+.30*max(0,.03-z)*ss(.0,.05,X)*.0-.0,back=-.052+.35*max(0,y-.02)-.25*max(0,-.03-y),top=.082-1.6*X*X;return max(max(lo-y,back-z),y-top)},
   sock=(x,y,z)=>{let b=9;for(const q of[0,1]){const e=E[q],s=q?1:-1,u=(x-e[0])*s,v=y-e[1],a=.30,c=cos(a),n=sin(a),U=u*c+v*n,V=-u*n+v*c;b=min(b,hypot((U-.002)/.0265,V/.0195)-1)}return b},
   f=(x,y,z)=>{const s=F.sd(x,y,z);if(s>.045||z<-.10)return max(.02,s-.02);const X=abs(x),k=sock(x,y,z),np=W?.nose?hypot(x/W.nose[0],(y-ny-W.nose[3])/W.nose[1],(z-nzz)/W.nose[2])-1:hypot((x-0)/.0245,(y-ny-.001)/.0205,(z-nzz)/.032)-1;
     let h=.0082;h+=.0062*Math.exp(-pow((k-.22)/.20,2));h+=.0058*Math.exp(-pow((y+.030+.10*(X-.05))/.012,2))*ss(.045,.062,X);h+=.0052*Math.exp(-X*X/.00016)*ss(-.02,.02,y)*ss(.09,.05,y);h-=.0032*Math.exp(-X*X/.0000035)*(z>.0?1:.7);h+=.0022*(vn(x*70,y*70,z*70)-.5)*2;
     // hollows at the temples and beside the nose
     h-=.0036*Math.exp(-(pow((X-.030)/.010,2)+pow((y+.034)/.014,2)))*(z>.0?1:0);
     // cheekbone standing out over a hollow cheek, a heavy brow, and an edge that thins out to nothing
     if(W){const e=edge(x,y,z),m=W.k,x_=X/m,t=ss(.05,-.02,z/m),yc=mix(-.052*m,W.arch_,t);h+=.0075*m*Math.exp(-pow((y-yc)/(.0095*m),2))*ss(.050,.075,x_)*ss(.10,.05,z/m);h-=.0045*m*Math.exp(-pow((y-yc+.026*m)/(.013*m),2))*ss(.050,.070,x_);h+=.0060*m*Math.exp(-pow((y-.036*m-.12*(.06*m-X))/(.010*m),2))*ss(.012,.035,x_)*ss(.105,.085,x_);h=mix(.0042,max(h,.0046),ss(0,-.011*m,e)*(W.thin?ss(0,-W.thin,y-W.top+W.arch*x*x):1))}
     const cr1=ridge(x*26+3,y*26,z*26+1);h-=.0050*ss(.93,.995,cr1)*ss(.35,.7,vn(x*12,y*12,z*12+4));
     let q=max(s-h,-(s-.0022));q=max(q,edge(x,y,z)-.0016*(vn(x*160,y*160,z*160)-.5));q=sx(q,-k*.021,.004);q=sx(q,-np*.020,.003);return q*.85},
   lit=(x,y,z)=>{const s=F.sd(x,y,z),k=sock(x,y,z),c1=ss(.90,.99,ridge(x*26+3,y*26,z*26+1))*ss(.35,.7,vn(x*12,y*12,z*12+4)),g=.80+.35*vn(x*45,y*45,z*45)+.12*(vn(x*260,y*260,z*260)-.5),d=cl(c1*.95+.75*ss(.16,.0,k)+.55*ss(.0062,.0035,s)+.35*ss(.62,.85,vn(x*30+7,y*30,z*30)));return[...bone.map((v,i)=>mix(v*g,dirt[i]*g,d)),0,1.62,0]};
  L.push(net(W?W.box:[-.115,ny-.03,-.10,.115,.095,.115],.0017,f,lit,HEAD,{local:lf,occ:(x,y,z)=>min(f(x,y,z),F.sd(x,y,z))}));
  // teeth along the lip: a pair of long canines, then smaller ones running back
  const T=[],tk=hard('#e2d8bd',.42),tr_=hard('#8a7450',.6);for(const q of[1,-1])for(const[x,z,l,w]of[[.0075,nzz-.004,.009,.0028],[.0175,nzz-.010,.024,.0048],[.0270,nzz-.022,.011,.0036],[.0335,nzz-.034,.013,.0040],[.0400,nzz-.047,.012,.0040],[.0465,nzz-.060,.010,.0038]].map(t=>W?.teeth?[t[0]+W.teeth[0],t[1]+W.teeth[1]-t[0]*.55,t[2]*1.35,t[3]*1.35]:t)){const p=F.hit([0,ny-(W?.teeth?W.teeth[2]:.010),z-.02],[q*x,0,.02+(z>nzz-.012?.01:0)],W?.0030:.0058,.2);const n=[8,6,4,2,0];T.push(...tube(crv([add(p,[0,.004,0]),p,add(p,[q*.0004,-l*.55,.0015]),add(p,[-q*.0010,-l,-.0010])],12),u=>w*pow(max(0,1-u*u*.97),.75)+.0002,12,u=>u<.3?tr_:tk))}
  L.push(poly(T,HEAD,lf,1));
  // leather thongs tie it on behind the head
  const S_=[];for(const[y0,a0]of W?W.ties:[[.048,.95],[-.028,.95]]){const N=70,Q=[];for(let i=0;i<=N;i++){const a1=W?.tuck||a0,a=a1+i/N*(2*PI-a1-a0);Q.push(F.hit([0,mix(y0,y0*.4-.006,sin(i/N*PI)),-.1],[sin(a),0,cos(a)],W?.0036+.0046*ss(7,2,min(i,N-i)):.0036,.28))}for(let k=0;k<7;k++)for(let i=1;i<N;i++)Q[i]=Q[i].map((v,j)=>(Q[i-1][j]+v*2+Q[i+1][j])/4);const M=Q.map(p=>F.gr(...p,.014));for(let k=0;k<4;k++)for(let i=1;i<N;i++)M[i]=nz3(M[i].map((v,j)=>M[i-1][j]+v*2+M[i+1][j]));S_.push(...sweep(Q,M,band(.0085,.0024,.0007),LTH));for(const i of W?.tuck?[N-1]:[1,N-1])S_.push(...move(rivet(.0040,DRK),add(Q[i],M[i],.0030),M[i]))}
  L.push(poly(S_,HEAD,lf,1));return L},
 /* a ring through the nose and studs over the brow */
 pierce:(F,o)=>{const k=metal(o.c||'#c3c6cc',.2),T=[],[,ny,nzz]=F.nose,c=[0,ny-.0125,nzz-.001],r=.0098,P=[];let z=c[2];while(F.sd(0,ny-.012,z)>-.001&&z>.02)z-=.001;c[2]=z+.0035;for(let i=0;i<=30;i++){const a=-PI/2+.42+i/30*(2*PI-.84);P.push([cos(a)*r*.98,c[1]-.0035+sin(a)*r,c[2]+.0015-.0035*sin(a)])}T.push(...tube(P,.00165,12,k));const ball=r=>lath([[0,-r],[r*.5,-r*.866],[r*.866,-r*.5],[r,0],[r*.866,r*.5],[r*.5,r*.866],[0,r]],16,k);for(const p of[P[0],P[30]])T.push(...move(ball(.0030),p,[0,1,0]));
  // over the left eye, or the right one where a long lock covers the left
  const sd=F.k==='cat_punk'?-1:1,e=F.eye[sd>0?1:0];for(const[x,y]of[[.012*sd,.022],[.022*sd,.0195]]){for(const dy of[.0055,-.0055]){const p=F.hit([e[0]*.4,e[1]+y+dy,-.08],[e[0]*.6+x,0,.09],.0026,.2);T.push(...move(ball(.0029),p,[0,1,0]))}}return[poly(T,HEAD,lf,1)]},
 /* rings through the rim of the ear */
 rings:(F,o)=>{const k=metal(o.c||'#b9bcc2',.22),L=[];for(const q of[1,-1]){const T=[],ys=q>0?[.42,.56,.7]:[F.low?.[4]??.5];let ty=F.low?F.low[1]:0;if(!ty)for(let y=.08;y<.25;y+=.002)for(let x=.03;x<.14;x+=.004)for(let z=-.13;z<-.03;z+=.004)if(F.sd(x*q,y,z)<0)ty=max(ty,y);
   const by=F.low?F.low[0]:.085,edge=y=>{let b=null;for(let z=F.low?.[2]??-.14;z<(F.low?.[2]!=null?-.12:-.02);z+=.002)for(let x=F.low?.[3]??.17;x>.03;x-=.001)if(F.sd(x*q,y,z)<0){if(!b||x>b[0])b=[x,y,z];break}return b&&[b[0]*q,b[1],b[2]]};
   ys.forEach((t,i)=>{const y=mix(by,ty,t),e=edge(y),e1=edge(y+.008),e0=edge(y-.008);if(!e||!e1||!e0)return;const tg=nz3(sub(e1,e0)),r=.0132-.0016*i,o_=nz3(cr(tg,F.gr(...add(e,[-q*.006,0,0]),.006)).map(v=>v)),out=o_[0]*q>0?o_:o_.map(v=>-v),c=add(e,out,-.0005),z=cr(tg,out),pts=[];for(let j=0;j<=40;j++){const a=j/40*2*PI;pts.push(add(add(c,out,cos(a)*r),z,sin(a)*r))}T.push(...tube([...pts,pts[1]],.0019,12,k),...move(lath([[0,-.0037],[.0022,-.003],[.0035,-.0011],[.0035,.0011],[.0022,.003],[0,.0037]],14,k),add(c,out,r),tg))});if(T.length)L.push(poly(T,()=>[[q>0?JT.earL:JT.earR,1]],lf,1))}return L}};
/* spiked shoulder pads: three overlapping leather plates edged in steel. The cap rides the shoulder, the lower plates follow the arm */
const PADS=(k,o)=>glue(HEADFIT[k].sh.map(S_=>{const F=field(S_),L=[],lth=H(o.c||'#1f1917'),C=[-.02,-.035,-.008],q=S_.q,[Js,Ja]=q>0?[JT.shL,JT.armL]:[JT.shR,JT.armR],NA=48,NB=36,a0=-.75,a1=2.35,b1=1.15,dir=(a,b)=>[cos(b)*sin(a),cos(b)*cos(a),sin(b)],G=[];
 // the jacket's shoulder with its folds ironed out
 for(let i=0;i<=NA;i++)G.push([...Array(NB+1)].map((_,j)=>{const d=dir(mix(a0,a1,i/NA),mix(-b1,b1,j/NB));for(let t=.02;t<.24;t+=.002)if(F.sd(...add(C,d,t))>.0055){let ok=1;for(let u=.008;u<.05;u+=.008)if(F.sd(...add(C,d,t+u))<.004)ok=0;if(ok)return t}return.12}));
 const R0=G.map(r=>r.slice());for(let k=0;k<14;k++){const P=G.map(r=>r.slice());for(let i=0;i<=NA;i++)for(let j=0;j<=NB;j++){const e=(a,b)=>P[cl(a,0,NA)][cl(b,0,NB)];G[i][j]=max((e(i-1,j)+e(i+1,j)+e(i,j-1)+e(i,j+1)+2*P[i][j])/6,mix(R0[i][j]-.002,0,k>10?.03:0))}}
 const rad=(a,b)=>{const u=cl((a-a0)/(a1-a0))*NA*.9999,v=cl((b+b1)/(2*b1))*NB*.9999,i=floor(u),j=floor(v);return mix(mix(G[i][j],G[i][j+1],v-j),mix(G[i+1][j],G[i+1][j+1],v-j),u-i)};
 const plate=(A,B,wa,wb,lift,bulge,wt)=>{const wf=()=>[[Js,1-wt],[Ja,wt]],U=44,V=56,at=(s,t,d=0)=>{const a=mix(A,B,(s+1)/2),b=t*mix(wa,wb,(s+1)/2)*(1-.10*pow(abs(s),5)),w=dir(a,b),r=rad(a,b)+lift+bulge*(1-s*s)*(1-.5*t*t)+.004*(s+1)/2+d;return add(C,w,r)},nr=(s,t)=>{const e=.03,n=nz3(cr(sub(at(s+e,t),at(s-e,t)),sub(at(s,t+e),at(s,t-e))));return dot(n,sub(at(s,t),C))<0?n.map(v=>-v):n};
   // corners rounded by squeezing the square into a squircle
   const sq=(s,t)=>{const m=max(abs(s),abs(t)),r=pow(pow(abs(s),7)+pow(abs(t),7),1/7)||1;return[s*m/r,t*m/r]},P=[...Array(U+1)].map((_,i)=>[...Array(V+1)].map((_,j)=>at(...sq(i/U*2-1,j/V*2-1)))),
   col=(i,j)=>{const p=P[i][j],e=min(i/U,1-i/U,j/V*1.4,(1-j/V)*1.4),g=.72+.55*vn(p[0]*60,p[1]*60,p[2]*60)+.35*(vn(p[0]*210,p[1]*210,p[2]*210)-.5),sc=ss(.62,.8,vn(p[0]*35+8,p[1]*150,p[2]*35));return[...lth.map((v,k)=>v*g*(1+.9*sc)*(e<.09?.75:1)),.784,3,0]},T=[],edge=[];
   L.push(sheet(P,col,{th:.0036,mid:C,wf}));for(let i=0;i<=160;i++){const a=i/160*2*PI,c=cos(a),s=sin(a),m=max(abs(c),abs(s));edge.push(at(...sq(c/m,s/m)))}T.push(...tube([...edge,edge[1]],.0027,10,STL));
   const put=(s,t,M,d=.0016)=>T.push(...move(M,add(at(s,t),nr(s,t),d),nr(s,t)));return{put,T,done:()=>L.push(poly(T,wf,lf,1))}};
 // bottom plate first, each tucked under the one above
 const p3=plate(1.16,1.74,.60,.50,.0025,.002,.92),p2=plate(.72,1.30,.74,.66,.0065,.003,.72),p1=plate(-.15,.88,.66,.86,.0105,.007,.42),big=(r,l)=>cone(r,l,STL);
 for(const t of[-.68,-.23,.23,.68]){p3.put(.35,t,big(.0062,.021));p2.put(.42,t,big(.0068,.025))}
 for(const[s,t,r,l]of[[.02,0,.0115,.062],[.05,-.5,.0098,.046],[.05,.5,.0098,.046],[-.52,-.26,.0085,.034],[-.52,.26,.0085,.034],[.58,-.27,.0088,.036],[.58,.27,.0088,.036]])p1.put(s,t,big(r,l));
 for(const t of[-.8,-.5,-.2,.2,.5,.8])p1.put(-.84,t,rivet(.0028,STL));for(const s of[-.5,-.15,.2,.55,.84])for(const t of[-.87,.87])p1.put(s,t,rivet(.0028,STL));for(const p of[p2,p3])for(const t of[-.86,.86])for(const s of[0,.6])p.put(s,t,rivet(.0025,STL));
 for(const p of[p1,p2,p3])p.done();
 const M=glue(L),f=new Float32Array(M.v);for(let i=0;i<f.length;i+=18){f[i]=f[i]*q+S_.o[0];f[i+1]+=S_.o[1];f[i+2]+=S_.o[2];f[i+3]*=q}if(q<0)for(let i=0;i<M.i.length;i+=3){const t=M.i[i];M.i[i]=M.i[i+1];M.i[i+1]=t}return M}));
/* ----- gear for the body: each measured part (HEADFIT hd hand, fa forearm, ft foot, bd neck and trunk) has its own frame, the right side mirrored onto the left ----- */
const place=(M,S_)=>{const f=new Float32Array(M.v),{o,q,R:A,s:zm=1}=S_;if(zm!==1)for(let i=0;i<f.length;i+=18)for(let c=0;c<3;c++)f[i+c]*=zm;for(let i=0;i<f.length;i+=18)for(const k of[0,3]){const x=f[i+k],y=f[i+k+1],z=f[i+k+2],c=k?0:1;f[i+k]=(A[0][0]*x+A[0][1]*y+A[0][2]*z)*q+o[0]*c;f[i+k+1]=A[1][0]*x+A[1][1]*y+A[1][2]*z+o[1]*c;f[i+k+2]=A[2][0]*x+A[2][1]*y+A[2][2]*z+o[2]*c}
  if(q<0)for(let i=0;i<M.i.length;i+=3){const t=M.i[i];M.i[i]=M.i[i+1];M.i[i+1]=t}return M},
 both=(k,g,fn)=>glue(HEADFIT[k][g].map((S_,i)=>place(glue(fn(field(S_),S_,i).filter(Boolean)),S_))),
 // how far the part reaches from an axis, by angle and height, folds ironed out. c(y) = the axis
 girth=(F,c,y0,y1,NY,d,o={})=>{const NA=96,G=[],far=o.far||.2;for(let j=0;j<=NY;j++){const y=mix(y0,y1,j/NY),[cx,cz]=c(y);G.push([...Array(NA)].map((_,i)=>{const a=i/NA*2*PI,s=sin(a),k=cos(a);if(o.inner){let t=.03;while(F.sd(cx+s*t,y,cz+k*t)>-.001&&t<o.inner)t+=.001;const e=t+.024;while(F.sd(cx+s*t,y,cz+k*t)<d&&t<e)t+=.001;return t}for(let t=far;t>.01;t-=.0015)if(F.sd(cx+s*t,y,cz+k*t)<d)return t+.0007;return .012}))}
  // cloth and leather span hollows: raise anything below the line between its neighbours, then smooth
  for(let p=0;p<(o.span??3);p++)for(const g of G){const q=g.slice();for(let i=0;i<NA;i++){let m=q[i];for(let u=1;u<11;u++){const A=q[(i-u+NA)%NA],B=q[(i+u)%NA],h=2*A*B/(A+B)*cos(u/NA*2*PI);if(h>m)m=h}g[i]=mix(q[i],m,o.hull??.8)}}
  for(let p=0;p<(o.soft??6);p++){const Q=G.map(g=>g.slice());for(let j=0;j<=NY;j++)for(let i=0;i<NA;i++){const e=(a,b)=>Q[cl(a,0,NY)][(b+NA)%NA];const m=(e(j-1,i)+e(j+1,i)+e(j,i-1)+e(j,i+1)+2*Q[j][i])/6;G[j][i]=max(m,Q[j][i]-.0006)}}
  const r=(a,y)=>{const u=((a/(2*PI))%1+1)%1*NA,v=cl((y-y0)/(y1-y0))*NY*.99999,i=floor(u)%NA,j=floor(v),f=u-floor(u),k=(i+1)%NA;return mix(mix(G[j][i],G[j][k],f),mix(G[j+1][i],G[j+1][k],f),v-j)},
   at=(a,y,e=0)=>{const[cx,cz]=c(y),R_=r(a,y)+e;return[cx+sin(a)*R_,y,cz+cos(a)*R_]},nr=(a,y)=>{const n=nz3(cr(sub(at(a+.05,y),at(a-.05,y)),sub(at(a,y+.004),at(a,y-.004))));return n[0]*sin(a)+n[2]*cos(a)<0?n.map(v=>-v):n};return{r,at,nr}},
 grain=(p,b,k=1)=>{const g=.70+.55*vn(p[0]*60,p[1]*60,p[2]*60)+.35*(vn(p[0]*210,p[1]*210,p[2]*210)-.5),sc=ss(.64,.82,vn(p[0]*35+8,p[1]*120,p[2]*35));return[...b.map(v=>v*g*(1+.8*sc)*k),.784,3,0]},
 // drop from outside onto the part: the point d above its skin
 onto=(F,p,dir,d=.001,far=.06)=>{for(let t=far;t>-.03;t-=.0008){const q=add(p,dir,t);if(F.sd(...q)<d)return q}return p},
 buckle=(p,n,t,w,l,k=STL)=>{const x=nz3(cr(n,t)),P=[[-w,-l],[0,-l*1.04],[w,-l],[w*1.04,0],[w,l],[0,l*1.04],[-w,l],[-w*1.04,0],[-w,-l],[0,-l*1.04]].map(([a,b])=>add(add(p,x,a),t,b));return[...tube(P,.0015,10,k),...tube([add(add(p,x,-w),n,.0004),add(p,n,.0012),add(add(p,x,w),n,.0004)],.0011,8,k)]},
 // a chain of welded links along a path, every other one on edge
 links=(Q,w,r,k,nrm)=>{const L=[0],T=[];for(let i=1;i<Q.length;i++)L.push(L[i-1]+hypot(...sub(Q[i],Q[i-1])));const pit=w*2.05,n=max(1,Math.round(L[L.length-1]/pit)),at=s=>{let i=1;while(i<L.length-1&&L[i]<s)i++;const t=cl((s-L[i-1])/(L[i]-L[i-1]||1));return mix3(Q[i-1],Q[i],t)};
  for(let i=0;i<n;i++){const s=(i+.5)/n*L[L.length-1],c=at(s),t=nz3(sub(at(s+pit*.4),at(s-pit*.4))),N=nrm(c,s/L[L.length-1]),x=nz3(cr(N,t)),y=nz3(cr(t,x)),e=i%2?add(x.map(v=>v*.62),y,.62):add(x.map(v=>v*.62),y,-.62),a=nz3(e),P=[];for(let j=0;j<=20;j++){const u=j/20*2*PI,cu=cos(u),su_=sin(u);P.push(add(add(c,t,cu*w*.62+Math.sign(cu)*w*.62),a,su_*w*.78))}T.push(...tube([...P,P[1]],r,9,k))}return T};
// the bones a measured part hangs on, blended as its own skin is
const follow=(S_,js)=>{const{h,n:[nx,ny,nz],d}=S_.w,G=d.map(q=>unpack(q,nx*ny*nz)),[lx,ly,lz]=S_.lo;return(x,y,z)=>{const u=cl((x-lx)/h,0,nx-1.001),v=cl((y-ly)/h,0,ny-1.001),w=cl((z-lz)/h,0,nz-1.001),i=floor(u),j=floor(v),k=floor(w),a=u-i,b=v-j,c=w-k,q=G.map(D=>{const g=(r,s,t)=>D[i+r+nx*(j+s+ny*(k+t))]/127;return mix(mix(mix(g(0,0,0),g(1,0,0),a),mix(g(0,1,0),g(1,1,0),a),b),mix(mix(g(0,0,1),g(1,0,1),a),mix(g(0,1,1),g(1,1,1),a),b),c)}),r=1-q.reduce((a,b)=>a+b,0);return[...q.map((v,i)=>[js[i],v]),[js[q.length],max(0,r)]]}};
const HJ=i=>i?[JT.handR,JT.foreR]:[JT.handL,JT.foreL],FJ=i=>i?[JT.footR,JT.shinR]:[JT.footL,JT.shinL];
// where a point sits on a finger: along it (0 knuckle, 1 tip), how far toward its back, how far to its side
const digit=l=>{const n=l.length,B=l.map((p,i)=>{const t=nz3(sub(l[min(n-1,i+1)],l[max(0,i-1)])),d=nz3(add([1,0,0],t,-t[0])),b=cr(t,d);return{t,d,b}});return p=>{let m=9,k=0,q=0;for(let i=0;i<n-1;i++){const a=l[i],d=sub(l[i+1],a),v=sub(p,a),u=dot(v,d)/dot(d,d),c=cl(u,i?0:-3,i<n-2?1:4),e=hypot(...sub(v,d.map(x=>x*c)));if(e<m){m=e;k=i;q=c}}const f=B[q>.5?k+1:k],c=add(l[k],sub(l[k+1],l[k]),q),v=sub(p,c);return{s:(k+q)/(n-1),up:dot(v,f.d),side:dot(v,f.b),r:m,f}}};
const BODY={
 /* full leather gloves with plated fingers and steel talons */
 claws:(k,o)=>both(k,'hd',(F,S_,i)=>{const G=field({...S_,blur:2}),[jh,jf]=HJ(i),wf=follow(S_,[jh,jf]),lth=H(o.c||'#1a1513'),L=[],T=[],st=metal(o.k||'#a9adb4',.27),dk=metal('#4a4d54',.36),lo=S_.lo,hi=lo.map((v,a)=>v+S_.h*(S_.n[a]-1)),y0=-.026,
   skin=(x,y,z)=>{const q=F.sd(x,y,z);return abs(q)>.012?q-.0016:min(G.sd(x,y,z)-.0030,q-.0016)},fg=S_.fg.map(digit),
   // seams between the fingers and across the palm, a rolled cuff
   f=(x,y,z)=>{const q=skin(x,y,z);if(q>.02)return q;return max(q-.0016*Math.exp(-pow((y-y0-.004)/.0026,2))-.0005*sin(y*900)*ss(.05,.02,y)*ss(.0,.012,y),y0-y)};
  L.push(net([...lo,...hi],.0016,f,(x,y,z)=>grain([x,y,z],lth,1),wf,{local:lf,occ:(x,y,z)=>f(x,y,z)}));
  S_.fg.forEach((l,j)=>{const D=fg[j],e=l[11],tp=nz3(sub(l[11],l[8])),dn=[-1,0,0],R_=.0098,Q=crv([l[8],l[10],add(e,tp,.004),add(add(e,tp,.012),dn,.003),add(add(e,tp,.0185),dn,.0085)].map(p=>p.slice(0,3)),30),rr=t=>t<.5?mix(R_,.0088,t*2):.0088*pow(1-(t-.5)*2*.97,.72);
   // the talon caps the fingertip and hooks toward the palm
   const g=(x,y,z)=>{const[d,t]=near_(Q,x,y,z);return max(d-rr(t)-.0008*ss(.16,.08,t)-.0003*sin(t*70)*ss(.45,.3,t),-(t-.02)*.03)},b0=[0,1,2].map(a=>min(...Q.map(v=>v[a]))-.013),b1=[0,1,2].map(a=>max(...Q.map(v=>v[a]))+.013);
   L.push(net([...b0,...b1],.0011,g,(x,y,z)=>{const[,t]=near_(Q,x,y,z);return t<.14?dk:st},wf,{local:lf}));
   // lames over the back of the finger, each tucked under the next
   const lam=(x,y,z)=>{const h=D([x,y,z]),q=F.sd(x,y,z);if(q>.014||h.s<-.35||h.s>.86)return .01;const u=(h.s+.30)/.27,c=u-floor(u),r=.0040+.0022*(1-c);let d=max(abs(q-r)-.0010,(-h.up+.0015)*.8,(abs(h.side)-.0098)*.8);const L_=.27*.055;return max(d,(.0009-min(c,1-c)*L_)*1.1,(h.s-.79)*.05,(-.30-h.s)*.05)};
   const b2=[0,1,2].map(a=>min(...l.map(v=>v[a]))-.024),b3=[0,1,2].map(a=>max(...l.map(v=>v[a]))+.024);L.push(net([...b2,...b3],.0012,lam,()=>st,wf,{local:lf}));
   if(j){const n=nz3([1,-.15,0]),p=onto(F,add(l[0].slice(0,3),[0,-.026,0]),n,.0032);T.push(...move(cone(.0048,.0125,st),p,n))}});
  // a strap round the wrist
  const c=y=>{let a=.05,b=-.08,m=.07,n=-.07;while(F.sd(a,y,0)>0&&a>0)a-=.001;while(F.sd(b,y,0)>0&&b<0)b+=.001;const x=(a+b)/2;while(F.sd(x,y,m)>0&&m>0)m-=.001;while(F.sd(x,y,n)>0&&n<0)n+=.001;return[x,(m+n)/2]},c0=c(.004),W=girth(F,()=>c0,-.016,.020,6,.0036,{far:.075}),P=[],N=[];for(let a=0;a<=96;a++){const t=a/96*2*PI;P.push(W.at(t,.003));N.push(W.nr(t,.003))}T.push(...sweep(P.slice(0,96),N.slice(0,96),band(.017,.0028,.0008),LTH,{loop:1}));
  {const a=PI/2,p=W.at(a,.003,.0036),n=W.nr(a,.003),t=nz3(cr([0,1,0],n));T.push(...buckle(p,n,t,.0105,.0085,st))}for(const a of[.5,1.0,2.2,2.7,3.3,5.6])T.push(...move(rivet(.0026,st),W.at(a,.003,.0028),W.nr(a,.003)));
  L.push(poly(T,wf,lf,1));return L}),
 /* black knit gloves with a skeleton hand laid over them */
 bones:(k,o)=>both(k,'hd',(F,S_,i)=>{const G=field({...S_,blur:2}),[jh,jf]=HJ(i),wf=follow(S_,[jh,jf]),kn=H(o.c||'#15151a'),bn=H(o.k||'#d9d1bd'),L=[],lo=S_.lo,hi=lo.map((v,a)=>v+S_.h*(S_.n[a]-1)),y0=-.028,skin=(x,y,z)=>{const q=F.sd(x,y,z);return abs(q)>.012?q-.0014:min(G.sd(x,y,z)-.0026,q-.0014)},
   f=(x,y,z)=>{const q=skin(x,y,z);if(q>.02)return q;return max(q-.0010*ss(.006,-.002,y)*(.6+.4*sin(atan2(x+.02,z)*46))-.0010*ss(.004,.0,y),y0-y)};
  L.push(net([...lo,...hi],.0016,f,(x,y,z)=>{const g=.65+.35*sin(y*2600)*sin(z*2600)+.35*(vn(x*90,y*90,z*90)-.5);return[...kn.map(v=>v*g),0,3,0]},wf,{local:lf}));
  // bones: a line from the wrist out to every fingertip, cut into lengths with a knuckle at each end
  const paw=S_.s||k==='cat_punk'||k==='rabbit_punk',mid=(y,z)=>{let a=.055,b=-.1;while(G.sd(a,y,z)>0&&a>-.09)a-=.001;while(G.sd(b,y,z)>0&&b<.05)b+=.001;return(a+b)/2},ln=S_.fg.map((l,j)=>{const z0=[-.024,-.014,-.003,.009,.020][j]*.9+.004,y1=j?.024:.018,w=[mid(y1,z0),y1,z0],kb=l[0].slice(0,3),A=[];for(let q=0;q<6;q++)A.push(mix3(w,kb,q/6));return{P:[...A,...l.map(p=>p.slice(0,3))],m:j?1:.55}}),
   DG=ln.map(q=>digit(q.P)),seg=[[0,.30],[.355,.62],[.655,.81],[.835,1.0]],sg0=[[0,paw&&!S_.s?.17:.33/* not out into the web of the thumb */],[.375,.68],[.715,1.0]],
   deep=paw?.055:.034 /* how thick the hand may be over the bones: paws are deeper */,BX=ln.map(q=>[0,1,2].map(a=>[min(...q.P.map(p=>p[a]))-.017,max(...q.P.map(p=>p[a]))+(a||!paw?.017:.055)])),shape=(j,x,y,z)=>{const B=BX[j];if(x<B[0][0]||x>B[0][1]||y<B[1][0]||y>B[1][1]||z<B[2][0]||z>B[2][1])return .02;const h=DG[j]([x,y,z]);if(h.r>(j||!paw||S_.s?deep:.040))return .02;let b=.02;const len=.155;for(const[a,c]of j?seg:sg0){const t=(h.s-a)/(c-a),e=min(t,1-t)*(c-a)*len,w=(c>.99?mix(.0052,.0034,cl(t)):mix(.0030,.0060,pow(abs(t*2-1),2.6)))*(a<.1&&j?1.05:1);const d=max(abs(h.side)-w,-e+.0002);b=min(b,e<.004?hypot(max(0,abs(h.side)-w+.003),max(0,.0032-e))-.003:abs(h.side)-w)}if(b>.003)return b;return max(b,(.25-dot(G.gr(x,y,z,.004),h.f.d))*.01)},
   carp=[[.008,-.017,.0062],[.0065,-.003,.0066],[.008,.011,.0062],[.0165,.018,.0050],[-.005,-.011,.0066],[-.005,.004,.0072]],
   bone=(x,y,z)=>{const q=F.sd(x,y,z),g=skin(x,y,z);if(g>.006||g<-.006)return max(.004,abs(g)-.004);let b=.02;for(let j=0;j<5;j++)b=min(b,shape(j,x,y,z));if(x>mid(y,z)+.004)for(const[a,c,r]of carp)b=min(b,hypot(y-a,(z-c-.003))-r-.0008*sin(atan2(y-a,z-c)*3+c*400));const h=.0019*ss(.0008,-.0035,b)+.0004;return max(g-h,-(g+.0016),b)*.8};
  L.push(net([...lo,...hi],.00135,bone,(x,y,z)=>{const g=.80+.3*vn(x*80,y*80,z*80)+.12*(vn(x*300,y*300,z*300)-.5);return[...bn.map(v=>v*g),0,1.62,0]},wf,{local:lf}));return L}),
 /* wide leather wristbands with three rows of spikes */
 wrist:(k,o)=>both(k,'fa',(F,S_,i)=>{const[jh,jf]=HJ(i),wf=follow(S_,[jh,i?JT.armR:JT.armL,jf]),T=[],c0=ax2(F,-.062),W=girth(F,()=>c0,-.098,-.030,10,.0050),ya=-.093,yb=-.036,U=128,V=12,P=[...Array(V+1)].map((_,j)=>[...Array(U+1)].map((_,q)=>W.at(q/U*2*PI,mix(ya,yb,j/V),.0014*sin(j/V*PI)))),b=H(o.c||'#1b1614');
  const L=[sheet(P,(j,q)=>grain(P[j][q],b,j<1||j>V-1?.7:1),{th:.0034,wf,mid:[c0[0],(ya+yb)/2,c0[1]]})];for(const[y,n,l,r]of[[-.082,16,.017,.0046],[-.0645,16,.023,.0052],[-.047,16,.017,.0046]])for(let q=0;q<n;q++){const a=(q+(y===-.0645?.5:0))/n*2*PI;T.push(...move(cone(r,l,STL),W.at(a,y,.0030),W.nr(a,y)))}
  for(const y of[ya+.002,yb-.002]){const E=[...Array(65)].map((_,q)=>W.at(q/64*2*PI,y,.0024));T.push(...tube([...E,E[1]],.0011,6,metal('#56585f',.4)))}L.push(poly(T,wf,lf,1));return L}),
 /* forearm guards: a shaped leather plate edged in steel, studs down the back, three straps underneath */
 gaunt:(k,o)=>both(k,'fa',(F,S_,i)=>{const[jh,jf]=HJ(i),wf=follow(S_,[jh,i?JT.armR:JT.armL,jf]),T=[],y0=-.168,y1=-.022,ca=ax2(F,-.15),cb=ax2(F,-.04),c=y=>{const t=(y+.15)/.11;return[mix(ca[0],cb[0],t),mix(ca[1],cb[1],t)]},W=girth(F,c,y0-.01,y1+.01,24,.0050),b=H(o.c||'#231714'),U=96,V=48,lm=1.95,
   // the plate is a rounded shield: it flares and points toward the elbow
   ed=y=>{const t=cl((y-y0)/(y1-y0));return lm*(1-.10*sin(t*PI))},pt=(u,v)=>{const m=max(abs(u),abs(v)),r=pow(pow(abs(u),9)+pow(abs(v),9),1/9)||1,U_=u*m/r,V_=v*m/r;let y=mix(y0,y1,(V_+1)/2)-.018*(V_<0?-V_:0)*pow(1-abs(U_),1.5);y=max(y,y0-.012);const t=(V_+1)/2;return[PI/2+U_*ed(y),y,.002+.008*pow(1-t,3)+.003*pow(cl(1-abs(U_)*1.6),2)]},P=[...Array(V+1)].map((_,j)=>[...Array(U+1)].map((_,q)=>W.at(...pt(q/U*2-1,j/V*2-1))));
  const L=[sheet(P,(j,q)=>{const e=min(j/V,1-j/V,q/U*1.6,(1-q/U)*1.6);return grain(P[j][q],b,e<.05?.65:1)},{th:.0040,wf,mid:[c(-.09)[0],-.09,c(-.09)[1]]})],put=(u,v,M,d=.0018)=>{const[a,y,e]=pt(u,v);T.push(...move(M,W.at(a,y,e+d),W.nr(a,y)))};
  const E=[];for(let q=0;q<=200;q++){const a=q/200*2*PI,x=cos(a),z=sin(a),m=max(abs(x),abs(z));E.push(W.at(...pt(x/m,z/m)))}T.push(...tube([...E,E[1]],.0023,10,STL));
  for(let q=0;q<5;q++){const v=-.70+q*.36;put(0,v,cone(.0078-.0008*q,.030-.003*q,STL));for(const u of[-.26,.26])put(u,v+.16>.86?.8:v+.16,cone(.0050,.0125,STL));for(const u of[-.50,.50])put(u,v,rivet(.0040,STL))}
  for(const u of[-.80,.80])for(let q=0;q<9;q++)put(u,-.84+q*.21,rivet(.0025,STL));
  for(const y of[-.142,-.094,-.046]){const A=[],N=[];for(let q=0;q<=60;q++){const a=PI/2+ed(y)*.94+q/60*(2*PI-2*ed(y)*.94);A.push(W.at(a,y,.0004));N.push(W.nr(a,y))}T.push(...sweep(A,N,band(.0145,.0026,.0008),LTH));const p=W.at(PI*1.5,y,.0034),n=W.nr(PI*1.5,y);T.push(...buckle(p,n,nz3(cr([0,1,0],n)),.0092,.0078,STL))}
  L.push(poly(T,wf,lf,1));return L}),
 /* boots. o.v stomp: a slab sole, five buckles, spikes; engineer: steel toe, harness strap and ring */
 boots:(k,o)=>both(k,'ft',(F,S_,i)=>{const st=o.v==='stomp',G=field({...S_,blur:3}),[jt,js]=FJ(i),wf=follow(S_,[jt,js]),b=H(o.c||'#191514'),L=[],T=[],Y=S_.sole,top=st?.235:.175,sh=st?.052:.030,lo=S_.lo,hi=lo.map((v,a)=>v+S_.h*(S_.n[a]-1)),
   foot=(x,z)=>G.sd(x,Y+.030,z)-(st?.0135:.0105),z1=(()=>{let z=.27;while(foot(0,z)>0)z-=.002;return z})(),z0=(()=>{let z=-.15;while(foot(0,z)>0)z+=.002;return z})(),up=(x,y,z)=>{const q=F.sd(x,y,z);return q>.03||q<-.012?q-.0095:min(G.sd(x,y,z)-.0095,q-.0015)},cut=(y,z)=>y-top-.10*(z<0?-z*.6:z*.35)*1,
   f=(x,y,z)=>{const q=up(x,y,z);if(q>.025)return q;let h=0;
     // folds where the ankle bends, a rolled top edge, seams
     h+=.0016*sin(y*190+vn(x*18,y*8,z*18)*5)*ss(.0,.03,y)*ss(.12,.07,y)*ss(-.02,.05,z+.02);h+=.0030*Math.exp(-pow((cut(y,z)+.004)/.0035,2));h-=.0010*Math.exp(-pow((abs(x)-.0)/.0012,2))*(z<0?1:0);if(!st)h+=.0024*ss(z1-.066,z1-.071,z)*ss(z1-.10,z1-.075,z)*ss(Y+.10,Y+.07,y);return max(q-h,cut(y,z),Y+sh*.55-y)*.9};
  L.push(net([lo[0],Y,lo[2],hi[0],min(hi[1],top+.03),hi[2]],.0032,f,(x,y,z)=>{const e=ss(Y+sh+.012,Y+sh,y);return grain([x*.7,y*.7,z*.7],b,1-.35*e)},wf,{local:lf,occ:(x,y,z)=>min(f(x,y,z),foot(x,z)>0||y>Y+sh?9:Y+sh-y<0?9:9)}));
  // the sole: tread cut into its edge, a stitched welt, an arch under the instep
  const sole=(x,y,z)=>{const p=foot(x,z);if(p>.02)return p;const h=y-Y,sl=.0024*pow(abs(sin(z*(st?150:210)+(abs(x)>.0?0:0))),6)*ss(sh*.62,sh*.5,h)*ss(.004,.007,h),wt=.0028*ss(sh-.0085,sh-.0075,h)-(st?.0022*Math.exp(-pow((h-sh*.70)/.0018,2)):0);let q=max(p-wt+sl-.0008,h-sh,-h+.0004);return max(q,-(hypot((z-(z0+.088))/.0035,h/(sh*.42))-1)*.003)},
   rb=H('#0f0e0e');L.push(net([lo[0],Y-.004,lo[2],hi[0],Y+sh+.006,hi[2]],.0024,sole,(x,y,z)=>{const h=y-Y,g=.8+.5*vn(x*70,y*70,z*70);return h>sh-.0085?[...H(st?'#2a211c':'#3a2a1d').map(v=>v*g),.784,3,0]:[...rb.map(v=>v*g*(h<.01?1.5:1)),0,1.78,0]},wf,{local:lf}));
  // points round the sole's edge
  const rim=(a,y,d=0)=>{const c=[0,(z0+z1)/2],dx=sin(a),dz=cos(a);let t=.19;while(t>.02&&foot(dx*t,c[1]+dz*t)>d)t-=.0006;return[dx*t,y,c[1]+dz*t]},rn=a=>{const t=sub(rim(a+.04,0),rim(a-.04,0)),n=nz3([-t[2],0,t[0]]);return n[0]*sin(a)+n[2]*cos(a)<0?n.map(v=>-v):n};
  // evenly spaced along the edge, not by angle
  const ring=(()=>{const P=[...Array(721)].map((_,i)=>rim(i/720*2*PI,0)),L_=[0];for(let i=1;i<=720;i++)L_.push(L_[i-1]+hypot(...sub(P[i],P[i-1])));return(n,g)=>{let i=0;for(let q=0;q<n;q++){const s=q/n*L_[720];while(L_[i]<s)i++;g(i/720*2*PI,q)}}})();
  const thr=[...H('#9a8a68'),0,3,0];ring(st?84:96,a=>{const p=rim(a,Y+sh+.0006,-.0022),q=rim(a+.022,Y+sh+.0006,-.0022);T.push(...tube([p,add(mix3(p,q,.5),[0,.0009,0]),q],.0006,5,thr))});
  // straps lie across the boot on planes tipped to follow the leg
  const strap=(p0,nrm,w,n=88)=>{const e=nz3(cr(nrm,[1,0,0])),x=[1,0,0],P=[],c=p0;for(let q=0;q<n;q++){const a=q/n*2*PI,d=add(x.map(v=>v*sin(a)),e,cos(a)*(e[2]<0?-1:1));let t=.19;while(t>.01&&up(...add(c,d,t))>.0004)t-=.0008;P.push([d,t,add(c,d,t)])}for(let k=0;k<5;k++){const R_=P.map(p=>p[1]);P.forEach((p,q)=>{p[1]=max(R_[q],(R_[(q+n-1)%n]+R_[(q+1)%n]+2*R_[q])/4,(R_[(q+n-5)%n]+R_[(q+5)%n])/2*.965);p[2]=add(c,p[0],p[1])})}
    const Q=P.map(p=>p[2]),N=P.map((p,q)=>{const t=nz3(sub(Q[(q+1)%n],Q[(q+n-1)%n])),m=nz3(cr(t,nrm));return dot(m,p[0])<0?m.map(v=>-v):m});return{Q,N,n,at:a=>{const q=Math.round(((a/(2*PI))%1+1)%1*n)%n;return[Q[q],N[q],nz3(sub(Q[(q+1)%n],Q[(q+n-1)%n]))]}}},
   lay=(S,w,kk=LTH)=>T.push(...sweep(S.Q,S.N,band(w,.0032,.0009),kk,{loop:1}));
  if(st){for(let q=0;q<5;q++){const y=-.030+q*.052,tip=mix(.62,.0,cl(q/2.2)),zc=mix(.045,.0,cl(q/2)),S1=strap([0,y,zc],nz3([0,1,-tip]),.0,96);lay(S1,.0175);const[p,n,t]=S1.at(PI*.36);T.push(...buckle(add(p,n,.0040),n,t,.0118,.0105,STL));for(const a of[.62,.80,.98,1.34,1.52,1.72,-.36,-.6,-.9,-1.2,-1.5])if(abs(a-PI*.36)>.22){const[u,m]=S1.at(a);T.push(...move(q%2?cone(.0034,.0072,STL):rivet(.0030,STL),add(u,m,.0030),m))}}
   // spikes round the toe and heel, set in the slab
   ring(44,a=>{const p=rim(a,Y+sh*.70,-.001),u=cos(a);if(abs(u)>.72)T.push(...move(cone(.0052,u>0?.016:.013,STL),p,rn(a)))})}
  else{// steel toe cap sitting over the leather
   const cap_=(x,y,z)=>{const q=G.sd(x,y,z)-.0100;if(q>.012)return q;const e=z-(z1-.064)-.020*(1-pow(cl(abs(x)/.05),2))*-1*0-ss(Y+.03,Y+.09,y)*.012;return max(q-.0034-.0012*Math.exp(-pow((e-.004)/.0028,2)),-(q+.0014),-e,Y+sh-.001-y)};L.push(net([lo[0],Y+sh-.006,z1-.075,hi[0],Y+.13,z1+.012],.0020,cap_,(x,y,z)=>metal('#a3a6ab',.30),wf,{local:lf}));
   const S1=strap([0,-.012,.030],nz3([0,1,-.52]),0,96),S2=strap([0,.135,0],nz3([0,1,-.04]),0,96),S3=strap([0,-.046,-.02],nz3([0,1,.25]),0,96);lay(S1,.0205);lay(S2,.0175);
   for(const s of[1,-1]){const[p,n,t]=S1.at(s*PI*.5),c=add(p,n,.0050),e=nz3(cr(n,t)),R_=[];for(let q=0;q<=28;q++){const a=q/28*2*PI;R_.push(add(add(c,t,cos(a)*.0165),e,sin(a)*.0165))}T.push(...tube([...R_,R_[1]],.0026,10,STL),...move(rivet(.0056,STL),add(p,n,.0030),n));
    // from the ring a strap drops behind the heel
    }
   {const[p,n,t]=S2.at(PI*.42);T.push(...buckle(add(p,n,.0040),n,t,.0118,.0108,STL))}for(const a of[.35,-.35,-.8,2.2,2.7]){const[p,n]=S1.at(a);T.push(...move(rivet(.0034,STL),add(p,n,.0030),n))}}
  L.push(poly(T,wf,lf,1));return L})};
const trunk=k=>{const S_=HEADFIT[k].bd;return{S_,F:{...field(S_),k},wf:follow(S_,[JT.neck,JT.head,JT.spine,JT.hips,JT.chest]),put:L=>place(glue(L.filter(Boolean)),S_)}},
 // a loop that hangs round the neck: over the collar behind, across the shoulders, down the chest to y=low. d = how high it floats
 loop=(F,low,d,o={})=>{const w=(o.w??.10)*(NECK[F.k]?.w||1),H_=[[0,.045,-.20,0,0,1],[w*.62,.035,-.20,0,0,1],...(NECK[F.k]?[[w*.90,.16,-.10,0,-1,0]]:[]),[w*1.02,.16,-.045,0,-1,0],[w*1.08,.16,.03,0,-1,0],...(NECK[F.k]?[[w*1.08,.13,.085,0,-1,0],[w*1.06,-.02,.24,0,0,-1]]:[]),[w*1.0,mix(-.02,low,.22),.24,0,0,-1],[w*.80,mix(-.02,low,.52),.24,0,0,-1],[w*.44,mix(-.02,low,.86),.24,0,0,-1],[0,low,.24,0,0,-1]],P=H_.map(([x,y,z,a,b,c])=>{for(let t=0;t<.34;t+=.002){const q=[x+a*t,y+b*t,z+c*t];if(F.sd(...q)<d)return q}return[x+a*.2,y+b*.2,z+c*.2]});
  let Q=crv([...P.slice(1).reverse().map(p=>[-p[0],p[1],p[2]]),...P],120).filter((p,i,a)=>!i||hypot(...sub(p,a[i-1]))>1e-4);for(let k=0;k<6;k++)Q=Q.map((p,i)=>{const a=Q[max(0,i-1)],b=Q[min(Q.length-1,i+1)],m=p.map((v,j)=>(a[j]+2*v+b[j])/4),s=F.sd(...m);return s<d?F.lift(m,d,6):s>d+.012?add(m,F.gr(...m,.012),-(s-d)*.3):m});
  if(NECK[F.k]?.open){const Z=Q.map(p=>{if(p[2]<.05||p[1]>.09)return p[2];let z=.26;while(z>p[2]&&F.sd(p[0],p[1],z)>=d)z-=.001;return z});let S=Z;for(let k=0;k<5;k++)S=S.map((z,i)=>max(Z[i],(S[max(0,i-1)]+2*z+S[min(S.length-1,i+1)])/4));Q=Q.map((p,i)=>[p[0],p[1],S[i]])}return Q},
 // a thin plate with round corners, lying in the lathe's frame: x across, z along, y up
 tag=(w,l,t,r,k,e)=>{const P=[];for(const[sx_,sz,a0]of[[1,1,0],[-1,1,PI/2],[-1,-1,PI],[1,-1,PI*1.5]])for(let i=0;i<=8;i++){const a=a0+i/8*PI/2;P.push([sx_*(w-r)+cos(a)*r,sz*(l-r)+sin(a)*r])}const T=[],n=P.length;for(let i=0;i<n;i++){const a=P[i],b=P[(i+1)%n],q=(p,y,s=1)=>[p[0]*s,y,p[1]*s];T.push([q(a,0),q(a,t),q(b,t),e||k],[q(a,0),q(b,t),q(b,0),e||k],[q(a,t),[0,t,0],q(b,t),k],[q(a,0),q(b,0),[0,0,0],k])}return solid(T)};
Object.assign(BODY,{
 /* a wide studded dog collar */
 collar:(k,o)=>{const{F,wf,put}=trunk(k),T=[],B=NECK[k],sl=SLIM[k],yc=B?B.y:sl?sl[0]:.090,c=()=>[0,B?B.z:-.018],W=girth(F,c,B?-.01:.05,B?.15:.125,B?14:8,.004,{inner:B?B.in:sl?sl[1]:.13,span:4,hull:.95,soft:14}),wd=.030,ya=a=>B?yc-B.dip*pow(max(0,cos(a)),1.5):yc-.008*cos(a),U=160,V=10,P=[...Array(V+1)].map((_,j)=>[...Array(U+1)].map((_,i)=>{const a=i/U*2*PI;return W.at(a,ya(a)+(j/V-.5)*wd,.0012*sin(j/V*PI))})),b=H(o.c||'#191412'),N=a=>{const n=W.nr(a,ya(a));return nz3([n[0],n[1]*.4,n[2]])};
  const L=[sheet(P,(j,i)=>grain(P[j][i],b,j<1||j>V-1?.7:1),{th:.0044,wf,mid:[0,yc,.012]})];for(let i=0;i<17;i++){const a=(i+1)/18*2*PI;T.push(...move(cone(.0066,.030,STL),W.at(a,ya(a),.0030),N(a)))}for(const s of[-1,1])for(let i=0;i<40;i++){const a=(i+.5)/40*2*PI;if(abs(((a+PI)%(2*PI))-PI)<.17)continue;T.push(...move(rivet(.0021,STL),W.at(a,ya(a)+s*(wd/2-.0045),.0024),N(a)))}
  {const p=W.at(0,ya(0),.0034),n=N(0),x=[1,0,0],y=nz3(cr(n,x)),R_=[];T.push(...move(tag(.013,.013,.0022,.003,STL),p,n));for(let i=0;i<=28;i++){const a=i/28*2*PI;R_.push(add(add(add(p,x,sin(a)*.0145),y,(cos(a)*.0145-.0135)*(y[1]>0?1:-1)),n,.0045))}T.push(...tube([...R_,R_[1]],.0024,10,STL))}
  return put([...L,poly(T,wf,lf,1)])},
 /* a heavy chain closed with a padlock */
 padlock:(k,o)=>{const{F,wf,put}=trunk(k),kk=metal(o.c||'#9aa0a8',.28),Q=loop(F,-.155,.0085),T=links(Q,.0092,.0031,kk,p=>F.gr(...p,.02)),e=Q[Q.length-1],G=[];const n=nz3(add(F.gr(e[0],e[1]-.03,e[2],.02),[0,.12,.3])),y=nz3(sub([0,-1,0],n.map(v=>v*-n[1]))),x=nz3(cr(n,y)),at=(a,b,c=0)=>add(add(add(e,x,a),y,b),n,c),br=metal('#a87c3c',.30);
  let z0=0;while([.012,.045].some(b=>[-.018,0,.018].some(a=>F.sd(...at(a,b,z0-.0075))<.001))&&z0<.04)z0+=.001;G.push(...move(brick(.0190,.0080,.0165,.0022,br),at(0,.034,z0),n,y),...tube(crv([at(-.0115,.020,z0),at(-.0118,.004,z0),at(-.008,-.0055,z0),at(0,-.0085,z0),at(.008,-.0055,z0),at(.0118,.004,z0),at(.0115,.020,z0)],26),.0031,12,STL));
  G.push(...move(lath([[.0052,0],[.0052,.0010],[.0044,.0014],[0,.0014]],22,STL),at(0,.036,z0+.0078),n),...move(brick(.0008,.0004,.0026,.0002,hard('#0a0908',.7)),at(0,.037,z0+.0093),n,y));for(const a of[-.0145,.0145])for(const b of[.0215,.0465])G.push(...move(rivet(.0014,br),at(a,b,z0+.0078),n));
  return put([poly(T,wf,lf,1),poly(G,wf,lf,1)])},
 /* two dog tags on a ball chain */
 dogtags:(k,o)=>{const{F,wf,put}=trunk(k),kk=metal(o.c||'#b9bec6',.24),Q=loop(F,-.215,NECK[k]?.0062:SLIM[k]?.0100:.0036,{w:.088}),T=[],L=[0];for(let i=1;i<Q.length;i++)L.push(L[i-1]+hypot(...sub(Q[i],Q[i-1])));const n=floor(L[L.length-1]/.0052);let i=1;for(let q=0;q<n;q++){const s=(q+.5)/n*L[L.length-1];while(L[i]<s)i++;const t=(s-L[i-1])/(L[i]-L[i-1]),p=mix3(Q[i-1],Q[i],t),d=nz3(sub(Q[i],Q[i-1]));T.push(...move(lath([[0,-.0021],[.0014,-.0015],[.0021,0],[.0014,.0015],[0,.0021]],8,kk),p,d))}
  const e=Q[Q.length-1],G=[],n0=nz3(add(F.gr(e[0],e[1]-.03,e[2],.02),[0,.1,.4]));for(const[r,z,sh]of[[.16,.0012,.0],[-.13,.0042,.004]]){const y0=nz3(sub([sin(r),-cos(r),0],n0.map(v=>v*dot([sin(r),-cos(r),0],n0)))),x=nz3(cr(n0,y0)),at=(a,b,c=0)=>add(add(add(e,x,a),y0,b),n0,c);let z0=z;while([.01,.03,.048].some(b=>[-.013,0,.013].some(a=>F.sd(...at(a,b,z0-.001))<(SLIM[k]?.0075:.0008)))&&z0<.05)z0+=.0008;
   G.push(...move(tag(.0145,.0250,.0016,.0125,kk,hard('#101012',.6)),at(0,.030+sh,z0),n0,y0),...tube([...Array(13)].map((_,i)=>{const a=i/12*2*PI;return at(sin(a)*.0030,.0055+sh*.5-cos(a)*.0058,z0+.0012+.0016*sin(a))}),.0007,6,kk));for(let q=0;q<4;q++)for(let c=0;c<6-(q===3?2:0);c++)G.push(...move(brick(.0011,.00028,.0008+.0004*((c*7+q*3)%3)/2,.0001,kk),at(-.0088+c*.0034,.020+sh+q*.0062,z0+.0018),n0,y0))}
  return put([poly(T,wf,lf,1),poly(G,wf,lf,1)])},
 /* a belt of brass cartridges slung round the hips */
 bullets:(k,o)=>{const{S_,F,wf,put}=trunk(k),yb=k[0]==='w'?-.475:NECK[k]?-.462:-.415,c=()=>[0,.0],W=girth(F,c,yb-.07,yb+.07,18,.0065,{far:.26,span:4,hull:.95,soft:8}),T=[],G=[],ya=a=>yb-.016*sin(a)-.010*cos(a),n=180,P=[],N=[];for(let i=0;i<n;i++){const a=i/n*2*PI;P.push(W.at(a,ya(a)));N.push(nz3([W.nr(a,ya(a))[0],0,W.nr(a,ya(a))[2]]))}T.push(...sweep(P,N,band(.040,.0030,.0008),LTH,{loop:1}));T.push(...sweep(P.map((p,i)=>add([p[0],p[1]-.007,p[2]],N[i],.0125)),N,band(.0115,.0016,.0006),LTH,{loop:1}));
  const L=[0];for(let i=1;i<=n;i++)L.push(L[i-1]+hypot(...sub(P[i%n],P[i-1])));const m=Math.round(L[n]/.0128),br=metal(o.c||'#b98a42',.24),cu=metal('#a5603c',.28),dk=metal('#7d5a2a',.4);let i=1;for(let q=0;q<m;q++){const s=(q+.5)/m*L[n];while(L[i]<s)i++;const t=(s-L[i-1])/(L[i]-L[i-1]),p=mix3(P[i-1],P[i%n],t),v=nz3(mix3(N[i-1],N[i%n],t));if(abs(atan2(p[0],p[2]))<.10)continue;const b=add([p[0],p[1]-.031,p[2]],v,.0078);
    G.push(...move(lath([[0,0,dk],[.0030,0,br],[.0052,0,br],[.0055,.0006],[.0055,.0016],[.0046,.0022],[.0046,.0030],[.0053,.0038],[.0053,.0350],[.0040,.0395],[.0040,.0440,cu],[.0040,.0450,cu],[.0034,.0535,cu],[.0018,.0605,cu],[0,.0625,cu]],12,br),b,[0,1,0]))}
  {const p=add(W.at(0,ya(0)),N[0],.0032),n0=N[0],x=nz3(cr([0,1,0],n0)),q=(a,b,d=0)=>add(add(add(p,x,a),[0,1,0],b),n0,d);T.push(...move(tag(.027,.024,.0045,.005,metal('#8d9199',.3)),p,n0,[0,1,0]));T.push(...tube([q(-.0235,-.0205,.005),q(.0235,-.0205,.005),q(.0235,.0205,.005),q(-.0235,.0205,.005),q(-.0235,-.0205,.005),q(.0235,-.0205,.005)],.0018,8,STL));
    // a horned skull stamped on the plate
    const sk=metal('#c3c6cc',.26);T.push(...move(lath([[.0098,0],[.0092,.0030],[.0062,.0052],[0,.0062]],24,sk),q(0,.004,.0042),n0),...move(brick(.0056,.0040,.0050,.0012,sk),q(0,-.0068,.0042),n0,[0,1,0]));for(const s of[1,-1])T.push(...move(lath([[.0026,0],[.0022,.0006],[0,.0007]],14,hard('#080707',.8)),q(s*.0038,.0028,.0094),n0),...tube(crv([q(s*.0075,.009,.006),q(s*.0125,.0115,.006),q(s*.0155,.0175,.0058)],10),t=>.0020*(1-t*.85),8,sk));for(const a of[-.0028,0,.0028])T.push(...tube([q(a,-.0055,.0084),q(a,-.0112,.0084)],.0005,5,hard('#080707',.8)))}
  return put([poly(T,wf,lf,1),poly(G,wf,lf,1)])},
 /* a tattered cape: pinned at the shoulders, torn into two tails so a brush can swing between them */
 cloak:(k,o)=>{const{S_,F,wf,put}=trunk(k),U=150,V=90,T=[],top=u=>[u*.158,.0,0],b=H(o.c||'#17131a'),rd=H(o.k||'#4a0c12'),P=[],wx=NECK[k]?1.3:1,wo=k[0]==='w'?-.04:0;
  // the back, column by column: from the shoulder seam down it hangs from whatever sticks out most
  const col=u=>{const x=u*.165*wx,L=[];let y0=.12;while(F.sd(x,y0,-.035)>.007&&y0>-.2)y0-=.002;/* between the shoulder blades it runs along the foot of the collar */y0=max(y0,.098-.022*(1-min(1,(x/(.12*wx))**2)));const Y=[];for(let j=0;j<=30;j++){const y=y0-.004-j/30*(y0+.66);let z=-.24;while(F.sd(x,y,z)>.009&&z<-.02)z+=.002;Y.push([y,z])}for(let j=1;j<=30;j++)Y[j][1]=min(Y[j][1],Y[j-1][1]+.0022);return[y0,Y]},C=[...Array(41)].map((_,i)=>col(i/20-1));for(let p=0;p<5;p++){const Q=C.map(c=>[c[0],c[1].map(q=>q.slice())]);for(let i=1;i<40;i++){C[i][0]=(Q[i-1][0]+2*Q[i][0]+Q[i+1][0])/4;for(let j=0;j<=30;j++)C[i][1][j][1]=min(Q[i][1][j][1]+.003,(Q[i-1][1][j][1]+2*Q[i][1][j][1]+Q[i+1][1][j][1])/4)}}
  const end=u=>{const x=abs(u),tear=pow(abs(sin(u*23+sin(u*9)*2)),.5)*.035+vn(u*14+7,3,1)*.05+(vn(u*60,9,2)-.5)*.018;return (HEADFIT[k].tl?mix(HEADFIT[k].tl[0][1]-S_.o[1]+.10,-.62,ss(.05,.30,x)):-.66)+wo*.6+tear*(1-.3*ss(.8,1,x))+ss(.72,1,x)*.10},zat=(u,y)=>{const f=cl((u+1)*20,0,39.999),i=floor(f),g=c=>{const Y=c[1],t=cl((Y[0][0]-y)/(Y[0][0]-Y[30][0]))*29.999,j=floor(t);return mix(Y[j][1],Y[j+1][1],t-j)};return mix(g(C[i]),g(C[i+1]),f-i)},yt=u=>{const f=cl((u+1)*20,0,39.999),i=floor(f);return mix(C[i][0],C[i+1][0],f-i)};
  for(let j=0;j<=V;j++)P.push([...Array(U+1)].map((_,i)=>{const u=i/U*2-1,v=j/V,y1=end(u),y0=yt(u)+.004;if(v<.06){const t=v/.06;return[u*.165*wx,y0+.003*sin(t*PI/2),mix(mix(zat(u,y0-.006)+.004,-.004,ss(.42,.78,abs(u))),zat(u,y0-.006),t)]}const t=(v-.06)/.94,y=mix(y0,y1,t),dn=ss(0,.5,y0-y),fo=(.016*sin(u*15+.7+dn*1.2)+.008*sin(u*31+2+dn*3))*dn*1.2;return[u*(.165*wx+.055*dn)+.004*sin(y*30+u*6)*dn,y,zat(u,y)-.003-.050*dn*dn-.014*dn+min(.012,fo)-.006*dn]}));
  const L=[sheet(P,(j,i)=>{const p=P[j][i],g=.6+.6*vn(p[0]*42,p[1]*18,p[2]*42)+.3*(vn(p[0]*420,p[1]*420,p[2]*420)-.5),e=ss(.93,1,j/V),d=ss(.5,.85,vn(p[0]*20+3,p[1]*14,5))*.5;return[...b.map((v,c)=>mix(v,[.16,.12,.09][c],.45*e+.25*d)*g*(1-.3*e)),0,3,0]},{th:.0024,wf:(x,y,z)=>wf(cl(x,-.16*wx,.16*wx),y,max(z,-.16)),out:[0,.05,-1]})];
  // rolled neckline cord and steel pins
  const E=P[1].filter((_,i)=>i%3===0).map(p=>[p[0],p[1]+.001,p[2]-.0]);T.push(...tube(E,.0042,10,LTH));for(const s of[1,-1]){const i=s>0?U-9:9,p=P[4][i],n=nz3(add(F.gr(p[0],p[1],p[2],.015),[0,.6,-.2]));T.push(...move(lath([[.0165,-.003],[.0165,.0012],[.0150,.0026],[.0128,.0024],[.0112,.0038],[.0070,.0050],[.0062,.0060],[.0040,.017],[0,.026]],28,STL),add(p,n,.0015),n))}
  return put([...L,poly(T,wf,lf,1)])},
 /* metal on the tail: three bands, or two joined by a hanging chain */
 tail:(k,o)=>{const{tl,tw}=HEADFIT[k],kk=metal(o.c||'#a9aeb6',.25),T=[],n=tl.length,pt=t=>{const f=t*(n-1),i=min(n-2,floor(f)),u=f-i;return[0,1,2,3].map(c=>mix(tl[i][c],tl[i+1][c],u))},tn=t=>nz3(sub(pt(min(1,t+.03)),pt(t-.03))),wt=t=>{const f=t*(n-1),i=min(n-2,floor(f)),u=f-i;return[0,1,2,3].map(c=>[JT.tail+c,mix(tw[i][c],tw[i+1][c],u)])},L=[],
   ringat=(t,w,g,st)=>{const p=pt(t),d=tn(t),R_=p[3]+g,M=move(lath([[R_-.0015,-w],[R_+.0010,-w],[R_+.0030,-w*.86],[R_+.0030,-w*.70],[R_+.0016,-w*.62],[R_+.0022,0],[R_+.0016,w*.62],[R_+.0030,w*.70],[R_+.0030,w*.86],[R_+.0010,w],[R_-.0015,w],[R_-.0018,0],[R_-.0015,-w]],72,kk),p.slice(0,3),d);const x=nz3(cr(d,[0,0,1])),z=cr(d,x);if(st)for(let i=0;i<st;i++){const a=i/st*2*PI,v=add(x.map(q=>q*cos(a)),z,sin(a));M.push(...move(o.v==='chain'?rivet(.0034,STL):cone(.0040,.012,STL),add(p.slice(0,3),v,R_+.0018),v))}L.push(poly(M,()=>wt(t),lf,1));return{p,d,R_}};
  if(o.v==='chain'){const t0=.60,t1=.80,A=ringat(t0,.0150,.019,18),B=ringat(t1,.0130,.017,14);
   // the chain hangs on the outside of the brush, sagging clear of the fur
   for(const[ph,sg]of[[.5,.050],[2.4,.040]]){const S1=A,x=q=>{const u=nz3(cr(q.d,[0,0,1])),z=cr(q.d,u);return add(u.map(v=>v*cos(ph)),z,sin(ph))},a=add(A.p.slice(0,3),x(A),A.R_+.004),b=add(B.p.slice(0,3),x(B),B.R_+.004),Q=[...Array(41)].map((_,i)=>{const t=i/40,c=pt(mix(t0,t1,t)),d=tn(mix(t0,t1,t)),m=mix3(x(A),x(B),t),r=c[3]+.026*sin(t*PI)+.022;return add(add(c.slice(0,3),nz3(m),r),[0,-1,0],sg*.35*sin(t*PI))}),M=links(Q,.0072,.0023,kk,(p,s)=>nz3(mix3(x(A),x(B),s))),q=poly(M,(X,Y,Z)=>{let bi=0,bd=9;for(let i=0;i<=20;i++){const c=pt(mix(t0,t1,i/20)),e=hypot(c[0]-X,c[1]-Y,c[2]-Z);if(e<bd){bd=e;bi=i}}return wt(mix(t0,t1,bi/20))},lf,1);L.push(q)}}
  else for(const[t,w,g,s]of[[.57,.0095,.020,0],[.665,.0190,.018,14],[.76,.0095,.016,0]])ringat(t,w,g,s);return glue(L)}});
const ax2=(F,y)=>{let a=.085,b=-.085,m=.085,n=-.085;const o=(x,z)=>F.sd(x,y,z)>0;let x=0,z=0;for(let k=0;k<3;k++){a=.085;b=-.085;while(o(a,z)&&a>-.08)a-=.001;while(o(b,z)&&b<a)b+=.001;x=(a+b)/2;m=.085;n=-.085;while(o(x,m)&&m>-.08)m-=.001;while(o(x,n)&&n<m)n+=.001;z=(m+n)/2}return[x,z]};
// strands are shuffled so that any first part is an even sample; several coats are dealt together to keep it so
const deal=L=>{const n=L.map(b=>b.byteLength/52),N=n.reduce((a,b)=>a+b,0),o=new Uint8Array(N*52),k=n.map(()=>0);for(let i=0;i<N;i++){let b=0,m=9;for(let j=0;j<L.length;j++){const q=k[j]<n[j]?(k[j]+.5)/n[j]:9;if(q<m){m=q;b=j}}o.set(new Uint8Array(L[b],k[b]++*52,52),i*52)}return o.buffer};
R.snap=o=>{if(o.m==='pads')return PADS(o.set,o);if(BODY[o.m])return BODY[o.m](o.set,o);const F=fit(o.set),W=WIDE[o.set]?.[o.m],L=PIECE[o.m](W?scaled(F,W):F,o).filter(Boolean),a=F.yaw*PI/180,co=cos(a),si=sin(a),H_=[];for(const M of L){if(W){const v=new Float32Array(M.v);for(let i=0;i<v.length;i+=18){v[i]=v[i]*W.x+W.dx;v[i+1]=(v[i+1]-W.y)*W.h+W.y;v[i+2]=v[i+2]*W.z+W.dz;const n=nz3([v[i+3]/W.x,v[i+4]/W.h,v[i+5]/W.z]);v[i+3]=n[0];v[i+4]=n[1];v[i+5]=n[2]}}F.put(M);const f=M.fur;if(!f)continue;
  // combs are written in the head's frame
  const wrap=g=>g&&((x,y,z,...r)=>{x-=F.o[0];y-=F.o[1];z-=F.o[2];const e=r.length>1?[co*r[0]-si*r[2],r[1],si*r[0]+co*r[2]]:r,q=g(co*x-si*z,y,si*x+co*z,...e);return Array.isArray(q)?[co*q[0]+si*q[2],q[1],-si*q[0]+co*q[2]]:q});H_.push(hair(M,{...f,comb:wrap(f.comb),lift:wrap(f.lift),stiff:wrap(f.stiff)}))}
 const q=glue(L);if(H_.length)q.h=deal(H_);return q};
return S}
