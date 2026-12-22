# Drum notes in one lane must stay clearly apart as the camera sees them: bare board for at least 12% of the distance between their centres (share = the least found, dep = the same by place in the queue, nearest first). Every built-in song, every difficulty: do any two drum notes in one lane share screen space, on either board? (projects each note's real mesh box)
import asyncio,os,tempfile
from playwright.async_api import async_playwright
JS="""()=>{const ev=T.ev('X3')._.ev;return ev(`(()=>{const out=[];const rec=[];const P0=put;let cap=null;put=(nm,m,c,e)=>{if(cap&&/^db(Dr|Cy)$/.test(nm))cap.push([nm,m]);return P0(nm,m,c,e)};
const gx=G.P[0],g=geo(gx);let share=1e9,dep=[9,9,9,9,9],worst=1e9,bad=0,n=0,min=1e9;for(const song of SONGS.filter(s=>/^s\\\\d/.test(s.id)||/^ost/.test(s.id)))for(let df=0;df<5;df++){const pl=song.an?.ev?song.an:T.ev("plan")(song);const N=T.ev("CHART").make(pl,'d',df,false).map(o=>({...o,st:0,hit:0}));const p={...gx,diff:df,notes:N,dbGap:null,fw:null,on:false,flash:[0,0,0,0,0,0].map(()=>-1e9)};G.plan=pl;
for(let k=0;k<N.length;k+=12){const t=N[k].t-(k%36)/120;p.idx=k;G.bi=0;cap=[];DB.draw(p,t,()=>{},0);const by={};const V=window.VPX;for(const[nm,m]of cap){const H=nm==='dbDr'?1.2:1.42,LO=nm==='dbDr'?-.02:-.05,T1=nm==='dbDr'?.49:.51;let a=1e9,b=-1e9,xs=0;const pr=(x,y,z)=>{const w=[0,1,2].map(i=>m[i]*x+m[4+i]*y+m[8+i]*z+m[12+i]);const W=V[3]*w[0]+V[7]*w[1]+V[11]*w[2]+V[15];return[(V[0]*w[0]+V[4]*w[1]+V[8]*w[2]+V[12])/W*g.W/2,(V[1]*w[0]+V[5]*w[1]+V[9]*w[2]+V[13])/W*g.H/2]};
 const c=pr(0,0,0),pts=[];for(let i=0;i<24;i++){const q=i*PI/12;pts.push(pr(cos(q)*H,LO,sin(q)*H),pr(cos(q)*H,nm==='dbDr'?.05:0,sin(q)*H),pr(cos(q)*(nm==='dbDr'?1.12:1.36),nm==='dbDr'?.38:.03,sin(q)*(nm==='dbDr'?1.12:1.36)),pr(cos(q)*(nm==='dbDr'?1.1:.3),T1,sin(q)*(nm==='dbDr'?1.1:.3)))}const lane=nm+Math.sign(m[12]);(by[lane]??=[]).push({c,pts})}
 for(const l in by){const L=by[l];for(let i=1;i<L.length;i++){const A=L[i-1],B=L[i],G_=Math.max(...[...Array(36)].map((_,k)=>{const u=cos(k*PI/18),v=sin(k*PI/18),f=q=>q[0]*u+q[1]*v;return Math.min(...B.pts.map(f))-Math.max(...A.pts.map(f))}));sp=G_/Math.hypot(B.c[0]-A.c[0],B.c[1]-A.c[1]);n++;if(sp<.12)bad++;worst=Math.min(worst,G_);share=Math.min(share,sp);const y=Math.min(4,Math.floor(i/3));dep[y]=Math.min(dep[y],sp)}}}}
put=P0;return{pairs:n,bad,worst,share,dep}})()`)}"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required'])
    s=open('test.html',encoding='utf8').read().replace('const QP={},put=','const QP={};let put=',1).replace('_:{stage,','_:{ev:x=>eval(x),stage,',1).replace("VP=view(B,g),VIS","VP=window.VPX=view(B,g),VIS",1).replace("load(q);use(1,VP,LEN);run(q);gl.clear(gl.DEPTH_BUFFER_BIT)","if(!window.NOGL){load(q);use(1,VP,LEN);run(q)}",1).replace("gl.drawArrays(gl.TRIANGLES,0,F.n);","window.NOGL||gl.drawArrays(gl.TRIANGLES,0,F.n);",1).replace("gl.depthMask(true);gl.clear(gl.DEPTH_BUFFER_BIT);gl.depthMask(false);gl.useProgram(FL.p)","window.NOGL||gl.clear(gl.DEPTH_BUFFER_BIT);gl.useProgram(FL.p)",1);tmp=os.path.join(tempfile.mkdtemp(),'overlap.html');open(tmp,'w',encoding='utf8').write(s)
    pg=await b.new_page(viewport={'width':1600,'height':900});pg.set_default_timeout(250000);await pg.goto('file://'+tmp);E=pg.evaluate
    await E("T.S.set.gfx='low';T.ev(\"S.set.n=1;S.set.crew=null;S.set.part='d';crewOf(S.set);void start({song:'s4',crew:line(S.set),bot:true,nofail:true,venue:3,quit(){},done(){}})\")")
    await pg.wait_for_function("T.G&&!T.G.loading");await E("window.requestAnimationFrame=()=>0;window.NOGL=1")
    for lay in('shell','deck'):
      await E("l=>{T.S.set.drumBoard=l}",lay);r=await E(JS);print(lay,r);assert r['pairs']>1000 and not r['bad']
    await b.close()
asyncio.run(main())
