/* ---------- vocals: words, a tune and a robot singer for the house songs ---------- */
// one line = two bars; hyphens split a word into sung syllables
const VOX={
s1:{Verse:['Four in the back and a drum on my knees','Win-dows all down for a sto-len breeze','Mom said be home by a quar-ter to ten','We turned left and for-got a-gain'],Chorus:['Oh, car-pool thun-der','Shake the whole street a-wake','Roll me right un-der','Let the old speak-ers break']},
s2:{Verse:['Ra-di-o hum in the bar-ber shop door','Same three sta-tions we heard be-fore','You cut through like a kite on a wire','Half bad sig-nal and half on fire','Now ev-ery street-light is sing-ing your name','I turn the di-al and it sounds the same'],Chorus:['Sta-tic on Main Street','Com-ing in clear to-night','Two left feet and a back-beat','Turn it up till it\'s right']},
s3:{Verse:['Ice ma-chine rat-tles at quar-ter past three','Neigh-bor\'s tel-e-vi-sion is talk-ing to me','I got a key to a room with no view','Quar-ters for cof-fee and noth-ing for you'],Turn:['Hum, lit-tle mo-tor, hum','Morn-ing is slow to come'],Out:['Hum, lit-tle mo-tor, hum','I\'m gone be-fore the sun']},
s4:{Verse:['Plug me in, I start to glow','Cop-per wire from head to toe','Lit-tle spark be-hind my teeth','Danc-ing floor-boards un-der-neath'],Chorus:['Nine volt heart','Kick and I start','Nine volt heart','Don\'t pull it a-part']},
s5:{Verse:['Car-ry the stone up the hill','Car-ry it down in the rain','Moun-tain is stand-ing there still','Moun-tain won\'t ask for my name'],Chorus:['Sing, grav-el, sing','Low as the ground','Ring, i-ron, ring','All the way down']},
s6:{Verse:['Last bus gone and it\'s a quar-ter to one','We got no mon-ey and we\'re hav-ing more fun','Driv-er was laugh-ing as he closed up the door','So we walk down the mid-dle like we walked be-fore','Shoes in my hand and the rain com-ing down','Sing-ing so loud that we wake up the town','Some-bod-y\'s un-cle is shout-ing for sleep','We took the long way and the long way was cheap'],Chorus:['Hey! Hey! Last bus ri-ot','Hey! Hey! No one\'s qui-et','Walk it home to-geth-er now','Walk it home to-geth-er now']},
s7:{Verse:['We set the ta-bles un-der or-bit-ing light','Your moth-er danced with the moon all night','Pa-per lan-terns drift-ing up one by one','Say you\'ll be here when the count-down is done'],Chorus:['Sat-el-lite wed-ding','Spin-ning a-round with you','No one is land-ing','Till the whole sky is through']},
s8:{Verse:['Found it in a pawn shop un-der-neath the dust','Crown of some-one fa-mous gone to gold and rust','Put it on my fore-head and I felt it bite','I was on-ly bor-row-ing it for the night'],Chorus:['Heav-y is the bor-rowed crown','Wear it till they take it down','King of noth-ing, king of sound','Heav-y is the bor-rowed crown']}};
function sing(s,n,ln,bar,c1,c2,st,out,ph,even){const w=ln.split(' ').flatMap(x=>{const a=x.split('-');return a.map((y,i)=>i<a.length-1?y+'-':y)}),N=w.length,r=rng(+s.id[1]*131+n.length*17+even*5),pent=s.sc?[0,2,4,7,9]:[0,3,5,7,10],base=clamp(Math.floor(27/N),2,4),lift=n==='Chorus'?5:0;
 let pos=2+(r()*3|0),k=even&&N<9?2:0;const deg=q=>pent[(q%5+5)%5]+12*Math.floor(q/5);
 w.forEach((y,i)=>{const last=i===N-1;let len=base>2&&!last?(i%2?base-1:base+1):base;if(last)len=clamp(30-k,3,10);
  pos=clamp(pos+[-1,0,1,1,-1,2,-2][r()*7|0]+(i<N/2?.3:-.3),0,7);let p=deg(Math.round(pos));const c=k<16?c1:c2;
  if(k%8===0||last){let b=99;for(const iv of[0,7,12,19,s.sc&&[0,5,7].includes(c)?4:0])for(const o of[-12,0]){const q=c+iv+o;if(q>=-2&&q<=17&&Math.abs(q-p)<Math.abs(b-p))b=q}p=b}
  out.push({t:(bar*16+k)*st,d:len*st*.9,p:s.root+12+lift+p,w:y,ph});k+=len})}
function croon(ev,L){ // sawtooth through three moving resonances
 const A=new AudioBuffer({numberOfChannels:1,length:L,sampleRate:SR}),o=A.getChannelData(0),FM={a:[730,1150,2500],e:[530,1800,2500],i:[330,2200,3000],o:[500,900,2400],u:[340,950,2300]},BWD=[70,100,160],AM=[1,.55,.3],rnd=rng(7);
 const y=[[0,0],[0,0],[0,0]],co=[[0,0,0],[0,0,0],[0,0,0]];let ph=0,f=[...FM.a],cp=0;
 ev.forEach((e,i)=>{const n0=Math.floor(e.t*SR),N=Math.floor(e.d*SR),tg=FM[/[aeiou]/.exec(e.w?.toLowerCase().replace(/y/g,'i')||'a')?.[0]||'a'],join=i&&e.t-ev[i-1].t-ev[i-1].d<.12;if(!join||!cp)cp=e.p;
  for(let j=0;j<N&&n0+j<L;j++){const t=j/SR;cp+=(e.p-cp)*.0012;const hzv=hz(cp+Math.sin(t*34)*.22*Math.min(1,Math.max(0,t-.18)*5));ph+=hzv/SR;if(ph>=1)ph-=1;
   if(j%64===0)for(let q=0;q<3;q++){f[q]+=(tg[q]-f[q])*.06;const R=Math.exp(-Math.PI*BWD[q]/SR);co[q][0]=2*R*Math.cos(6.28318*f[q]/SR);co[q][1]=-R*R;co[q][2]=(1-R)*AM[q]*3}
   const src=(ph*2-1)+(t<.045?(rnd()*2-1)*2.2:(rnd()*2-1)*.05);let v=0;for(let q=0;q<3;q++){const z=co[q][2]*src+co[q][0]*y[q][0]+co[q][1]*y[q][1];y[q][1]=y[q][0];y[q][0]=z;v+=z}
   o[n0+j]+=v*Math.min(1,t/.02,(N-j)/SR/.05)}});
 let pk=1e-6;for(const v of o)pk=Math.max(pk,Math.abs(v));for(let i=0;i<L;i++)o[i]*=.5/pk;return A}

/* ---------- finding the sung tune in an uploaded song: what's loudest, pitched and dead centre ---------- */
const MP={side:1.2,pw:.8,piv:400,H:5,dec:.6,sub:.8,th:.42};
async function melody(buf,say){const sr=22050,oc=new OfflineAudioContext(2,Math.ceil(buf.duration*sr),sr),sc=oc.createBufferSource();sc.buffer=buf;sc.connect(oc.destination);sc.start();const rb=await oc.startRendering();return DSP.run('melodyX',[rb.getChannelData(0).slice(),rb.getChannelData(1).slice()],say)}
async function melodyX(x,z,say){const sr=22050,N=4096,H=512,F=Math.max(0,Math.floor((x.length-N)/H));
 const cs=new Float32Array(N/2),sn=new Float32Array(N/2),rv=new Uint16Array(N),win=new Float32Array(N),re=new Float32Array(N),im=new Float32Array(N),m=new Float32Array(1100),LO=48,S=32,sal=new Float32Array(F*S),top=new Float32Array(F);
 for(let i=0;i<N/2;i++){cs[i]=Math.cos(6.283185*i/N);sn[i]=-Math.sin(6.283185*i/N)}for(let i=0;i<N;i++){let r=0;for(let b=0;b<12;b++)if(i>>b&1)r|=1<<11-b;rv[i]=r;win[i]=.5-.5*Math.cos(6.283185*i/N)}
 const at=b=>{const i=b|0,f=b-i;return i<1098?m[i]*(1-f)+m[i+1]*f:0};
 for(let f=0;f<F;f++){const o=f*H;for(let i=0;i<N;i++){re[i]=x[o+i]*win[i];im[i]=z[o+i]*win[i]}fft(re,im,cs,sn,rv);
  for(let k=19;k<1100;k++){const a=re[k],b=im[k],c=re[N-k],d=im[N-k],lr=a+c,li=b-d,rr=b+d,ri=c-a,M=Math.hypot(lr+rr,li+ri)/4,Sd=Math.hypot(lr-rr,li-ri)/4;const fq=k*sr/N;m[k]=Math.pow(Math.max(0,M-MP.side*Sd),MP.pw)*fq/(fq+MP.piv)}
  for(let s=0;s<S;s++){let bv=0;for(const c of[-.3,0,.3]){const b=hz(LO+s+c)*N/sr;let v=0,w=1;for(let h=1;h<=MP.H;h++){v+=w*(Math.max(at(h*b),at(h*b+.5),at(h*b-.5))-MP.sub*at((h-.5)*b));w*=MP.dec}if(v>bv)bv=v}sal[f*S+s]=bv;if(bv>top[f])top[f]=bv}
  if(f%200===0){say?.(f/F);await nap()}}
 const so=[...top].sort((a,b)=>a-b),th=Math.max(1e-6,(so[Math.floor(F*.9)]||0)*MP.th),D=new Float32Array(S+1),E=new Float32Array(S+1),bk=new Uint8Array(F*(S+1)); // state S = nobody singing
 for(let f=0;f<F;f++){for(let s=0;s<=S;s++){let b=-1e9,bi=s;for(let q=Math.max(0,s-9);q<=Math.min(S-1,s+9)&&s<S;q++){const v=D[q]-(q===s?0:th*(.8+.12*Math.abs(q-s)));if(v>b){b=v;bi=q}}if(s<S){const v=D[S]-th*1.2;if(v>b){b=v;bi=S}}else{b=D[S];bi=S;for(let q=0;q<S;q++){const v=D[q]-th*1.2;if(v>b){b=v;bi=q}}}E[s]=b+(s<S?sal[f*S+s]:th);bk[f*(S+1)+s]=bi}D.set(E)}
 const path=new Uint8Array(F);let s=0;for(let i=1;i<=S;i++)if(D[i]>D[s])s=i;for(let f=F-1;f>=0;f--){path[f]=s;s=bk[f*(S+1)+s]}
 const T=f=>(f*H+N/2)/sr,out=[];for(let f=0;f<F;){let e=f;while(e<F&&path[e]===path[f])e++;if(path[f]<S){const q=out.at(-1),n={t:T(f)-H/sr/2,d:(e-f)*H/sr,p:LO+path[f]};if(n.d<.11){if(q&&n.t-q.t-q.d<.03)q.d+=n.d}else if(q&&q.p===n.p&&n.t-q.t-q.d<.06)q.d=n.t+n.d-q.t;else out.push(n)}f=e}
 let ph=0,p0=0;const v=out.filter(n=>n.d>.12);v.forEach((n,i)=>{const q=v[i-1];if(q&&(n.t-q.t-q.d>.4||n.t-p0>7)){ph++;p0=n.t}n.ph=ph;n.t=Math.round(n.t*1e3)/1e3;n.d=Math.round(n.d*950)/1e3});return v}

/* ---------- microphone ---------- */
// a song has lyrics if it's a house song with words, or the player's own song has lyrics attached; without them the mic stays off
const hasLy=id=>{if(VOX[id])return true;const m=info(id);return!!m?.ly&&parseLy(m.ly).lines.length>0};
const NOLY="This song has no lyrics, so there's nothing to sing and the microphone stays off. Pick an instrument, or a song with words.";
let mic=null;const micGone=()=>{try{const p=document.permissionsPolicy||document.featurePolicy;return!!p&&!p.allowsFeature('microphone')}catch(e){return false}};
const NOMIC="This online page isn't allowed to use a microphone. Open the downloaded PC copy of the game in Chrome or Edge to sing.";
async function micOn(){if(mic?.st.active)return mic;if(micGone()||!navigator.mediaDevices?.getUserMedia)throw Error(NOMIC);const s=S.set,want={echoCancellation:s.echo!==false,noiseSuppression:false,autoGainControl:false};let st;
 try{try{st=await navigator.mediaDevices.getUserMedia({audio:s.mic?{...want,deviceId:{exact:s.mic}}:want})}catch(e){if(!s.mic||e.name==='NotAllowedError')throw e;st=await navigator.mediaDevices.getUserMedia({audio:want})}}
 catch(e){throw Error(e.name==='NotAllowedError'?'The microphone is blocked. Allow it from the icon in the address bar, then try again.':e.name==='NotFoundError'?'No microphone was found. Plug one in and try again.':"The microphone couldn't be opened. Close other programs that use it and try again.")}
 const c=audio(),src=c.createMediaStreamSource(st),an=c.createAnalyser();an.fftSize=2048;src.connect(an);mic={st,src,an,b:new Float32Array(2048),lvl:0,m:null,lat:.03+(st.getAudioTracks()[0].getSettings().latency||.02)};return mic}
function micOff(){if(!mic)return;mic.st.getTracks().forEach(t=>t.stop());mic.src.disconnect();mic=null}
function pitchOf(b,sr,gate){const n=b.length>>1,x=new Float32Array(n);let e=0;for(let i=0;i<n;i++){x[i]=(b[2*i]+b[2*i+1])/2;e+=x[i]*x[i]}const rms=Math.sqrt(e/n);if(rms<gate)return{rms,m:null};
 const r=sr/2,a=Math.floor(r/1000),z=Math.min(Math.ceil(r/70),n>>1),W=n-z,v=new Float32Array(z+2);let mx=0;for(let l=a;l<=z;l++){let c=0,q=0;for(let i=0;i<W;i++){const p=x[i],d=x[i+l];c+=p*d;q+=p*p+d*d}v[l]=2*c/(q||1)}
 let l=a;while(l<z&&v[l]>0)l++;for(let i=l;i<=z;i++)if(v[i]>mx)mx=v[i];if(mx<.6)return{rms,m:null};for(;l<z;l++)if(v[l]>mx*.9&&v[l]>=v[l-1]&&v[l]>=v[l+1])break;const d=v[l-1]-2*v[l]+v[l+1],q=l+(d?clamp(.5*(v[l-1]-v[l+1])/d,-.5,.5):0);return{rms,m:69+12*Math.log2(r/q/440)}}
function listen(){if(!mic)return null;mic.an.getFloatTimeDomainData(mic.b);const r=pitchOf(mic.b,ac.sampleRate,S.set.gate);mic.lvl=r.rms;return mic.m=r.m}

