/* ----- snap-on gear for the Tripo skins: each piece is sculpted against the real head (HEADFIT, a distance grid of the groomed skull), so one design fits every animal -----
   Built in the head's own frame: origin midway between the eyes, +x the character's left, +y up, +z where the face points. Everything hangs on one bone.
   Material code (what the skin shader reads): M.x = 1 + roughness for hard things, 3 for leather and cloth; the tint slot says which: 1 metal, .784 leather, 0 the rest. */
function SCULPT_SNAP(S){const{R,net,poly,glue,ell,bx,su,sx,cl,ss,mix,vn,ridge,H,lath,brick,tube,move,nz3,cr,cap}=S,{abs,min,max,sin,cos,PI,sqrt,hypot,pow,atan2,floor}=Math;
const FITS={},fit=k=>FITS[k]??=(()=>{const F=HEADFIT[k],b=atob(F.d),D=new Int8Array(b.length);for(let i=0;i<b.length;i++)D[i]=b.charCodeAt(i);const[nx,ny,nz]=F.n,[lx,ly,lz]=F.lo,h=F.h,at=(i,j,k)=>D[i+nx*(j+ny*k)];
 // distance to the bare head, metres (exact near it, flat beyond 4 cm)
 const sd=(x,y,z)=>{let u=(x-lx)/h,v=(y-ly)/h,w=(z-lz)/h;const U=cl(u,0,nx-1.001),V=cl(v,0,ny-1.001),W=cl(w,0,nz-1.001),o=hypot(u-U,v-V,w-W)*h,i=floor(U),j=floor(V),k=floor(W);u=U-i;v=V-j;w=W-k;const g=(a,b,c)=>at(i+a,j+b,k+c);return mix(mix(mix(g(0,0,0),g(1,0,0),u),mix(g(0,1,0),g(1,1,0),u),v),mix(mix(g(0,0,1),g(1,0,1),u),mix(g(0,1,1),g(1,1,1),u),v),w)*.04/127+o};
 const gr=(x,y,z,e=.007)=>nz3([sd(x+e,y,z)-sd(x-e,y,z),sd(x,y+e,z)-sd(x,y-e,z),sd(x,y,z+e)-sd(x,y,z-e)]);
 // slide a point along the head's slope until it floats d above the skin
 const lift=(p,d,n=14)=>{let q=p.slice();for(let i=0;i<n;i++){const s=sd(...q),g=gr(...q);q=q.map((v,k)=>v+g[k]*(d-s)*.8)}return q};
 // from outside, along a ray leaving c: the first place d above the skin
 const hit=(c,dir,d=0,far=.26)=>{dir=nz3(dir);for(let t=far;t>0;t-=.002){const p=c.map((v,k)=>v+dir[k]*t);if(sd(...p)<d)return c.map((v,k)=>v+dir[k]*(t+.001))}return c};
 const a=F.yaw*PI/180,co=cos(a),si=sin(a);return{...F,sd,gr,lift,hit,put:q=>{const f=new Float32Array(q.v);for(let i=0;i<f.length;i+=18){const x=f[i],z=f[i+2],n=f[i+3],m=f[i+5];f[i]=co*x+si*z+F.o[0];f[i+1]+=F.o[1];f[i+2]=-si*x+co*z+F.o[2];f[i+3]=co*n+si*m;f[i+5]=-si*n+co*m}return q}}})();
const metal=(h,r=.3)=>[...H(h),1,1+r,0],hard=(h,r=.4,e=0)=>[...H(h),0,1+r,e],leather=h=>[...H(h),.784,3,0],lf=()=>[-1,-1,0],HEAD=()=>[[3,1]],
 STL=metal('#b4b7bd',.3),DRK=metal('#4c4f56',.38),GLD=metal('#c79a56',.32),LTH=leather('#241d1b'),sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],add=(a,b,k=1)=>[a[0]+b[0]*k,a[1]+b[1]*k,a[2]+b[2]*k],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
// a closed solid whose triangles face inward is turned right side out
const solid=T=>{let v=0;const o=T[0][0];for(const t of T){const[a,b,c]=[0,1,2].map(i=>sub(t[i],o));v+=dot(a,cr(b,c))}return v<0?T.map(t=>[t[0],t[2],t[1],t[3]]):T};
// sweep a closed outline [[across, out],...] along points with a normal at each: straps, bands
const sweep=(P,N,sec,k,o={})=>{const T=[],n=P.length,m=sec.length,A=P.map((p,i)=>{const a=P[o.loop?(i+n-1)%n:max(0,i-1)],b=P[o.loop?(i+1)%n:min(n-1,i+1)],t=nz3(sub(b,a)),x=nz3(cr(N[i],t)),y=cr(t,x),s=typeof o.w==='function'?o.w(i/(n-1)):1;return sec.map(([u,v])=>add(add(p,x,u*s),y,v))}),K=j=>typeof k==='function'?k(j):k;
 for(let i=0;i<(o.loop?n:n-1);i++)for(let j=0;j<m;j++){const a=A[i][j],b=A[i][(j+1)%m],c=A[(i+1)%n][(j+1)%m],d=A[(i+1)%n][j];T.push([a,b,c,K(j)],[a,c,d,K(j)])}
 if(!o.loop)for(const[i,s]of[[0,1],[n-1,-1]])for(let j=1;j<m-1;j++)T.push(s>0?[A[i][0],A[i][j+1],A[i][j],K(j)]:[A[i][0],A[i][j],A[i][j+1],K(j)]);return solid(T)};
const band=(w,t,r=.0009)=>{const a=w/2;return[[-a,0],[a,0],[a,t-r],[a-r,t],[-a+r,t],[-a,t-r]]},
 // a domed rivet and a cone stud, turned on a fine lathe
 rivet=(r,k=STL)=>lath([[r*1.25,-.002],[r*1.25,.0004],[r*1.12,.0009],[r,.0010],[r*.93,r*.42],[r*.72,r*.72],[r*.38,r*.93],[0,r]],20,k),cone=(r,l,k=STL)=>lath([[r*1.3,-.002],[r*1.3,.0008],[r*1.05,.0016],[r*.96,.002],[r*.5,l*.55],[r*.13,l*.95],[0,l]],20,k);
const crv=(Q,n)=>{const o=[];for(let i=0;i<=n;i++){const u=i/n*(Q.length-1),j=min(Q.length-2,floor(u)),t=u-j,a=Q[max(0,j-1)],b=Q[j],d=Q[j+1],e=Q[min(Q.length-1,j+2)];o.push(b.map((_,k)=>.5*(2*b[k]+(d[k]-a[k])*t+(2*a[k]-5*b[k]+4*d[k]-e[k])*t*t+(3*b[k]-a[k]-3*d[k]+e[k])*t*t*t)))}return o};
const PIECE={
 /* aviators: wire rims, a double bridge over the muzzle, arms that vanish into the cheek fur */
 aviator:(F,o)=>{const fr=metal(o.c||'#c79a56',.24),T=[],G=[],out=[...Array(56)].map((_,i)=>{const a=i/56*2*PI,c=cos(a),s=sin(a),r=1/pow(pow(abs(c),2.5)+pow(abs(s),2.5),1/2.5);let x=c*r*.0315,y=s*r*.0255;if(s<0){x+=.0055*s*s;y*=1.12;if(c<0)x+=.0075*s*s*-c*1.3}return[x,y]});
  let dz=-.01;const at=(q,u,v,b=0)=>{const wr=.3,tl=-.12,x=u*q,z0=-(u*u+v*v)*4.2+b,X=x*cos(wr)+q*z0*sin(wr)*1,Z=-abs(0)+z0*cos(wr)-u*sin(wr);return[q*.0405+X,.0015+v*cos(tl)-Z*sin(tl)*.0,Z+v*sin(-tl)*1+dz]};
  for(;dz<.05;dz+=.001){let m=9;for(const[u,v]of out)for(const q of[1,-1])m=min(m,F.sd(...at(q,u,v)));for(const[u,v]of out)for(const q of[1,-1])m=min(m,F.sd(...at(q,u*.5,v*.5)));if(m>.0032)break}
  for(const q of[1,-1]){const L=out.map(([u,v])=>at(q,u,v));T.push(...tube([...L,L[0],L[1]],.00125,10,fr));
   // the lens: a shallow dish in two skins, tinted darker toward the top
   for(const[b,s]of[[.0006,1],[-.0006,-1]])for(let i=0;i<56;i++)for(let j=0;j<10;j++){const r0=j/10,r1=(j+1)/10,P=(k,r)=>{const e=out[k%56];return at(q,e[0]*r,e[1]*r,b)},A=P(i,r0),B=P(i+1,r0),C=P(i+1,r1),D=P(i,r1),k=hard(o.l||'#120d0a',.05),f=s*q>0;if(j)G.push(f?[A,C,B,k]:[A,B,C,k]);G.push(f?[A,D,C,k]:[A,C,D,k])}
   // hinge and arm
   const h=at(q,.0315,.009),a=[h];for(let i=1;i<=14;i++){const t=i/14;a.push(F.lift([q*mix(abs(h[0]),.1,min(1,t*1.3)),mix(h[1],-.004,t),mix(h[2],-.13,t)],mix(.0045,.001,t)))}const S_=a.map((p,i)=>i<1||i>13?p:[0,1,2].map(k=>(a[i-1][k]+p[k]*2+a[i+1][k])/4)),pth=crv(S_,40);T.push(...tube(pth,.0013,10,fr));G.push(...move(brick(.0024,.0042,.0032,.0007,fr),h,sub(S_[2],S_[0]),[0,1,0]))}
  const b1=at(1,-.0275,.0125),b2=at(1,-.0305,.003),arc=(p,up)=>{const n=16,L=[];for(let i=0;i<=n;i++){const t=i/n*2-1,x=-t*p[0],l=[x,p[1]+up*(1-t*t),p[2]+.004*(1-t*t)];const s=F.sd(...l);L.push(s<.004?[l[0],l[1]+(.004-s)*.8,l[2]+(.004-s)*.8]:l)}return L};T.push(...tube(arc(b1,.0015),.0012,10,fr),...tube(arc(b2,.0045),.0013,10,fr));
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
 /* a plated jaw guard: hammered steel over the muzzle, a row of fangs, straps round the back of the head */
 grinder:(F,o)=>{const nz=F.nose,[,ny,nzz]=nz,mc=H(o.c||'#8d9097'),rim=(x,y,z)=>{const X=abs(x);
   // inside the plate: below the bridge line, behind the nose, in front of the cheek line, above the throat
   const topl=y-mix(ny+.012,-.034,ss(nzz-.02,-.012,z))-0,nose=.0275-hypot(x*.95,(y-ny-.001)*1.02,(z-nzz-.001)*.9),back=-.022-.55*(y+.06)-z,bot=ny-.062-y;return max(topl,nose,back,bot)},
   f=(x,y,z)=>{const s=F.sd(x,y,z),e=rim(x,y,z);if(s>.03||s<-.02||e>.03)return max(abs(s-.007)-.002,e*.8);const lip=.0016*ss(.0055,.0035,abs(e+.0035)),X=abs(x);let d=max(abs(s-.0065-.0006*(vn(x*90,y*90,z*90)-.5))-.0019-lip,e*.8);
    // breathing slots along each side
    for(let i=0;i<4;i++){const zc=.004+i*.0125,q=max(abs(z-zc+.25*(y-ny+.004))-.0019,abs(y-(ny+.0+.0))-.0075);if(X>.012)d=max(d,-q)}return d},L=[];
  L.push(net([-.085,ny-.075,-.06,.085,.0,nzz+.03],.0016,f,(x,y,z)=>{const e=rim(x,y,z),w=.72+.5*vn(x*70,y*70,z*70),k=e>-.007?1.25:w;return[...mc.map(v=>v*k),1,1+(e>-.007?.2:.34)+.08*vn(x*30,y*30,z*30),0]},HEAD,{local:lf}));
  const T=[],up=(x,y,z,d=.0095)=>F.lift([x,y,z],d);
  for(const q of[1,-1]){for(let i=0;i<6;i++){const z=-.004+i*.0118,y=ny-.0235-.0006*i,p=F.hit([0,y,z-.01],[q,-.12,.12+.09*i],.0085,.12),g=F.gr(...p,.009),dn=i%2;T.push(...move(cone(.0036,.0155+.004*(dn?0:1),STL),p,nz3(add(g,[0,dn?.5:-.5,0]))))}
   for(const[y,z]of[[-.047,-.002],[-.079,.014],[-.1,.026]]){const p=F.hit([0,ny+.058+y,z-.012],[q,0,.05],.0098,.12);T.push(...move(rivet(.0027,DRK),p,F.gr(...p,.009)))}
   // strap: from the back edge of the plate, under the ear, round to the nape
   const P=[];for(let i=0;i<=34;i++){const t=i/34,a=mix(.98,-PI/2-.02,t),y=mix(-.05,.012,ss(.1,.85,t)),c=[0,y,-.1];P.push(F.hit(c,[q*cos(a),0,sin(a)],mix(.0095,.0115,ss(.05,.3,t))-.0045*ss(.4,.8,t),.22))}for(let k=0;k<8;k++)for(let i=1;i<34;i++)P[i]=P[i].map((v,j)=>(P[i-1][j]+v*2+P[i+1][j])/4);P[34][0]=0;const N=P.map(p=>F.gr(...p,.014));N[34]=nz3([0,N[34][1],N[34][2]]);T.push(...sweep(P,N,band(.017,.0034),LTH));
   // roller buckle where the two halves meet at the nape
   if(q>0){const b=add(P[34],N[34],.0042),fr=[],up=nz3(cr(N[34],[1,0,0])),c=(x,y)=>add(add(b,[1,0,0],x),up,y);for(const[x0,y0,x1,y1]of[[-.011,-.0125,.011,-.0125],[.011,-.0125,.011,.0125],[.011,.0125,-.011,.0125],[-.011,.0125,-.011,-.0125]])fr.push(...tube([c(x0,y0),c((x0+x1)/2,(y0+y1)/2),c(x1,y1)],.0021,12,STL),...move(lath([[0,-.0021],[.0015,-.0015],[.0021,0],[.0015,.0015],[0,.0021]],12,STL),c(x0,y0),N[34]));fr.push(...tube([c(-.012,0),add(c(0,0),N[34],.0016),c(.013,0)],.0015,10,STL));T.push(...fr)}for(const i of[1,3,9,12,15]){const p=add(P[i],N[i],.0034);T.push(...move(rivet(.0023,STL),p,N[i]))}}
  return[...L,poly(T,HEAD,lf,1)]},
 /* rings through the rim of the ear */
 rings:(F,o)=>{const k=metal(o.c||'#b9bcc2',.22),L=[];for(const q of[1,-1]){const T=[],ys=q>0?[.42,.56,.7]:[.5];let ty=0;for(let y=.08;y<.25;y+=.002)for(let x=.03;x<.14;x+=.004)for(let z=-.13;z<-.03;z+=.004)if(F.sd(x*q,y,z)<0)ty=max(ty,y);
   const by=.085,edge=y=>{let b=null;for(let z=-.14;z<-.02;z+=.002)for(let x=.17;x>.03;x-=.001)if(F.sd(x*q,y,z)<0){if(!b||x>b[0])b=[x,y,z];break}return b&&[b[0]*q,b[1],b[2]]};
   ys.forEach((t,i)=>{const y=mix(by,ty,t),e=edge(y),e1=edge(y+.008),e0=edge(y-.008);if(!e||!e1||!e0)return;const tg=nz3(sub(e1,e0)),r=.0132-.0016*i,o_=nz3(cr(tg,F.gr(...add(e,[-q*.006,0,0]),.006)).map(v=>v)),out=o_[0]*q>0?o_:o_.map(v=>-v),c=add(e,out,-.0005),z=cr(tg,out),pts=[];for(let j=0;j<=40;j++){const a=j/40*2*PI;pts.push(add(add(c,out,cos(a)*r),z,sin(a)*r))}T.push(...tube([...pts,pts[1]],.0019,12,k),...move(lath([[0,-.0037],[.0022,-.003],[.0035,-.0011],[.0035,.0011],[.0022,.003],[0,.0037]],14,k),add(c,out,r),tg))});if(T.length)L.push(poly(T,()=>[[q>0?17:18,1]],lf,1))}return L}};
R.snap=o=>{const F=fit(o.set);return F.put(glue(PIECE[o.m](F,o)))};
return S}
