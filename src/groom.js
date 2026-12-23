/* ---------- grooming: turns a sculpted skin into a coat of real hair over cloth and leather ----------
   Tripo sculpts fur as thick solid clumps, which reads as a clay figurine. This runs once per skin, in a worker:
   it finds the fur, melts the clumps back to a smooth pelt, and grows hairs on it in the layout the strand shader reads (hairVao).
   It also hands the skin shader what a flat texture can't: which material each vertex is, how sheltered or worn it is,
   and a clean colour per vertex. (The texture is thousands of scattered scraps, so from a distance its mipmaps smear fur, leather and
   metal into one muddy colour; the shader fades to the vertex colour instead.)
   Written as one self-contained function so its source can be handed to the worker. */
const GROOM=()=>{
 const{min,max,abs,sqrt,hypot,floor,round,imul}=Math,cl=(v,a=0,b=1)=>v<a?a:v>b?b:v,ss=(a,b,x)=>{const t=cl((x-a)/(b-a));return t*t*(3-2*t)},nz=v=>{const l=hypot(v[0],v[1],v[2])||1;return[v[0]/l,v[1]/l,v[2]/l]},mix=(a,b,t)=>a+(b-a)*t;
 const NT=new Float32Array(32768);{let s=9;for(let i=0;i<32768;i++){s=imul(s^s>>>15,1|s)+0x6D2B79F5|0;NT[i]=((s^s>>>14)>>>0)/4294967296}}
 const at=(x,y,z)=>NT[(x&31)+((y&31)<<5)+((z&31)<<10)],vn=(x,y,z)=>{const X=floor(x),Y=floor(y),Z=floor(z);let a=x-X,b=y-Y,c=z-Z;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);return mix(mix(mix(at(X,Y,Z),at(X+1,Y,Z),a),mix(at(X,Y+1,Z),at(X+1,Y+1,Z),a),b),mix(mix(at(X,Y,Z+1),at(X+1,Y,Z+1),a),mix(at(X,Y+1,Z+1),at(X+1,Y+1,Z+1),a),b),c)};
 // o: {pos,nrm,uv,jt,wt,idx,names,rest,zone,px,pw,ph,c}   c = this skin's entry in GROOMS   px = base colour pixels (RGBA)
 const run=o=>{const{pos,uv,jt,wt,idx,names,rest,zone,px,pw,ph,c}=o,N=pos.length/3,J=n=>names.indexOf(n),hd=n=>rest[J(n)];
  /* weld: the file splits vertices along texture seams, and a hair or a smoothing pass must not see those cuts */
  const id=new Int32Array(N),H=new Map();let M=0;for(let i=0;i<N;i++){const k=round(pos[i*3]*2e4)+','+round(pos[i*3+1]*2e4)+','+round(pos[i*3+2]*2e4);let j=H.get(k);if(j===undefined)H.set(k,j=M++);id[i]=j}
  const P=new Float32Array(M*3),rep=new Int32Array(M);for(let i=0;i<N;i++){const j=id[i];rep[j]=i;P[j*3]=pos[i*3];P[j*3+1]=pos[i*3+1];P[j*3+2]=pos[i*3+2]}
  const T=idx.length/3,I=new Int32Array(T*3);for(let i=0;i<T*3;i++)I[i]=id[idx[i]];
  const st=new Int32Array(M+1);for(let i=0;i<T*3;i++)st[I[i]+1]+=2;for(let i=0;i<M;i++)st[i+1]+=st[i];const nb=new Int32Array(st[M]),f=st.slice();for(let t=0;t<T*3;t+=3){const a=I[t],b=I[t+1],d=I[t+2];nb[f[a]++]=b;nb[f[a]++]=d;nb[f[b]++]=a;nb[f[b]++]=d;nb[f[d]++]=a;nb[f[d]++]=b}
  // neighbour averaging on n-component data; k = strength per vertex (or none)
  const smooth=(A,n,it,k)=>{let a=A,b=new Float32Array(A.length);for(;it-->0;){for(let i=0;i<M;i++){const s=st[i],e=st[i+1],w=k?k[i]:.6;if(w<=0||e===s){for(let q=0;q<n;q++)b[i*n+q]=a[i*n+q];continue}for(let q=0;q<n;q++){let v=0;for(let j=s;j<e;j++)v+=a[nb[j]*n+q];b[i*n+q]=a[i*n+q]*(1-w)+v/(e-s)*w}}const t=a;a=b;b=t===A?new Float32Array(A.length):t}return a};
  const normals=p=>{const n=new Float32Array(M*3);for(let t=0;t<T*3;t+=3){const a=I[t]*3,b=I[t+1]*3,d=I[t+2]*3,ux=p[b]-p[a],uy=p[b+1]-p[a+1],uz=p[b+2]-p[a+2],vx=p[d]-p[a],vy=p[d+1]-p[a+1],vz=p[d+2]-p[a+2],x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx;for(const q of[a,b,d]){n[q]+=x;n[q+1]+=y;n[q+2]+=z}}for(let i=0;i<M*3;i+=3){const l=hypot(n[i],n[i+1],n[i+2])||1;n[i]/=l;n[i+1]/=l;n[i+2]/=l}return n};
  /* colour per vertex, linear light: averaged from inside each triangle so it never picks up a neighbouring scrap of the texture */
  const L=new Float32Array(256);for(let i=0;i<256;i++)L[i]=(i/255)**2.2;let V=new Float32Array(M*3);const vw=new Float32Array(M);
  for(let t=0;t<T*3;t+=3){const a=idx[t]*2,b=idx[t+1]*2,d=idx[t+2]*2;for(let k=0;k<3;k++){const r=0,q=0;let R=0,G=0,B=0;for(const w of[.66,.5]){const o_=(1-w)/2,wa=k===0?w:o_,wb=k===1?w:o_,wc=k===2?w:o_,X=cl(floor((uv[a]*wa+uv[b]*wb+uv[d]*wc)*pw),0,pw-1),Y=cl(floor((uv[a+1]*wa+uv[b+1]*wb+uv[d+1]*wc)*ph),0,ph-1),s=(Y*pw+X)*4;R+=L[px[s]];G+=L[px[s+1]];B+=L[px[s+2]]}const j=I[t+k];V[j*3]+=R;V[j*3+1]+=G;V[j*3+2]+=B;vw[j]+=2}}
  for(let i=0;i<M;i++)for(let k=0;k<3;k++)V[i*3+k]/=vw[i]||1;
  if(o.t0)for(let i=o.t0;i<N;i++)for(let k=0;k<3;k++)V[id[i]*3+k]=o.tc[(i-o.t0)*3+k];
  /* what is fur? the head, the tail, and warm or pale skin showing at the throat, forearms and ankles */
  const kind=names.map(x=>/^(head|jaw|ear)/.test(x)?1:/^tail/.test(x)?2:/^(upper_arm|forearm|hand)/.test(x)?3:/^(spine|chest|shoulder|neck)/.test(x)?4:/^(thigh|shin|foot)/.test(x)?6:5),W=new Float32Array(M*7),zc=new Float32Array(M),zj=new Float32Array(M);
  for(let j=0;j<M;j++){const i=rep[j];for(let k=0;k<4;k++)W[j*7+kind[jt[i*4+k]]]+=wt[i*4+k];zc[j]=zone[i*2];zj[j]=zone[i*2+1]}
  const seg=(p,a,b)=>{const d=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],l=d[0]*d[0]+d[1]*d[1]+d[2]*d[2]||1,t=((p[0]-a[0])*d[0]+(p[1]-a[1])*d[1]+(p[2]-a[2])*d[2])/l;return[t,nz(d)]};
  const head=hd('head'),neck=hd('neck'),nose=c.nose,arm=['L','R'].map(s=>[hd('forearm.'+s),hd('hand.'+s)]),TJ=[0,1,2,3].map(i=>hd('tail.'+i));let F=new Float32Array(M);const tl=new Float32Array(M),tdist=(x,y,z)=>{let bd=9;for(let i=0;i<3;i++){const t=cl(seg([x,y,z],TJ[i],TJ[i+1])[0]);bd=min(bd,hypot(x-mix(TJ[i][0],TJ[i+1][0],t),y-mix(TJ[i][1],TJ[i+1][1],t),z-mix(TJ[i][2],TJ[i+1][2],t)))}return bd};const Vs=smooth(V,3,3);
  for(let j=0;j<M;j++){const x=P[j*3],y=P[j*3+1],z=P[j*3+2],r=Vs[j*3],g=Vs[j*3+1],b=Vs[j*3+2],l=r*.3+g*.59+b*.11,mx=max(r,g,b)+1e-4,mn=min(r,g,b),sat=(mx-mn)/mx,w=j*7,warm=ss(.012,.05,g-b)*ss(.05,.1,l),orange=c.atlas&&!c.grey?ss(.045,.09,(g-b)/mx)*ss(.6,.75,sat)*ss(.03,.06,l):0,red=ss(.62,.75,1-g/mx)*ss(.6,.4,abs(g-b)/mx*3)*(1-orange);let q=0;
   // collar and bandana share the head's bones low down: only light, un-red parts count there
   const lowk=ss(c.collar+.05,c.collar+.02,y+(z-head[2])*c.slope),pale=ss(.05,.11,l)*(1-red);
   // a grey coat has no strong colour in it: anything rusty near the collar is trim
   q=max(q,W[w+1]*(1-lowk*(1-pale))*(c.grey?1-ss(.5,.66,sat)*ss(c.collar+.13,c.collar+.08,y):1));tl[j]=W[w+1]<.3?ss(.32,.25,tdist(x,y,z))*ss(TJ[0][2]+.045,TJ[0][2]+.01,z)*ss(.25,.45,W[w+2]+(W[w+5]>.3?ss(TJ[0][1]+.1,TJ[0][1]+.06,y)*ss(.09,.06,abs(x))*(warm>.4||c.tailAll?1:.0):0)-W[w+6]*1.2):0;q=max(q,tl[j]);
   if(W[w+4]>.3&&y>neck[1]-.02&&z>neck[2]&&abs(x)<.075)q=max(q,ss(.1,.17,l)*(1-red)*ss(.75,.6,sat)*ss(c.throat-.012,c.throat+.012,y));
   if(W[w+1]+W[w+4]>.6&&abs(x)<.11)q=max(q,orange*ss(c.throat-.005,c.throat+.015,y));
   if(W[w+3]>.5){q=max(q,ss(c.cuff[0]-.008,c.cuff[0]+.008,y)*ss(c.cuff[1]+.008,c.cuff[1]-.008,y)*max(warm*ss(.07,.12,l),c.grey?ss(.03,.06,l):ss(.1,.17,l),c.atlas?ss(.72,.85,sat)*ss(.03,.06,l):0))}
   if(W[w+6]>.6&&y>.13&&tl[j]<.1)q=max(q,c.grey?ss(.018,.045,l)*ss(c.boot,c.boot+.01,y)*ss(c.ankle+.01,c.ankle-.004,y):ss(.18,.35,sat)*(y<c.ankle?ss(.022,.05,l)*(c.atlas?ss(.5,.7,sat):1)*ss(c.boot,c.boot+.012,y):c.knee&&y<.56?ss(.004,.02,g-b)*ss(.09,.15,l)*ss(.35,.5,sat):0));
   F[j]=q}
  // the tail's underside is bound partly to the legs, and its root to the hips and painted a deep shadowed red: follow the fur outward from the part that is surely tail
  {const Qe=[];for(let j=0;j<M;j++)if(tl[j]>.6)Qe.push(j);while(Qe.length){const j=Qe.pop();for(let k=st[j];k<st[j+1];k++){const i=nb[k];if(tl[i]>.6||W[i*7+1]>.1||W[i*7+3]>.1)continue;const l=Vs[i*3]*.3+Vs[i*3+1]*.59+Vs[i*3+2]*.11;const dt=tdist(P[i*3],P[i*3+1],P[i*3+2]),root=dt<.17&&P[i*3+2]<TJ[0][2]+.012&&W[i*7+6]<.15&&Vs[i*3]>.02&&Vs[i*3+1]<Vs[i*3]*.13;if((l>.075&&dt<.3||root)&&P[i*3+1]>.3){tl[i]=1;F[i]=1;Qe.push(i)}}}}
  if(o.t0)for(let i=o.t0;i<N;i++)F[id[i]]=tl[id[i]]=i<o.t1?1:0;
  // pieces built by hand (a new tail, chain links, studs) are known by their size: c.parts = {vertex count: 'fur' or 'metal'}
  const Mt=new Uint8Array(M);if(c.parts){const up=Int32Array.from({length:M},(_,i)=>i),root=i=>{while(up[i]!==i)i=up[i]=up[up[i]];return i},n=new Int32Array(M);for(let i=0;i<idx.length;i+=3){const a=root(id[idx[i]]);up[root(id[idx[i+1]])]=a;up[root(id[idx[i+2]])]=root(a)}
   for(let j=0;j<M;j++)n[root(j)]++;for(let j=0;j<M;j++){const k=c.parts[n[root(j)]];if(k==='fur')F[j]=tl[j]=1;if(k==='metal'){F[j]=tl[j]=0;Mt[j]=1}}}
  // a tail the generator left hollow or torn is replaced: the scraps come off and a clean, closed one takes their place
  else if(c.tail){const C=c.tail,E=[C.root,...TJ.slice(1)],e=nz([E[3][0]-E[2][0],E[3][1]-E[2][1],E[3][2]-E[2][2]]);E.push(E[3].map((v,i)=>v+e[i]*C.ext));const ix=[];for(let t=0;t<T*3;t+=3){let k=0;for(let q=0;q<3;q++){const j=I[t+q],x=P[j*3],y=P[j*3+1],z=P[j*3+2];if(tl[j]>.3||z<C.back&&y>.3&&abs(x)<C.half&&tdist(x,y,z)<.34||z<.1&&y>.4&&y<C.from[1]-.17&&abs(x)<.075||z<.06&&y>.52&&y<C.from[1]-.17&&abs(x)<.2||z<.1&&y>=C.from[1]-.17&&y<C.from[1]+.04&&abs(x)<(y<C.from[1]-.02?.125:.105))k++}if(!k)ix.push(idx[t],idx[t+1],idx[t+2])}
   // loose scraps that hung from it go too
   {const pa=new Int32Array(M).map((_,i)=>i),fd=i=>{while(pa[i]!==i)i=pa[i]=pa[pa[i]];return i},sz=new Int32Array(M);for(let t=0;t<ix.length;t+=3){const a=fd(id[ix[t]]);pa[fd(id[ix[t+1]])]=a;pa[fd(id[ix[t+2]])]=a}for(const i of ix)sz[fd(id[i])]++;let w=0;for(let t=0;t<ix.length;t+=3){const j=id[ix[t]],s=sz[fd(j)]/3;if(s<400&&abs(P[j*3])<.25&&P[j*3+1]>.4&&P[j*3+1]<C.from[1]&&P[j*3+2]<.13)continue;ix[w++]=ix[t];ix[w++]=ix[t+1];ix[w++]=ix[t+2]}ix.length=w}
   const nr=56,ns=40,np=[],nn=[],nu=[],nj=[],nw=[],col=[],at4=(i,q)=>E[max(0,min(4,i))][q],tj=[0,1,2,3].map(i=>J('tail.'+i));for(let a=0;a<=nr;a++){const u=a/nr,s4=min(3.9999,u*4),i=floor(s4),f=s4-i,cp=[0,1,2].map(q=>.5*(2*at4(i,q)+(at4(i+1,q)-at4(i-1,q))*f+(2*at4(i-1,q)-5*at4(i,q)+4*at4(i+1,q)-at4(i+2,q))*f*f+(3*at4(i,q)-at4(i-1,q)-3*at4(i+1,q)+at4(i+2,q))*f*f*f)),d=nz([0,1,2].map(q=>.5*((at4(i+1,q)-at4(i-1,q))+2*(2*at4(i-1,q)-5*at4(i,q)+4*at4(i+1,q)-at4(i+2,q))*f+3*(3*at4(i,q)-at4(i-1,q)-3*at4(i+1,q)+at4(i+2,q))*f*f))),X=nz([d[2],0,-d[0]]),Y=[d[1]*X[2]-d[2]*X[1],d[2]*X[0]-d[0]*X[2],d[0]*X[1]-d[1]*X[0]],rad=max(.0008,C.r*(ss(-.7,.3,u)*.98+.02)*sqrt(max(0,1-ss(.5,1,u)**1.7*.999)))*(a<nr?1:0);
    for(let b=0;b<=ns;b++){const an=b/ns*2*Math.PI,dx=Math.cos(an),dy=Math.sin(an),v=[0,1,2].map(q=>X[q]*dx+Y[q]*dy),p=cp.map((q,k)=>q+v[k]*rad);np.push(...p);nn.push(...v);nu.push(-1,-1);const w0=min(2.9999,u*4),wi=floor(w0),wf=ss(0,1,w0-wi);const hr=ss(.36,.04,u);nj.push(tj[wi],tj[wi+1],J('hips'),0);nw.push((1-wf)*(1-hr),wf*(1-hr),hr,0);
     // dark saddle along the top, paler sides, cream tip: broken up so no edge reads as a painted line
     const nz1=vn(p[0]*34+9,p[1]*34,p[2]*34)-.5,top=ss(-.35,.75,(v[1]>0?v[1]:v[1]*.7)+nz1*.7),tp=ss(C.tip-.1,C.tip+.12,u+nz1*.16),m_=.86+.3*vn(p[0]*80,p[1]*80,p[2]*80);for(let k=0;k<3;k++)col.push(mix(mix(C.side[k],C.top[k],top),C.end[k],tp)*m_)}}
   // the seat of the trousers behind it, closed with a dark panel (the torn tail had left a hole there)
   const t1=N+np.length/3,pc=[.011,.009,.0095],g=[];{const n=12,q0=t1;for(let a=0;a<=n;a++)for(let b=0;b<=n;b++){const x=(b/n*2-1)*.135*(1-.35*ss(.3,0,a/n)),y=C.from[1]+.06-a/n*.235,k=a/n;np.push(x,y,.069+2.8*x*x-.012*Math.sin(Math.PI*k)+.075*ss(.5,1,k));nn.push(...nz([x*3,-.25*k,-1]));nu.push(-1,-1);nj.push(J('hips'),J(x>0?'thigh.L':'thigh.R'),0,0);const w=.5*ss(.4,1,k)*ss(.02,.12,abs(x)),sh=.7+.9*vn(x*26+5,y*26,7);nw.push(1-w,w,0,0);col.push(...pc.map(v=>v*sh))}for(let a=0;a<n;a++)for(let b=0;b<n;b++){const p=q0+a*(n+1)+b,q=p+n+1;g.push(p,p+1,q,p+1,q+1,q)}}
   const gp=g.length;for(let a=0;a<nr;a++)for(let b=0;b<ns;b++){const p=N+a*(ns+1)+b,q=p+ns+1;g.push(p,p+1,q,p+1,q+1,q)}const cat=(A,B)=>{const f=new Float32Array(A.length+B.length);f.set(A);f.set(B,A.length);return f},zn=new Float32Array(np.length/3*2);for(let i=0;i<zn.length;i+=2)zn[i]=1;
   // winding: outward, like the rest of the mesh
   {const p=i=>[0,1,2].map(k=>np[(i-N)*3+k]),q=(ns+1)*20*3,a=p(g[gp+ns*20*6]),b=p(g[gp+ns*20*6+1]),d=p(g[gp+ns*20*6+2]),u=b.map((v,i)=>v-a[i]),v=d.map((v,i)=>v-a[i]),n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];if(n[0]*nn[q]+n[1]*nn[q+1]+n[2]*nn[q+2]<0)for(let i=gp;i<g.length;i+=3){const t=g[i+1];g[i+1]=g[i+2];g[i+2]=t}}
   return run({...o,pos:cat(pos,np),nrm:cat(o.nrm,nn),uv:cat(uv,nu),jt:cat(jt,nj),wt:cat(wt,nw),zone:cat(zone,zn),idx:Uint32Array.from([...ix,...g]),t0:N,t1,tc:col})}
  F=smooth(F,1,3);for(let j=0;j<M;j++)F[j]=ss(.35,.65,F[j]);
  /* regions of the head, for length and direction of growth */
  const tips=[1,-1].map(s=>{let b=null,h=-9;for(let j=0;j<M;j++)if(P[j*3]*s>.02&&P[j*3+1]>h&&W[j*7+1]>.5){h=P[j*3+1];b=[P[j*3],h,P[j*3+2]]}return b}),ears=[hd('ear.L'),hd('ear.R')],eyeY=(c.eyes[0][1]+c.eyes[1][1])/2,eyeZ=c.eyeZ;
  const earAt=(x,y,z)=>{const k=x>nose[0]*.3?0:1,b=ears[k],t=tips[k],[u,d]=seg([x,y,z],b,t);const q=[b[0]+(t[0]-b[0])*u-x,b[1]+(t[1]-b[1])*u-y,b[2]+(t[2]-b[2])*u-z],r=hypot(...q);return[u>-.1&&r<.075*(1.15-u*.6)?ss(-.1,.12,u):0,d]};
  // melt the sculpted clumps: fully on the tail and ruff, lightly on the face so its shape survives
  const mel=new Float32Array(M),Ez=new Float32Array(M),Fc=new Float32Array(M);for(let j=0;j<M;j++){const x=P[j*3],y=P[j*3+1],z=P[j*3+2],w=j*7;if(W[w+1]>.02){Ez[j]=earAt(x,y,z)[0];Fc[j]=ss(eyeZ-.075,eyeZ-.03,z)}mel[j]=.7*F[j]*(1-Ez[j])*(1-Fc[j]*(1-.6*ss(eyeY+.02,eyeY+.045,y)))*(W[w+3]>.5||W[w+6]>.5?.4:1)}
  // the raw sculpt's hollows and ridges, at two sizes: sheltered creases go dark, rubbed edges go pale
  const n0=normals(P),S1=smooth(P,3,7),S2=smooth(S1,3,45),K=new Uint8Array(N*4),h1=new Float32Array(M),h2=new Float32Array(M);for(let j=0;j<M;j++){let a=0,b=0;for(let k=0;k<3;k++){a+=(P[j*3+k]-S1[j*3+k])*n0[j*3+k];b+=(P[j*3+k]-S2[j*3+k])*n0[j*3+k]}h1[j]=a;h2[j]=b}
  const h1s=smooth(h1,1,1),h2s=smooth(h2,1,2);
  let Q=smooth(P,3,70,mel);{const f=new Float32Array(M);for(let j=0;j<M;j++)f[j]=.45*F[j]*(1-Ez[j]);Q=smooth(Q,3,3,f)}
  // eyeballs: the sculpt has a ragged pit there, which smears the iris. Lay a shallow dome across it, hung from the eyelids
  for(const E of c.eyes){const cs=Math.cos(E[4]),sn=Math.sin(E[4]),qr=j=>{const x=Q[j*3]-E[0],y=Q[j*3+1]-E[1];return hypot((x*cs+y*sn)/E[2],(y*cs-x*sn)/E[3])},S=[0,0,0,0,0,0,0,0,0],A=[];for(let j=0;j<M;j++){if(W[j*7+1]<.5||Q[j*3+2]<eyeZ-.03||n0[j*3+2]<-.2)continue;const q=qr(j);if(q>1.5)continue;A.push([j,q]);if(q>.9&&q<1.35){const x=Q[j*3]-E[0],y=Q[j*3+1]-E[1],z=Q[j*3+2];S[0]++;S[1]+=x;S[2]+=y;S[3]+=x*x;S[4]+=x*y;S[5]+=y*y;S[6]+=z;S[7]+=x*z;S[8]+=y*z}}
   const[n,sx,sy,xx,xy,yy,sz,xz,yz]=S,dt=n*(xx*yy-xy*xy)-sx*(sx*yy-xy*sy)+sy*(sx*xy-xx*sy);if(n<8||!dt)continue;const a0=(sz*(xx*yy-xy*xy)-sx*(xz*yy-xy*yz)+sy*(xz*xy-xx*yz))/dt,bx=(n*(xz*yy-xy*yz)-sz*(sx*yy-xy*sy)+sy*(sx*yz-xz*sy))/dt,by=(n*(xx*yz-xz*xy)-sx*(sx*yz-xz*sy)+sz*(sx*xy-xx*sy))/dt;
   for(const[j,q]of A){const z=a0+bx*(Q[j*3]-E[0])+by*(Q[j*3+1]-E[1])-.0015+.0035*max(0,1-q*q);if(abs(Q[j*3+2]-z)<.03)Q[j*3+2]=mix(Q[j*3+2],z,ss(1.4,1,q))}}
  const n1=normals(Q);
  /* colour of the coat: smoothed so painted-on clump shadows don't show through real hair, then nudged to the concept sheet where the texture is wrong */
  const fk=new Float32Array(M);for(let j=0;j<M;j++)fk[j]=F[j]*(tl[j]>.3||mel[j]>.35?.6:.25);const VC=smooth(V,3,6,fk);
  for(let j=0;j<M;j++){if(F[j]<=0)continue;const p=[P[j*3],P[j*3+1],P[j*3+2]],v=[VC[j*3],VC[j*3+1],VC[j*3+2]],w=j*7,l=v[0]*.3+v[1]*.59+v[2]*.11;
   for(const R of c.fix||[]){let k=0;if(R.at==='tail')k=tl[j]>.3?1:0;else if(R.at==='legs')k=W[w+6]>.5&&tl[j]<.3?1:0;else if(R.at==='nape')k=W[w+1]>.3?ss(eyeZ-.06,eyeZ-.12,p[2])*(1-Ez[j]):0;if(!k)continue;const u=R.at==='tail'?max(0,seg(p,TJ[0],TJ[3])[0]):0,g=R.lo.map((a,i)=>mix(a,R.hi[i],cl((l-R.l[0])/(R.l[1]-R.l[0])))),tk=R.tip?ss(R.tip,R.tip+.3,u+(vn(p[0]*40,p[1]*40,p[2]*40)-.5)*.3):0,m=k*mix(R.k,.95,R.at==='tail'?ss(.2,.08,v[1]/(v[0]+1e-4)):0)*(1-tk);for(let i=0;i<3;i++)v[i]=mix(v[i],g[i],m);if(R.end&&tk>0){const e=min(1.25,.7+l*1.2);for(let i=0;i<3;i++)v[i]=mix(v[i],R.end[i]*e,tk*.9*k)}}
   // stronger light and dark in the face, so its markings still read from the far side of the stage
   if(Fc[j]>0){const l2=v[0]*.3+v[1]*.59+v[2]*.11,m=min(1.5,max(.55,(l2/.2)**.42)),k=mix(1,m,Fc[j]*(1-Ez[j]));for(let i=0;i<3;i++)v[i]*=k}
   VC[j*3]=mix(V[j*3],v[0],F[j]);VC[j*3+1]=mix(V[j*3+1],v[1],F[j]);VC[j*3+2]=mix(V[j*3+2],v[2],F[j])}
  /* leather or cloth */
  let Le=new Float32Array(M);for(let j=0;j<M;j++){const x=P[j*3],y=P[j*3+1],z=P[j*3+2],w=j*7,h=hd('hips')[1],A=arm[x>0?0:1],t=W[w+3]>.5?seg([x,y,z],...A)[0]:0,r=Vs[j*3],g=Vs[j*3+1],b=Vs[j*3+2],mx=max(r,g,b)+1e-4,red=(r-max(g,b))/mx>.6&&r>.05&&y>neck[1]-.12&&abs(x)<.09;
   Le[j]=red?0:max(zj[j],W[w+3]>.5&&y<c.cuff[0]+.01?1:0,W[w+6]>.5&&y<c.boot?1:0,ss(h-.01,h+.015,y)*ss(h+.1,h+.07,y)*W[w+5],W[w+1]>.3&&F[j]<.5?1:0)}Le=smooth(Le,1,3);
  const oP=new Float32Array(N*3),oN=new Float32Array(N*3),oC=new Float32Array(N*3);for(let i=0;i<N;i++){const j=id[i],m=cl(F[j]*1.5);for(let k=0;k<3;k++){oP[i*3+k]=Q[j*3+k];oN[i*3+k]=mix(o.nrm[i*3+k],n1[j*3+k],m);oC[i*3+k]=VC[j*3+k]}
   const a=cl(1+min(0,h1s[j])/.0032)*.45+cl(1+min(0,h2s[j])/.016)*.55;K[i*4]=round(F[j]*255);K[i*4+1]=Mt[j]?255:round(cl(Le[j])*200);K[i*4+2]=round(cl(mix(a,1,F[j]*.6))*255);K[i*4+3]=round(cl(h1s[j]/.0026)*255)}
  /* grow the hairs */
  const len=new Float32Array(T),cnt=new Float32Array(T),hairy=(j,y)=>y>neck[1]&&W[j*7+3]<.5&&tl[j]<.1,reg=(p,w,j)=>{const[x,y,z]=p;if(W[w+1]>.02||hairy(j,y)&&z<neck[2]+.02){const back=1-Fc[j],e=Ez[j],q=hypot(x-nose[0],y-nose[1],z-nose[2]);let l=mix(mix(.0045,.0105,ss(.03,.16,q)),.03,back*(1-e));
     // cheeks and throat run longer than the brow and the top of the muzzle
     l=mix(l,.02,ss(.045,.085,abs(x-nose[0]))*ss(eyeY+.005,eyeY-.03,y)*(1-e)*(1-back));l=mix(l,.0075,e);
     for(const E of c.eyes){const d=hypot((x-E[0])/.034,(y-E[1])/.024);if(z>eyeZ-.05)l*=mix(.45,1,ss(.6,1.5,d))}return l*(y>c.crown?1:1)}
    if(tl[j]>.3){const t=seg(p,TJ[0],TJ[3])[0];return mix(.026,.05,ss(0,.35,t))}return W[w+3]>.5?.011:W[w+6]>.5?.013:.018};
  const bare=(x,y,z)=>{if(z<eyeZ-.05)return 0;for(const E of c.eyes)if(hypot((x-E[0])/E[2],(y-E[1])/E[3])<1.05)return 1;return hypot((x-nose[0])/c.pad[0],(y-nose[1])/c.pad[1],(z-nose[2])/c.pad[2])<1?1:0},wd=l=>.00042+min(l,.045)*.0052;
  let tot=0;for(let t=0;t<T;t++){const a=I[t*3],b=I[t*3+1],d=I[t*3+2],fr=(F[a]+F[b]+F[d])/3;if(fr<.45)continue;const A=a*3,B=b*3,D=d*3,p=[(Q[A]+Q[B]+Q[D])/3,(Q[A+1]+Q[B+1]+Q[D+1])/3,(Q[A+2]+Q[B+2]+Q[D+2])/3];if(bare(...p))continue;const l=reg(p,a*7,a)*ss(.3,.9,fr)*c.len*(o.len||1),ux=Q[B]-Q[A],uy=Q[B+1]-Q[A+1],uz=Q[B+2]-Q[A+2],vx=Q[D]-Q[A],vy=Q[D+1]-Q[A+1],vz=Q[D+2]-Q[A+2],ar=.5*hypot(uy*vz-uz*vy,uz*vx-ux*vz,ux*vy-uy*vx);if(l<.0015)continue;len[t]=l;tot+=cnt[t]=ar*7.5*(l>.02?1.35:1)/(l*wd(l))}
  const kk=min(1,(o.max||300000)/max(1,tot)),R=[];let ac=.5,sd=7;for(let t=0;t<T;t++){ac+=cnt[t]*kk;while(ac>=1){ac--;R.push(t)}}const rn=()=>{sd=imul(sd^sd>>>15,1|sd)+0x6D2B79F5|0;let t=imul(sd^sd>>>7,61|sd)^sd;return((t^t>>>14)>>>0)/4294967296};for(let i=R.length-1;i>0;i--){const j=floor(rn()*(i+1)),q=R[i];R[i]=R[j];R[j]=q}
  const comb=(p,w,j)=>{const[x,y,z]=p;if(W[w+1]>.02||hairy(j,y)){const[e,ed]=earAt(x,y,z);if(e>.35)return ed;const a=nz([x-nose[0],y-nose[1]+.004,(z-nose[2])*1.1]),sx=x-nose[0]*Fc[j],s=cl(sx/.03,-1,1),ck=ss(.02,.06,abs(sx))*ss(eyeY+.03,eyeY-.03,y),bk=1-Fc[j],d=[a[0]*(1-bk)+s*(.45*ck)+s*.3*bk,a[1]*(1-bk)-.55*ck-.62*bk,a[2]*(1-bk)-.35*ck-bk];return nz(d)}
    if(tl[j]>.3){let b=0,bd=9;for(let i=0;i<3;i++){const t=cl(seg(p,TJ[i],TJ[i+1])[0]),q=hypot(p[0]-mix(TJ[i][0],TJ[i+1][0],t),p[1]-mix(TJ[i][1],TJ[i+1][1],t),p[2]-mix(TJ[i][2],TJ[i+1][2],t));if(q<bd){bd=q;b=i}}return seg(p,TJ[b],TJ[b+1])[1]}
    if(W[w+3]>.5)return seg(p,...arm[x>0?0:1])[1];if(W[w+6]>.5)return[0,-1,0];return[0,-1,.15]};
  const HB=52,Bf=new ArrayBuffer(R.length*HB),D=new DataView(Bf),i8=v=>round(cl(v,-1,1)*127),wild=o.wild||0,BW=new Float32Array(256);
  for(let i=0;i<R.length;i++){const t=R[i],a=I[t*3],b=I[t*3+1],d=I[t*3+2];let u=rn(),v=rn();if(u+v>1){u=1-u;v=1-v}const w=1-u-v,g=(A,q)=>A[a*3+q]*w+A[b*3+q]*u+A[d*3+q]*v,x=g(Q,0),y=g(Q,1),z=g(Q,2),n=nz([g(n1,0),g(n1,1),g(n1,2)]),m=w>u&&w>v?a:u>v?b:d,r=rep[m],s=i*HB,l0=len[t],long=ss(.012,.03,l0);
   let q=comb([x,y,z],m*7,m);const nf=16,am=.35+.45*long+wild*.5,fz=.22+.2*long+wild*.35;q=[q[0]+(vn(x*nf+3,y*nf,z*nf)-.5)*am+(vn(x*110,y*110,z*110+5)-.5)*fz,q[1]+(vn(x*nf+9,y*nf,z*nf)-.5)*am+(vn(x*110+5,y*110,z*110)-.5)*fz,q[2]+(vn(x*nf+15,y*nf,z*nf)-.5)*am+(vn(x*110,y*110+9,z*110)-.5)*fz];
   const dn=q[0]*n[0]+q[1]*n[1]+q[2]*n[2],dq=dn/hypot(...q);q=nz([q[0]-n[0]*dn,q[1]-n[1]*dn,q[2]-n[2]*dn]);
   // two coats: a dense short undercoat, and one guard hair in four standing longer and paler
   const gd=rn()<.24,lf=min(.9,(.36-.08*long+wild*.12)*(gd?1.25:1)+.6*ss(-.35,-.9,dq)+(tl[m]>.3?.55*ss(.55,.95,dq):0)),Lh=l0*(gd?1.0+.35*rn():.55+.4*rn())*(.75+.5*vn(x*60,y*60,z*60)),e0=nz([0,1,2].map(k=>n[k]*lf+q[k]*(1-lf)));
   // locks: tips lean to the middle of their tuft, more where the coat is long
   const ce=max(.0035,l0*.36),cx=floor(x/ce),cy=floor(y/ce),cz=floor(z/ce),jx=(cx+.5+(at(cx,cy,cz)-.5)*.7)*ce-x,jy=(cy+.5+(at(cy,cz,cx)-.5)*.7)*ce-y,jz=(cz+.5+(at(cz,cx,cy)-.5)*.7)*ce-z,jn=jx*n[0]+jy*n[1]+jz*n[2],jq=(.35+.45*long)/.014,kt=(.8+.4*at(cx*7,cy*5,cz*3))*(gd?1.14:.94)*(.9+.2*rn());
   const up=.0004+l0*.02;D.setFloat32(s,x+n[0]*up,true);D.setFloat32(s+4,y+n[1]*up,true);D.setFloat32(s+8,z+n[2]*up,true);for(let k=0;k<3;k++){D.setInt8(s+12+k,i8(n[k]));D.setInt8(s+16+k,i8(e0[k]))}D.setInt8(s+15,i8(rn()*2-1));D.setInt8(s+19,i8(rn()*2-1));D.setInt8(s+20,i8((jx-n[0]*jn)*jq));D.setInt8(s+21,i8((jy-n[1]*jn)*jq));D.setInt8(s+22,i8((jz-n[2]*jn)*jq));
   for(let k=0;k<3;k++)D.setUint8(s+24+k,round(sqrt(cl(g(VC,k)*kt/1.5))*255));D.setUint8(s+27,round(cl(c.grey?.95:zc[m]>.4?max(zc[m],W[m*7+3]>.5||W[m*7+6]>.5?.9:zc[m]):.9)*255));{// blend the three corners' bones, as the skin under the root does: taking one corner's buried hairs in bands where the tail bends
    BW.fill(0);for(let c=0;c<3;c++){const i=rep[c?c>1?d:b:a]*4,s=c?c>1?v:u:w;for(let k=0;k<4;k++)BW[jt[i+k]]+=wt[i+k]*s}const bj=[0,0,0,0],bw=[0,0,0,0];for(let c=0;c<3;c++){const i=rep[c?c>1?d:b:a]*4;for(let k=0;k<4;k++){const j=jt[i+k],s=BW[j];if(!s)continue;BW[j]=0;let e=0;for(let h=1;h<4;h++)if(bw[h]<bw[e])e=h;if(s>bw[e]){bw[e]=s;bj[e]=j}}}
    const ws=bw[0]+bw[1]+bw[2]+bw[3]||1,wq=bw.map(q=>round(q/ws*255));wq[wq.indexOf(max(...wq))]+=255-wq[0]-wq[1]-wq[2]-wq[3];for(let k=0;k<4;k++){D.setUint8(s+28+k,bj[k]);D.setUint8(s+32+k,wq[k])}}// must add to exactly 255: one step short sinks a hair 6 mm into the skin
   D.setUint8(s+36,round(sqrt(cl(Lh/.25))*255));D.setUint8(s+37,20);D.setUint8(s+38,round(cl(.55+.45*cl(1+h2s[m]/.02))*255));D.setUint8(s+39,round(cl(tl[m]>.3?.72:W[m*7+1]>.3?.45:.6)*255));D.setFloat32(s+40,x,true);D.setFloat32(s+44,y,true);D.setFloat32(s+48,z,true)}
  return{uv,jt,wt,idx,zone,pos:oP,nrm:oN,col:oC,k:K,hair:Bf,n:R.length,tot:round(tot),furV:F.reduce((a,b)=>a+(b>.5?1:0),0)}};return run};
/* Where things are on each skin (metres, model rest pose). A new skin needs an entry:
   nose tip and pad size, eyes [x, y, half width, half height, tilt], depth of the eyes, collar line and its slope, throat, bare part of the forearm,
   ankle and boot heights, and colour fixes where the texture strays from the concept sheet */
const GROOMS={
 fox_punk:{nose:[-.033,1.462,.352],pad:[.02,.0155,.02],eyes:[[-.0615,1.5205,.0175,.0072,-.28],[.0195,1.5195,.0175,.0072,.28]],eyeZ:.265,collar:1.405,slope:.42,throat:1.368,cuff:[.995,1.14],ankle:.325,knee:1,boot:.245,crown:9,len:1,iris:[.62,.36,.03],atlas:2,irs:1.32,
  fix:[]},
 wolf_punk:{nose:[-.055,1.584,.355],pad:[.0225,.0177,.02],eyes:[[-.0896,1.6535,.0165,.0072,-.34],[.001,1.654,.0165,.0072,.34]],eyeZ:.25,collar:1.52,slope:.4,throat:1.475,cuff:[1.064,1.205],ankle:.335,knee:0,boot:.275,crown:9,len:1.1,iris:[.6,.33,.035],atlas:2,irs:1.4,grey:1,parts:{6442:'fur',280:'metal',97:'metal'},
  fix:[{at:'nape',k:.8,l:[.04,.4],lo:[.022,.023,.027],hi:[.15,.155,.168]}]}};
const GOPT=()=>{const m=k=>typeof location!=='undefined'&&new RegExp(k+'=([\\d.]+)').exec(location.search);return{len:+(m('flen')?.[1]||1),wild:+(m('fwild')?.[1]||0),max:+(m('fmax')?.[1]||300000)}};
const groomed=async(blob,o)=>{ // decode and groom off the main thread; falls back to doing it here
 const src='const G=('+GROOM+')();onmessage=async e=>{try{const{b,o}=e.data,m=await createImageBitmap(b),c=new OffscreenCanvas(m.width,m.height),x=c.getContext("2d",{willReadFrequently:true});x.drawImage(m,0,0);const t0=performance.now(),r=G({...o,px:x.getImageData(0,0,m.width,m.height).data,pw:m.width,ph:m.height});r.ms=Math.round(performance.now()-t0);postMessage({r},[r.pos.buffer,r.nrm.buffer,r.col.buffer,r.k.buffer,r.hair])}catch(r){postMessage({err:String(r&&r.stack||r)})}}';
 try{const u=URL.createObjectURL(new Blob([src],{type:'text/javascript'})),w=new Worker(u);try{return await new Promise((ok,no)=>{w.onmessage=e=>e.data.err?no(Error(e.data.err)):(/groomlog/.test(location.search)&&console.log('groom',e.data.r.n,e.data.r.tot,e.data.r.furV,e.data.r.ms),ok(e.data.r));w.onerror=e=>no(Error(e.message||'groom worker'));w.postMessage({b:blob,o})})}finally{w.terminate();URL.revokeObjectURL(u)}}
 catch(e){const m=await createImageBitmap(blob),c=document.createElement('canvas');c.width=m.width;c.height=m.height;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(m,0,0);return GROOM()({...o,px:x.getImageData(0,0,m.width,m.height).data,pw:m.width,ph:m.height})}};
