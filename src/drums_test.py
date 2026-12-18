# Pro drums: cymbal lanes, and a fill that opens when Voltage is ready; free hits inside it cost nothing, the note after it fires Voltage
import asyncio,os,sys
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required'])
    pg=await b.new_page(viewport={'width':1400,'height':800});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));E=pg.evaluate
    await pg.goto('file://'+os.path.abspath('test.html'));await E("T.ev('X3&&(X3.lock=true)')");shot=len(sys.argv)>1
    if not shot:await E("T.S.set.gfx='low'")
    await E("T.ev(\"S.set.n=1;S.set.crew=null;S.set.part='d';S.set.diff=3;crewOf(S.set);start({song:'s4',crew:line(S.set),nofail:true,venue:2,quit(){},done(){}})\")")
    await pg.wait_for_function("T.G&&!T.G.loading",timeout=300000)
    f=await E("T.G.P[0].fills");print('fills',[(round(x['a'],1),round(x['b'],1)) for x in f]);assert len(f)>=4
    cy=await E("T.G.P[0].notes.filter(n=>n.l.includes(1)||n.l.includes(3)).length");print('cymbal notes',cy);assert cy>0
    a=f[1]['a'];bb=f[1]['b']
    # without Voltage ready: no fill
    await E(f"T.ev('now=()=>window.TT');window.TT={a-2};T.ev('G.P[0].volt=.2;G.P[0].idx=G.P[0].notes.findIndex(n=>n.t>{a-2.5});step(window.TT)')")
    r=await E("[T.G.P[0].notes.filter(n=>n.st===3).length,!!T.G.P[0].fw]");print('not ready',r);assert r==[0,False]
    a=f[2]['a'];bb=f[2]['b']
    await E(f"window.TT={a-2};T.ev('G.P[0].volt=.7;G.P[0].streak=30;G.P[0].idx=G.P[0].notes.findIndex(n=>n.t>{a-2.5});step(window.TT)')")
    r=await E("(()=>{const p=T.G.P[0];return [p.notes.filter(n=>n.st===3).length,!!p.fw,p.notes.filter(n=>n.act).length,p.tot]})()");print("fill opened: free notes, open, act, tot",r,await E("[T.G.P[0].fills.map(f=>f.done),T.G.P[0].volt,T.G.P[0].on,T.G.P[0].out,window.TT]"));assert r[0]>0 and r[1] and r[2]==1
    # free hits in the fill: no ghost penalty
    await E(f"window.TT={a+.3};T.ev('step(window.TT);G.P[0].streak=10;G.P[0].crowd=.5')");c0=await E("[T.G.P[0].streak,T.G.P[0].crowd]")
    await E("T.ev('hitLane(G.P[0],2);hitLane(G.P[0],0)')");c1=await E("[T.G.P[0].streak,T.G.P[0].crowd]");print('streak/crowd before, after free hits',c0,c1);assert c0==c1
    # the note after the fill fires Voltage
    t=await E("T.G.P[0].notes.find(n=>n.act).t");l=await E("T.G.P[0].notes.find(n=>n.act).l[0]")
    await E(f"window.TT={t};T.ev('step(window.TT);hitLane(G.P[0],{l})')");on=await E("T.G.P[0].on");print('voltage on',on);assert on
    if shot:
      a=f[1]['a'];await E(f"T.ev('for(const f of G.P[0].fills)f.done=0;for(const n of G.P[0].notes)n.st=0;G.P[0].on=false;G.P[0].volt=.8;G.P[0].fw=null;G.P[0].idx=G.P[0].notes.findIndex(n=>n.t>{a-3})');window.TT={a}-1.0;T.ev('step(window.TT)')")
      await pg.wait_for_timeout(2500);await E('window._r=window.requestAnimationFrame,window.requestAnimationFrame=()=>0');await pg.wait_for_timeout(400);await pg.screenshot(path=sys.argv[1],timeout=120000)
    print('errs',errs);assert not errs;await b.close()
asyncio.run(main())
