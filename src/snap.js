/* ----- snap-on gear for the Tripo skins: each piece is sculpted against the real head (HEADFIT, a distance grid of the groomed skull), so one design fits every animal -----
   Built in the head's own frame: origin midway between the eyes, +x the character's left, +y up, +z where the face points. Bones are the model's own joints (JT), so a piece can follow the jaw or an arm too.
   Material code (what the skin shader reads): M.x = 1 + roughness for hard things, 3 for leather and cloth; the tint slot says which: 1 metal, .784 leather, 0 the rest. */
function SCULPT_SNAP(S){const{R,net,hair,pack,poly,glue,ell,bx,su,sx,cl,ss,mix,vn,ridge,H,lath,brick,tube,move,nz3,cr,cap}=S,{abs,min,max,sin,cos,PI,sqrt,hypot,pow,atan2,floor}=Math;
const field=F=>{const b=atob(F.d),[nx,ny,nz]=F.n,D=new Int8Array(nx*ny*nz);if(b.length===D.length)for(let i=0;i<b.length;i++)D[i]=b.charCodeAt(i);else for(let i=0,j=0;i<b.length;i++){const v=b.charCodeAt(i);if(v===128){const n=b.charCodeAt(++i),q=b.charCodeAt(++i);D.fill(q>127?q-256:q,j,j+=n)}else D[j++]=v}const[lx,ly,lz]=F.lo,h=F.h,at=(i,j,k)=>D[i+nx*(j+ny*k)];
 // distance to the bare skin (or jacket), metres (exact near it, flat beyond 4 cm)
 const sd=(x,y,z)=>{let u=(x-lx)/h,v=(y-ly)/h,w=(z-lz)/h;const U=cl(u,0,nx-1.001),V=cl(v,0,ny-1.001),W=cl(w,0,nz-1.001),o=hypot(u-U,v-V,w-W)*h,i=floor(U),j=floor(V),k=floor(W);u=U-i;v=V-j;w=W-k;const g=(a,b,c)=>at(i+a,j+b,k+c);return mix(mix(mix(g(0,0,0),g(1,0,0),u),mix(g(0,1,0),g(1,1,0),u),v),mix(mix(g(0,0,1),g(1,0,1),u),mix(g(0,1,1),g(1,1,1),u),v),w)*.04/127+o};
 const gr=(x,y,z,e=.007)=>nz3([sd(x+e,y,z)-sd(x-e,y,z),sd(x,y+e,z)-sd(x,y-e,z),sd(x,y,z+e)-sd(x,y,z-e)]);
 // slide a point along the head's slope until it floats d above the skin
 const lift=(p,d,n=14)=>{let q=p.slice();for(let i=0;i<n;i++){const s=sd(...q),g=gr(...q);q=q.map((v,k)=>v+g[k]*(d-s)*.8)}return q};
 // from outside, along a ray leaving c: the first place d above the skin
 const hit=(c,dir,d=0,far=.26)=>{dir=nz3(dir);for(let t=far;t>0;t-=.002){const p=c.map((v,k)=>v+dir[k]*t);if(sd(...p)<d)return c.map((v,k)=>v+dir[k]*(t+.001))}return c};
 return{sd,gr,lift,hit}};
const FITS={},fit=k=>FITS[k]??=(()=>{const F=HEADFIT[k],{sd,gr,lift,hit}=field(F);
 const a=F.yaw*PI/180,co=cos(a),si=sin(a);return{...F,sd,gr,lift,hit,put:q=>{const f=new Float32Array(q.v);for(let i=0;i<f.length;i+=18){const x=f[i],z=f[i+2],n=f[i+3],m=f[i+5];f[i]=co*x+si*z+F.o[0];f[i+1]+=F.o[1];f[i+2]=-si*x+co*z+F.o[2];f[i+3]=co*n+si*m;f[i+5]=-si*n+co*m}return q}}})();
const metal=(h,r=.3)=>[...H(h),1,1+r,0],hard=(h,r=.4,e=0)=>[...H(h),0,1+r,e],leather=h=>[...H(h),.784,3,0],lf=()=>[-1,-1,0],JT={hips:0,spine:1,chest:2,neck:3,head:4,earL:5,earR:6,jaw:7,shL:8,armL:9,shR:12,armR:13},HEAD=()=>[[JT.head,1]],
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
const hat=(F,o)=>{const cr_=cos(o.roll),sr=sin(o.roll),ct=cos(o.tilt),st=sin(o.tilt),{ax,az}=o,O=[0,0,-.093],mn=min(ax,az),hf=max(.002,.0022*S.dt()), // the brim is never thinner than the mesh can hold
  // hat frame: u right, h up, w front
  loc=(x,y,z)=>{const X=x-O[0],Y=y-O[1],Z=z-O[2],y1=Y*ct-Z*st,z1=Y*st+Z*ct;return[X*cr_-y1*sr,X*sr+y1*cr_,z1]},out=(u,h,w)=>{const X=u*cr_+h*sr,y1=-u*sr+h*cr_;return[O[0]+X,O[1]+y1*ct+w*st,O[2]-y1*st+w*ct]};
 // seat it: down until the sweatband touches the skull (the ears don't count)
 for(O[1]=.18;O[1]>.02;O[1]-=.001){let q=0,b=0;for(let i=0;i<64;i++){const a=i/64*2*PI,x=sin(a),z=cos(a);if(abs(x)<.55&&F.sd(...out(x*(ax-.002),.004,z*(az-.002)))<-.004)q++;
   // at the back the skull must stay under the brim, or its fur would lie on top
   if(z<-.45&&abs(x)<.82)for(const[e,h]of[[0,.014],[.014,-.002],[.032,-.002]])if(F.sd(...out(x*(ax+e),h,z*(az+e)))<.003)b++}if(q>3||b>1)break}
 const sc=h=>1+o.flare*pow(cl(h/o.H),1.5),wall=(u,h,w)=>{const k=sc(h);return(hypot(u/(ax*k),w/(az*k))-1)*mn*k+o.pinch(u,h,w)},
 f=(x,y,z)=>{const[u,h,w]=loc(x,y,z);if(h>o.H+.03||h<-.07)return.03;const lid=o.H+o.lid(u,w),d=wall(u,h,w),
   // crown: solid under a creased lid (the skull hides the inside)
   sol=sx(d,h-lid,.009),cw=max(sol,-h-.001),
   rr=hypot(u/o.Rx,w/o.Rz),hb=o.brim(u,w),br=max(max(max(o.front?(.018-w)*.8:-9,(abs(h-hb)-hf)*.86),(rr-1)*min(o.Rx,o.Rz)),-(d+.001)),roll=max(o.front?(.018-w)*.8:-9,hypot((rr-1)*min(o.Rx,o.Rz)+.001,h-hb)-hf*1.25);
   let q=su(cw,min(br,roll),.006);const bd=max(abs(d-.0012)-.0016,abs(h-o.bh/2-.0015)-o.bh/2);q=min(q,bd);if(q>.02)return q;const s=F.sd(x,y,z),lip=.0011*ss(.0035,.0012,abs(s-.0068))*ss(.035,.045,abs(u));return max(q-lip,(.0028-s)-max(0,.04-abs(u))*3-max(0,-w-.04)*3)},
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
 santa:(F,o)=>{const ax=.075,az=.090,tl=-.10,ro=-.05,O=[0,0,-.093],ct=cos(tl),st=sin(tl),cr_=cos(ro),sr=sin(ro),kz=ax/az,
   loc=(x,y,z)=>{const X=x-O[0],Y=y-O[1],Z=z-O[2],y1=Y*ct-Z*st,z1=Y*st+Z*ct;return[X*cr_-y1*sr,X*sr+y1*cr_,z1]},out=(u,h,w)=>{const X=u*cr_+h*sr,y1=-u*sr+h*cr_;return[O[0]+X,O[1]+y1*ct+w*st,O[2]-y1*st+w*ct]};
  for(O[1]=.18;O[1]>.02;O[1]-=.001){let q=0,b=0;for(let i=0;i<64;i++){const a=i/64*2*PI,x=sin(a),z=cos(a);if(abs(x)<.55&&F.sd(...out(x*(ax-.002),.0,z*(az-.002)))<-.003)q++;if(z<-.45&&abs(x)<.82&&F.sd(...out(x*(ax+.012),-.004,z*(az+.012)))<-.004)b++}if(q>4||b>2)break}
  const Q=crv([[0,-.01,0],[0,.04,0],[.006,.082,-.012],[.036,.112,-.034],[.082,.104,-.052],[.118,.064,-.062],[.128,.020,-.066]],60),rq=[.076,.0745,.062,.047,.035,.026,.0165],rad=t=>{const u=cl(t)*(rq.length-1),i=min(rq.length-2,floor(u));return mix(rq[i],rq[i+1],ss(0,1,u-i)*.5+(u-i)*.5)},pm=Q[60],P0=[pm[0]+.004,pm[1]-.026,pm[2]/kz-.004],
   body=(u,h,w)=>{const[d,t]=near_(Q,u,h,w*kz),bn=ss(.3,.5,t)*ss(1,.85,t);// the plush gathers where it folds over, and sags in soft dents lower down
     return(d-rad(t))+.0042*bn*sin(t*88+vn(u*30,h*30,w*30)*5)*vn(t*9,u*14,w*14+3)*1.6+.007*ss(.05,.2,t)*(vn(u*20+5,h*24,w*20)-.5)*1.4},
   ear=s=>max(0,s),f=(x,y,z)=>{const[u,h,w]=loc(x,y,z),q=max(body(u,h,w),-h-.004);if(q>.02)return q;const s=F.sd(x,y,z);return max(q,(.0035-s)-max(0,.04-abs(u))*3-max(0,-w-.045)*3)},
   red=H(o.c||'#8a0c14'),col=(x,y,z)=>{const g=.72+.4*vn(x*55,y*55,z*55)+.2*vn(x*170,y*170,z*170),d=ss(.55,.85,vn(x*26+2,y*26,z*26));return[...red.map((v,i)=>v*g*(1-.35*d)),0,3,0]},
   lo=[-.105,O[1]-.03,-.23],hi=[.175,O[1]+.17,.02],L=[net([...lo,...hi],.0022,f,col,HEAD,{local:lf,occ:(x,y,z)=>min(f(x,y,z),F.sd(x,y,z))})],
   // the band is a fat ring that the ears push through, the bobble a ball
   ring=(x,y,z)=>{const[u,h,w]=loc(x,y,z),k=hypot(u/ax,w/az)||1e-6,r=(k-1)*mix(ax,az,abs(w/az/k)**2),q=hypot(r-.0035,(h-.007)*.72)-.0125-.0035*(vn(x*62,y*62,z*62)-.5);if(q>.02)return q;return max(q,.0045-F.sd(x,y,z))},wh=l=>(x,y,z)=>{const g=.72+.3*vn(x*70,y*70,z*70);return fluff([.80*g,.775*g,.73*g],l)};
  L.push(furry(net([-.12,O[1]-.05,-.215,.12,O[1]+.05,.03],.0028,ring,wh(.0165),HEAD,{local:lf,occ:(x,y,z)=>min(ring(x,y,z),F.sd(x,y,z))}),{cov:2.6,max:70000,comb:(x,y,z,nx,ny,nz)=>[vn(x*90,y*90,z*90)-.5,-.25+vn(x*80,y*80+4,z*80)-.5,vn(x*90+9,y*90,z*90)-.5],lift:()=>.62,cell:.004}));
  const pc=out(...P0),R0=.0235,pom=(x,y,z)=>hypot(x-pc[0],y-pc[1],z-pc[2])-R0-.004*(vn(x*70,y*70,z*70)-.5);
  L.push(furry(net([...pc.map(v=>v-.03),...pc.map(v=>v+.03)],.0028,pom,wh(.0165),HEAD,{local:lf}),{cov:2.6,max:26000,comb:(x,y,z)=>[vn(x*90,y*90,z*90)-.5,-.2+vn(x*80,y*80+4,z*80)-.5,vn(x*90+9,y*90,z*90)-.5],lift:()=>.7,cell:.004}));return L},
 /* a full Santa beard: cheeks to chin to chest in long waved locks, with a curled moustache under the nose */
 beard:(F,o)=>{const[,ny,nzz]=F.nose,c0=H('#f3f0ea'),k=ny/-.058,T=nzz-.077,
   // locks: slow waves running down, each one swelling and thinning
   wave=(x,y,z)=>sin(x*150+sin(y*48+x*22)*1.5+z*60)*.5+sin(x*310-sin(y*70+2)*1.3+z*90)*.25,
   lip=z=>ny-.030-.10*max(0,-z-.0), // the mouth stays clear above this
   hang=(x,y,z)=>{const t=cl((ny-.036-y)/.165),w=mix(.044,.060,ss(0,.3,t))*pow(1-t*.985,.62),dp=mix(.034,.034,t)*pow(1-t*.985,.55),cz=.018+T+.012*sin(t*2.6),cx=.004*sin(t*5),e=hypot((x-cx)/w,(z-cz)/dp);return max((e-1)*min(w,dp)*.8,y-(ny-.034))},
   ck=(x,y,z)=>{const X=abs(x),p=F.gr(X,y,z),a=[.098,ny+.022,-.078],b=[.082,ny-.012,-.040],c=[.046,ny-.050,.012+T];return su(cap(X,y,z,...a,...b,.010,.024),cap(X,y,z,...b,...c,.024,.027),.02)},
   f=(x,y,z)=>{let q=su(hang(x,y,z),ck(x,y,z),.026);if(q>.03)return q;q+=wave(x,y,z)*.0036;const s=F.sd(x,y,z);
     // cheeks lie flat on the face, no further out than a pelt
     const X=abs(x),up=ss(ny-.05,ny+.0,y);q=max(q,s-mix(.2,.011,up));if(X<.055&&z>-.03)q=max(q,y-lip(z)-.25*max(0,X-.032));return max(q,.0012-s)},
   col=l=>(x,y,z)=>{const w=wave(x,y,z),g=(.74+.22*vn(x*60,y*20,z*60))*(1-.22*ss(-.1,.6,w)),t=cl((ny-.03-y)/.18);return fluff(c0.map((v,i)=>v*g*mix(1,[.97,.95,.92][i],1-t)),l(x,y,z))},
   // the ends rest on the chest, so they follow it more than the chin does
   wf=(x,y,z)=>{const j=.62*ss(ny-.018,ny-.045,y)*ss(-.05,-.005,z),t=ss(ny-.06,ny-.2,y)*.5;return[[JT.head,(1-j)*(1-t)],[JT.jaw,j*(1-t)],[JT.neck,t*.4],[JT.chest,t*.6]]},
   L=[furry(net([-.125,ny-.225,-.10,.125,.04,.10+T],.0026,f,col((x,y,z)=>mix(.024,.050,ss(ny-.0,ny-.09,y))),wf,{local:lf,occ:(x,y,z)=>min(f(x,y,z),F.sd(x,y,z))}),{cov:4.5,max:130000,comb:(x,y,z)=>{const q=x<0?-1:1,u=ss(ny-.06,-.0,y);return[cos(y*62+x*34+z*20)*.6+q*.5*u-x*2.2*ss(ny-.09,ny-.2,y),-1,-.7*u+.35*sin(y*70+x*60)]},lift:(x,y,z)=>.10,cell:.006})];
  for(const q of[1,-1]){const S_=[[.002,ny-.0145,nzz-.002],[.018,ny-.022,nzz-.004],[.040,ny-.034,nzz-.022],[.063,ny-.040,nzz-.044],[.084,ny-.028,nzz-.060],[.092,ny-.008,nzz-.062],[.082,ny+.004,nzz-.058]].map((p,i)=>{const l=F.lift([p[0]*q,p[1],p[2]],[.005,.009,.013,.018,.024,.028,.026][i]);return l}),Q=crv(S_,50),r=t=>.0142*pow(sin(PI*cl(.14+t*.84)),.7)*(1-.35*t)+.0008,
    g=(x,y,z)=>{const[d,t]=near_(Q,x,y,z);return d-r(t)+.0012*sin((y*.9+z*.4)*420+t*9)*(1-t)};const lo=[0,1,2].map(k=>min(...Q.map(v=>v[k]))-.018),hi=[0,1,2].map(k=>max(...Q.map(v=>v[k]))+.018);
    L.push(furry(net([...lo,...hi],.0019,g,col(()=>.019),HEAD,{local:lf,occ:(x,y,z)=>min(g(x,y,z),F.sd(x,y,z))}),{cov:2.6,max:16000,comb:(x,y,z)=>{const[,t]=near_(Q,x,y,z),i=min(48,floor(t*50));return add(sub(Q[i+2],Q[i]).map(v=>v*60),[0,-.05,0])},lift:()=>.10,stiff:()=>1,cell:.004}))}
  return L},
 /* aviators: wire rims, a double bridge over the muzzle, arms that vanish into the cheek fur */
 aviator:(F,o)=>{const rd=o.m==='shades',fr=metal(o.c||'#c79a56',.24),T=[],G=[],out=[...Array(56)].map((_,i)=>{const a=i/56*2*PI,c=cos(a),s=sin(a);if(rd)return[c*.0268+.0015,s*.0268];const r=1/pow(pow(abs(c),2.5)+pow(abs(s),2.5),1/2.5);let x=c*r*.0315,y=s*r*.0255;if(s<0){x+=.0055*s*s;y*=1.12;if(c<0)x+=.0075*s*s*-c*1.3}return[x,y]});
  let dz=-.01;const at=(q,u,v,b=0)=>{const wr=.3,tl=-.12,x=u*q,z0=-(u*u+v*v)*(rd?2.6:4.2)+b,X=x*cos(wr)+q*z0*sin(wr)*1,Z=-abs(0)+z0*cos(wr)-u*sin(wr);return[q*.0405+X,.0015+v*cos(tl)-Z*sin(tl)*.0,Z+v*sin(-tl)*1+dz]};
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
  for(let j=0;j<=NY;j++){const y=yy(j),r=[...Array(NA)].map((_,i)=>{const a=an(i),d=[sin(a),0,cos(a)],p=F.hit([0,y,C],d,.0075,.24);return max(.02,hypot(p[0],p[2]-C))}),q=[];for(let i=0;i<NA;i++){let m=r[i];for(let u=1;u<20;u++)for(let v=1;v<20;v+=2){const A=r[(i-u+NA)%NA],B=r[(i+v)%NA],a=u/NA*2*PI,b=v/NA*2*PI,h=A*B*sin(a+b)/(A*sin(a)+B*sin(b));if(h>m)m=h}q.push(mix(r[i],m,abs(an(i))<1.9?.8:.4))}G.push(q)}
  // below the jaw it hangs from whatever sticks out above it
  for(let j=NY-1;j>=0;j--)for(let i=0;i<NA;i++)G[j][i]=max(G[j][i],G[j+1][i]-(y1-y0)/NY*mix(.42,1.6,ss(-.115,-.05,yy(j))));
  for(let k=0;k<5;k++)for(let j=0;j<=NY;j++){const r=G[j].slice();for(let i=0;i<NA;i++)G[j][i]=(r[(i+NA-1)%NA]+2*r[i]+r[(i+1)%NA]+(j?G[j-1][i]:r[i])+(j<NY?G[j+1][i]:r[i]))/6}
  const rad=(a,y)=>{const u=((a+PI)/(2*PI)*NA+NA*2)%NA,v=cl((y-y0)/(y1-y0))*NY*.9999,i=floor(u),j=floor(v),f=u-i,g=v-j,e=(j,i)=>G[j][i%NA];return mix(mix(e(j,i),e(j,i+1),f),mix(e(j+1,i),e(j+1,i+1),f),g)};
  const top=a=>{const x=abs(a);return mix(mix(-.024,-.03,ss(0,.35,x)),mix(-.012,.012,ss(1.7,2.9,x)),ss(.5,1.7,x))},bot=a=>{const x=abs(a);return top(a)-.036-.012*ss(2.2,1.4,x)-.105*pow(cl(1-x/1.75),.85)},U=520,V=110,AM=3.0,W=[],aa=u=>{const x=u*2-1;return AM*Math.sign(x)*pow(abs(x),1.25)},S_=[0];for(let i=1;i<=U;i++){const f=q=>{const a=aa(q/U),r=rad(a,-.07);return[sin(a)*r,0,cos(a)*r]};S_.push(S_[i-1]+hypot(...sub(f(i),f(i-1))))}
  const FO=[],at=(u,v,k)=>{const a=aa(u),x=abs(a),t=top(a),b=bot(a),y=mix(t,b,v),r=rad(a,y),dn=t-y,
    // creases run from the nose back to the knot, gathers fall under the chin
    w=vn(a*2.2+7,y*30,3)*3,f1=(pow(abs(sin(dn*(78-22*min(x,1.6))+w+x*2.5)),1.4)-.45)*.0075*ss(.2,.75,x)*ss(0,.012,dn)*ss(3.1,2.4,x),f2=sin(a*8.5+w*1.3)*.0065*ss(-.095,-.15,y)*ss(1.5,.9,x),f3=(vn(a*5,y*40,9)-.5)*.004*ss(0,.02,dn),R=r+.0012+f1+f2+f3;FO[k]=cl(1+(f1+f2*.7+f3)*120,.5,1.3);const p=[sin(a)*R,y,C+cos(a)*R],lim=mix(.0055,.0125,ss(.02,.05,p[2]));
   for(let k=0;k<14;k++){const s=F.sd(...p);if(s>=lim)break;const g=max(.0008,(lim-s)*.9);p[0]+=sin(a)*g;p[2]+=cos(a)*g}return p};
  for(let j=0;j<=V;j++)W.push([...Array(U+1)].map((_,i)=>at(i/U,j/V,j*(U+1)+i)));
  const c0=H(o.c||'#6a0c14'),jw=(x,y,z)=>{const k=.55*ss(ny-.02,ny-.055,y)*ss(-.06,-.01,z);return[[JT.head,1-k],[JT.jaw,k]]},cloth=cotton(c0);
  const L=[sheet(W,(j,i)=>cloth(W[j][i],FO[j*(U+1)+i]),{th:.0011,wf:jw,uv:(j,i)=>{const a=aa(i/U),l=bot(a)-top(a),v=j/V;return cloth.uv(S_[i]-S_[U]/2,-v*l,-min(v,1-v)*l)}})];
  return[...L,...knot(F,[0,mix(top(3),bot(3),.5),C-rad(PI,-.008)-.004],cotton(c0,.034),1)]},
 /* a bandana rolled into a band and tied round the brow */
 band:(F,o)=>{const U=360,V=30,C=-.1,wd=.041,mid=z=>.046+.44*(z+.02),P=[];const ray=(a,v)=>{const s=(v-.5)*wd;let p=[0,.03,0];for(let k=0;k<4;k++)p=F.hit([0,mid(p[2])+s,C],[sin(a),0,cos(a)],.0052,.24);return hypot(p[0],p[2]-C)};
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
  const A=add(on(-W*.80,Hh*.62),n0,.0002),B=add(on(W*.88,-Hh*.05),n0,.0002),N=84,Q=[],C=[0,.0,-.1],ta=atan2(A[0],A[2]+.1),tb=atan2(B[0],B[2]+.1)-2*PI;for(let i=0;i<=N;i++){const t=i/N,a=mix(ta,tb,t),y=crv([[A[1]],[.05],[.046],[.012],[-.03],[-.045],[-.036],[-.018],[B[1]]],100)[Math.round(t*100)][0];Q.push(F.hit([0,y,C[2]],[sin(a),0,cos(a)],.0040,.24))}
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
 cap:(F,o)=>{const L=hat(F,{ax:.079,az:.094,H:.050,tilt:-.13,roll:.0,flare:.10,c:o.c||'#1b1614',lea:1,bandC:'#120e0d',bh:.020,
   lid:(u,w)=>.020*(1-cl(hypot(u/.082,w/.097)))-.012*ss(.0,.09,w)+.002*sin(u*60)*ss(.02,.06,hypot(u,w)),pinch:(u,h,w)=>-.010*ss(.018,.034,h)*ss(.056,.040,h)+.0026*(vn(u*22,h*18,w*22)-.5)*2*ss(.02,.03,h),
   Rx:.092,Rz:.150,brim:(u,w)=>w<.03?.012:-.016*ss(.05,.150,w)-1.9*u*u*ss(.04,.12,w)+.004,front:1,
   trim:(T,at)=>{for(let i=0;i<26;i++){const a=i/26*2*PI,[p,n]=at(a,.0105,.0022);T.push(...move(cone(.0042,.0125,STL),p,n))}
     // chain across the front
     const n=30,P=[...Array(n+1)].map((_,i)=>{const t=i/n*2-1,[p,m]=at(t*.80,.0285-.010*(1-t*t),.0050);return[p,m]});for(let i=0;i<n;i++){const[a,m]=P[i],b=P[i+1][0],c=mix3(a,b,.5),t=nz3(sub(b,a)),l=hypot(...sub(b,a))*.78,s=i%2?m:nz3(cr(t,m));T.push(...tube([...Array(13)].map((_,k)=>{const w=k/12*2*PI;return add(add(c,t,cos(w)*l),s,sin(w)*.0031)}),.00095,7,STL))}
     for(const a of[-.82,.82]){const[p,m]=at(a,.0285,.0024);T.push(...move(rivet(.0040,STL),p,m))}}});return L},
 /* a knitted beanie: deep ribs, a turned-up cuff, holes for the ears */
 beanie:(F,o)=>{const ax=.083,az=.100,top=.080,tl=-.16,ro=.03,O=[0,0,-.093],ct=cos(tl),st=sin(tl),cr_=cos(ro),sr=sin(ro),mn=ax,kn=H(o.c||'#22242a'),cf=H(o.k||'#7a0f16'),
   loc=(x,y,z)=>{const X=x-O[0],Y=y-O[1],Z=z-O[2],y1=Y*ct-Z*st,z1=Y*st+Z*ct;return[X*cr_-y1*sr,X*sr+y1*cr_,z1]},out=(u,h,w)=>{const X=u*cr_+h*sr,y1=-u*sr+h*cr_;return[O[0]+X,O[1]+y1*ct+w*st,O[2]-y1*st+w*ct]};
  // pulled down until the cuff meets the skull; at the back the skull has to stay under it, or its fur would lie on top
  for(O[1]=.18;O[1]>.02;O[1]-=.001){let q=0,b=0;for(let i=0;i<64;i++){const a=i/64*2*PI,x=sin(a),z=cos(a);if(abs(x)<.55&&F.sd(...out(x*(ax-.001),.0,z*(az-.001)))<-.002)q++;if(z<-.45&&abs(x)<.82)for(const h of[-.006,.012])if(F.sd(...out(x*(ax+.004),h,z*(az+.004)))<-.001)b++}if(q>3||b>1)break}
  const ribs=a=>pow(abs(sin(a*30)),.7),crn=(u,h,w)=>{const a=atan2(u/ax,w/az),H_=max(0,h-.012)/(top-.012),k=pow(pow(hypot(u/ax,w/az),2.3)+pow(H_,2.3),1/2.3)-1;return[k*mn*.9,a,H_]},
   parts=(x,y,z)=>{const[u,h,w]=loc(x,y,z),[d,a,q]=crn(u,h,w),fd=1-.75*ss(.75,1,q),sag=.0035*(vn(u*26+3,h*26,w*26)-.5)*2,dome=max(d-.0010-.0021*ribs(a)*fd+sag*ss(.3,.6,q),-h),rr=(hypot(u/ax,w/az)-1)*mix(ax,az,abs(w/az)),e=abs(h-.0125)-.0165,cu=hypot(max(0,abs(rr-.0052)-.0012-.0017*ribs(a)),max(0,e+.0028))-.0028;return[dome,cu,a,h]},
   f=(x,y,z)=>{const[d,c]=parts(x,y,z),q=min(d,c);if(q>.02)return q;const[u,,w]=loc(x,y,z);return max(q,(.0034-F.sd(x,y,z))-max(0,.04-abs(u))*3-max(0,-w-.045)*3)},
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
  const A=add(ax[1][0],ax[1][2],R0+.004),B=add(ax[-1][0],ax[-1][2],-R0-.004),N=84,Q=[],ta=atan2(A[0],A[2]+.1),tb=atan2(B[0],B[2]+.1)+2*PI;for(let i=0;i<=N;i++){const t=i/N,a=mix(ta,tb,t),y=mix(A[1],-.012,sin(t*PI)*.9);Q.push(F.hit([0,y,-.1],[sin(a),0,cos(a)],.0046,.24))}
  for(let k=0;k<8;k++)for(let i=1;i<N;i++)Q[i]=Q[i].map((v,j)=>(Q[i-1][j]+v*2+Q[i+1][j])/4);Q[0]=A;Q[N]=B;const M=Q.map((p,i)=>i<2?nz3(add(ax[1][1],ax[1][2],1.2)):i>N-2?nz3(add(ax[-1][1],ax[-1][2],-1.2)):F.gr(...p,.016));for(let k=0;k<6;k++)for(let i=1;i<N;i++)M[i]=nz3(M[i].map((v,j)=>M[i-1][j]+v*2+M[i+1][j]));T.push(...sweep(Q,M,band(.0185,.0026,.0008),LTH));
  for(const i of[7,N-7]){const p=add(Q[i],M[i],.0028),t=nz3(sub(Q[i+1],Q[i-1])),x=nz3(cr(M[i],t)),q=(a,b)=>add(add(p,x,a),t,b);T.push(...tube([q(-.0112,-.006),q(0,-.006),q(.0112,-.006),q(.0114,0),q(.0112,.006),q(0,.006),q(-.0112,.006),q(-.0114,0),q(-.0112,-.006),q(0,-.006)],.0014,10,fr))}
  return[poly(T,HEAD,lf,1),...T.pad]},
 /* googly eyes: two loose-pupilled plastic domes. The pupils are drawn and swung about by the skin shader (code 7) */
 googly:(F,o)=>{const L=[];for(const[q,r]of[[1,.0315],[-1,.0285]]){const e=F.eye[q>0?1:0],n=nz3([q*.30,.10,1]),X=nz3(cr([0,1,0],n)),Y=cr(n,X);let d=.0;for(;d<.07;d+=.001){let m=9;for(let i=0;i<24;i++)for(const k of[1,.6]){const a=i/24*2*PI;m=min(m,F.sd(...add(add(add(e,X,cos(a)*r*k),Y,sin(a)*r*k),n,d)))}if(m>.001)break}const c=add([e[0]+q*.003,e[1]+.004,e[2]],n,d),v=[],ix=[],U=56,J=20,wh=H('#f4f2ec');
   for(let j=0;j<=J;j++){const b=j/J,rr=j<3?r*(1-.06*pow(1-j/2,2)*(j<2?1:0)):r*cos((j-2)/(J-2)*PI/2),h=j<3?mix(-.010,.0045,j/2):.0045+r*.50*sin((j-2)/(J-2)*PI/2);for(let i=0;i<=U;i++){const a=i/U*2*PI,p=add(add(add(c,X,cos(a)*rr),Y,sin(a)*rr),n,h),k=j<3?[0,1]:[cos((j-2)/(J-2)*PI/2),sin((j-2)/(J-2)*PI/2)*2],m=nz3(add(add(X.map(w=>w*cos(a)*k[0]),Y,sin(a)*k[0]),n,j<3?.15:k[1]));v.push(...p,...m,...wh,0,7,0,1)}}
   for(let j=0;j<J;j++)for(let i=0;i<U;i++){const a=j*(U+1)+i;ix.push(a,a+1,a+U+2,a,a+U+2,a+U+1)}
   const M=pack(v,ix,HEAD,lf),f=new Float32Array(M.v);for(let k=0,j=0;j<=J;j++)for(let i=0;i<=U;i++,k++){const a=i/U*2*PI,rr=j<3?1.02:cos((j-2)/(J-2)*PI/2);f[k*18+12]=cos(a)*rr+(q>0?10:20);f[k*18+13]=sin(a)*rr;f[k*18+14]=0}
   L.push(M)}return L},
 /* half a skull: a cracked bone faceplate over brow, sockets and muzzle, the jaw left free to scream */
 skull:(F,o)=>{const[,ny,nzz]=F.nose,bone=H(o.c||'#d8ceb4'),dirt=H('#2a1d12'),E=F.eye,L=[],
   edge=(x,y,z)=>{const X=abs(x);// lower edge: along the lip, up across the cheekbone, over the brow
     const lo=ny-.012+.30*max(0,.03-z)*ss(.0,.05,X)*.0-.0,back=-.052+.35*max(0,y-.02)-.25*max(0,-.03-y),top=.082-1.6*X*X;return max(max(lo-y,back-z),y-top)},
   sock=(x,y,z)=>{let b=9;for(const q of[0,1]){const e=E[q],s=q?1:-1,u=(x-e[0])*s,v=y-e[1],a=.30,c=cos(a),n=sin(a),U=u*c+v*n,V=-u*n+v*c;b=min(b,hypot((U-.002)/.0265,V/.0195)-1)}return b},
   f=(x,y,z)=>{const s=F.sd(x,y,z);if(s>.045||z<-.10)return max(.02,s-.02);const X=abs(x),k=sock(x,y,z),np=hypot((x-0)/.0245,(y-ny-.001)/.0205,(z-nzz)/.032)-1;
     let h=.0082;h+=.0062*Math.exp(-pow((k-.22)/.20,2));h+=.0058*Math.exp(-pow((y+.030+.10*(X-.05))/.012,2))*ss(.045,.062,X);h+=.0052*Math.exp(-X*X/.00016)*ss(-.02,.02,y)*ss(.09,.05,y);h-=.0032*Math.exp(-X*X/.0000035)*(z>.0?1:.7);h+=.0022*(vn(x*70,y*70,z*70)-.5)*2;
     // hollows at the temples and beside the nose
     h-=.0036*Math.exp(-(pow((X-.030)/.010,2)+pow((y+.034)/.014,2)))*(z>.0?1:0);
     const cr1=ridge(x*26+3,y*26,z*26+1);h-=.0050*ss(.93,.995,cr1)*ss(.35,.7,vn(x*12,y*12,z*12+4));
     let q=max(s-h,-(s-.0022));q=max(q,edge(x,y,z)-.0016*(vn(x*160,y*160,z*160)-.5));q=sx(q,-k*.021,.004);q=sx(q,-np*.020,.003);return q*.85},
   lit=(x,y,z)=>{const s=F.sd(x,y,z),k=sock(x,y,z),c1=ss(.90,.99,ridge(x*26+3,y*26,z*26+1))*ss(.35,.7,vn(x*12,y*12,z*12+4)),g=.80+.35*vn(x*45,y*45,z*45)+.12*(vn(x*260,y*260,z*260)-.5),d=cl(c1*.95+.75*ss(.16,.0,k)+.55*ss(.0062,.0035,s)+.35*ss(.62,.85,vn(x*30+7,y*30,z*30)));return[...bone.map((v,i)=>mix(v*g,dirt[i]*g,d)),0,1.62,0]};
  L.push(net([-.115,ny-.03,-.10,.115,.095,.115],.0017,f,lit,HEAD,{local:lf,occ:(x,y,z)=>min(f(x,y,z),F.sd(x,y,z))}));
  // teeth along the lip: a pair of long canines, then smaller ones running back
  const T=[],tk=hard('#e2d8bd',.42),tr_=hard('#8a7450',.6);for(const q of[1,-1])for(const[x,z,l,w]of[[.0075,nzz-.004,.009,.0028],[.0175,nzz-.010,.024,.0048],[.0270,nzz-.022,.011,.0036],[.0335,nzz-.034,.013,.0040],[.0400,nzz-.047,.012,.0040],[.0465,nzz-.060,.010,.0038]]){const p=F.hit([0,ny-.010,z-.02],[q*x,0,.02+(z>nzz-.012?.01:0)],.0058,.2);const n=[8,6,4,2,0];T.push(...tube(crv([add(p,[0,.004,0]),p,add(p,[q*.0004,-l*.55,.0015]),add(p,[-q*.0010,-l,-.0010])],12),u=>w*pow(max(0,1-u*u*.97),.75)+.0002,12,u=>u<.3?tr_:tk))}
  L.push(poly(T,HEAD,lf,1));
  // leather thongs tie it on behind the head
  const S_=[];for(const y0 of[.048,-.028]){const N=70,Q=[];for(let i=0;i<=N;i++){const a=.95+i/N*(2*PI-1.9);Q.push(F.hit([0,mix(y0,y0*.4-.006,sin(i/N*PI)),-.1],[sin(a),0,cos(a)],.0036,.24))}for(let k=0;k<7;k++)for(let i=1;i<N;i++)Q[i]=Q[i].map((v,j)=>(Q[i-1][j]+v*2+Q[i+1][j])/4);const M=Q.map(p=>F.gr(...p,.014));for(let k=0;k<4;k++)for(let i=1;i<N;i++)M[i]=nz3(M[i].map((v,j)=>M[i-1][j]+v*2+M[i+1][j]));S_.push(...sweep(Q,M,band(.0085,.0024,.0007),LTH));for(const i of[1,N-1])S_.push(...move(rivet(.0040,DRK),add(Q[i],M[i],.0030),M[i]))}
  L.push(poly(S_,HEAD,lf,1));return L},
 /* a ring through the nose and studs over the brow */
 pierce:(F,o)=>{const k=metal(o.c||'#c3c6cc',.2),T=[],[,ny,nzz]=F.nose,c=[0,ny-.0125,nzz-.001],r=.0098,P=[];let z=c[2];while(F.sd(0,ny-.012,z)>-.001&&z>.02)z-=.001;c[2]=z+.0035;for(let i=0;i<=30;i++){const a=-PI/2+.42+i/30*(2*PI-.84);P.push([cos(a)*r*.98,c[1]-.0035+sin(a)*r,c[2]+.0015-.0035*sin(a)])}T.push(...tube(P,.00165,12,k));const ball=r=>lath([[0,-r],[r*.5,-r*.866],[r*.866,-r*.5],[r,0],[r*.866,r*.5],[r*.5,r*.866],[0,r]],16,k);for(const p of[P[0],P[30]])T.push(...move(ball(.0030),p,[0,1,0]));
  const e=F.eye[1];for(const[x,y]of[[.012,.022],[.022,.0195]]){for(const dy of[.0055,-.0055]){const p=F.hit([e[0]*.4,e[1]+y+dy,-.08],[e[0]*.6+x,0,.09],.0026,.2);T.push(...move(ball(.0029),p,[0,1,0]))}}return[poly(T,HEAD,lf,1)]},
 /* rings through the rim of the ear */
 rings:(F,o)=>{const k=metal(o.c||'#b9bcc2',.22),L=[];for(const q of[1,-1]){const T=[],ys=q>0?[.42,.56,.7]:[.5];let ty=0;for(let y=.08;y<.25;y+=.002)for(let x=.03;x<.14;x+=.004)for(let z=-.13;z<-.03;z+=.004)if(F.sd(x*q,y,z)<0)ty=max(ty,y);
   const by=.085,edge=y=>{let b=null;for(let z=-.14;z<-.02;z+=.002)for(let x=.17;x>.03;x-=.001)if(F.sd(x*q,y,z)<0){if(!b||x>b[0])b=[x,y,z];break}return b&&[b[0]*q,b[1],b[2]]};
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
// strands are shuffled so that any first part is an even sample; several coats are dealt together to keep it so
const deal=L=>{const n=L.map(b=>b.byteLength/52),N=n.reduce((a,b)=>a+b,0),o=new Uint8Array(N*52),k=n.map(()=>0);for(let i=0;i<N;i++){let b=0,m=9;for(let j=0;j<L.length;j++){const q=k[j]<n[j]?(k[j]+.5)/n[j]:9;if(q<m){m=q;b=j}}o.set(new Uint8Array(L[b],k[b]++*52,52),i*52)}return o.buffer};
R.snap=o=>{if(o.m==='pads')return PADS(o.set,o);const F=fit(o.set),L=PIECE[o.m](F,o).filter(Boolean),a=F.yaw*PI/180,co=cos(a),si=sin(a),H_=[];for(const M of L){F.put(M);const f=M.fur;if(!f)continue;
  // combs are written in the head's frame
  const wrap=g=>g&&((x,y,z,...r)=>{x-=F.o[0];y-=F.o[1];z-=F.o[2];const e=r.length>1?[co*r[0]-si*r[2],r[1],si*r[0]+co*r[2]]:r,q=g(co*x-si*z,y,si*x+co*z,...e);return Array.isArray(q)?[co*q[0]+si*q[2],q[1],-si*q[0]+co*q[2]]:q});H_.push(hair(M,{...f,comb:wrap(f.comb),lift:wrap(f.lift),stiff:wrap(f.stiff)}))}
 const q=glue(L);if(H_.length)q.h=deal(H_);return q};
return S}
