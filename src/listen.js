// which notes an uploaded song's guitar and bass are playing. For each attack the listener found, look at the sound just after it and
// score every note by how well its overtones line up; then keep each line steady, since a neighbour's note is likelier than a wild leap.
// Guitar attacks get a chord root and a tune note, and stretches where notes outside the chord sing on top are marked as lead
function tones(x,an){const sr=22050,N=4096,cs=new Float32Array(N/2),sn=new Float32Array(N/2),rv=new Uint16Array(N),re=new Float32Array(N),im=new Float32Array(N),mg=new Float32Array(N/2);
 for(let i=0;i<N/2;i++){cs[i]=Math.cos(6.283185*i/N);sn[i]=-Math.sin(6.283185*i/N)}for(let i=0;i<N;i++){let r=0;for(let b=0;b<12;b++)if(i>>b&1)r|=1<<11-b;rv[i]=r}
 const at=f=>{const b=f*N/sr,k=Math.floor(b);if(k<1||k>=N/2-2)return 0;const a=b-k;return Math.max(mg[k]*(1-a)+mg[k+1]*a,.85*Math.max(mg[k],mg[k+1]))};
 // how present each note lo..hi is after each attack, 0 to 1
 const heard=(E,lo,hi,nh)=>E.map((e,i)=>{const o=Math.max(0,Math.round((e.t+.022)*sr)),gap=(E[i+1]?.t??e.t+1)-e.t,n=Math.max(1400,Math.min(N,Math.round((gap-.015)*sr))),K=hi-lo+1,v=new Float32Array(K);for(let k=0;k<N;k++){re[k]=k<n?(x[o+k]||0)*(.5-.5*Math.cos(6.283185*k/n)):0;im[k]=0}fft(re,im,cs,sn,rv);
   for(let k=0;k<N/2;k++)mg[k]=Math.sqrt(Math.hypot(re[k],im[k]));let best=1e-9;
   for(let m=0;m<K;m++){const f=440*2**((m+lo-69)/12);let s=0,w=0;for(let h=1;h<=nh;h++){const q=.8**(h-1);s+=q*(at(f*h)-.6*at(f*(h-.5)));w+=q}v[m]=s/w;if(v[m]>best)best=v[m]}
   for(let m=0;m<K;m++)v[m]=Math.max(0,v[m]/best);return v});
 // a power chord is a root, its fifth and its octave, and the fifth often rings loudest: credit the root
 const root=(v,g)=>v.map((q,m)=>q+g*Math.min(q,v[m+7]||0)-(m>=7?g*.8*Math.min(q,v[m-7]):0)-(m>=5?g*.3*Math.min(q,v[m-5]):0));
 const path=(E,S,lo)=>{const K=S[0].length;let c=null;const bk=[];S.forEach((v,i)=>{const n=new Float32Array(K),k=new Uint8Array(K),far=i&&E[i].t-E[i-1].t>1.5;let g=0;if(c)for(let m=1;m<K;m++)if(c[m]>c[g])g=m;for(let m=0;m<K;m++){let b=c?c[g]-.45:0,w=g;if(c)for(let j=Math.max(0,m-12);j<=Math.min(K-1,m+12);j++){const q=c[j]-(far||j===m?0:.06+.018*Math.abs(j-m));if(q>b){b=q;w=j}}n[m]=b+v[m]*1.4;k[m]=w}bk.push(k);c=n});
  let m=0;for(let j=1;j<K;j++)if(c[j]>c[m])m=j;const out=[];for(let i=E.length-1;i>=0;i--){out[i]=m+lo;m=bk[i][m]}return out};
 const{g:G,b:B}=an.ev;if(B.length)path(B,heard(B,24,52,5).map(v=>root(v,.3)),24).forEach((p,i)=>B[i].p=p);
 if(G.length){const L=36,V=heard(G,L,88,6);let j=0;const R=path(G,V.map((v,i)=>{const e=G[i];while(j<B.length-1&&B[j+1].t<=e.t+.04)j++;const bp=B.length&&Math.abs(B[j].t-e.t)<2?B[j].p%12:-1;return root(v.slice(0,28),.8).map((q,m)=>(m+L)%12===bp?q+.5*Math.min(1,2*v[m]):q)}),L);
  // the tune: notes on top that the chord underneath doesn't explain
  const M=V.map((v,i)=>v.slice(58-L).map((q,m)=>{const d=((m+58-R[i])%12+12)%12;return d===0||d===7?q*.72:q})),T=path(G,M,58),iv=T.map((p,i)=>p-R[i]);
  // under a riff the top note sits at one fixed distance above the root; a lead line keeps changing its distance
  const ld=G.map((e,i)=>{const c={};let n=0,b=0;const add=k=>{const q=c[iv[k]]=(c[iv[k]]||0)+1;n++;if(q>b)b=q};for(let k=i;k>=0&&e.t-G[k].t<2.4;k--)add(k);for(let k=i+1;k<G.length&&G[k].t-e.t<2.4;k++)add(k);return n<4?0:1-b/n});
  const q=G.filter((e,i)=>ld[i]<=.62).map(e=>e.s).sort((a,b)=>a-b),soft=q[Math.floor(q.length*.4)]||0;
  G.forEach((e,i)=>{e.r=R[i];if(ld[i]>.62){e.lead=1;e.p=T[i];delete e.c}else{e.p=R[i];delete e.lead;if(e.s>=soft)e.c=1;else delete e.c}})}
 an.up=1;an.tn=1;return an}
