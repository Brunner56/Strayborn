# Hammer-ons and pull-offs: marked in charts, played by fretting alone after a hit note, refused after a miss
import asyncio,os
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required'])
    pg=await b.new_page(viewport={'width':1200,'height':760});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));E=pg.evaluate
    await pg.goto('file://'+os.path.abspath('test.html'));await E("T.ev('X3&&(X3.lock=true)');T.S.set.gfx='low';T.S.set.mode='strum'")
    await E("T.ev(\"S.set.n=1;S.set.crew=null;S.set.part='g';S.set.diff=3;S.set.lay='five';crewOf(S.set);start({song:'s5',crew:line(S.set),nofail:true,venue:0,quit(){},done(){}})\")")
    await pg.wait_for_function("T.G&&!T.G.loading",timeout=300000)
    info=await E("(()=>{const N=T.G.P[0].notes;return [N.length,N.filter(n=>n.hp).length,T.G.P[0].strum]})()");print('notes, hopos, strum',info);assert info[1]>0 and info[2]
    # freeze the clock and play by hand: prev note strummed, then the hammer-on by fretting only
    r=await E("""(()=>{const G=T.G,p=G.P[0],N=p.notes;let i=N.findIndex((n,k)=>n.hp&&k>0&&N[k-1].l.length===1&&!N[k-1].hp);const a=N[i-1],b=N[i];
      T.ev('now=()=>window.TT');const at=t=>{window.TT=t};p.idx=i-1;p.streak=5;
      at(a.t);T.ev(`press(G.P[0],${a.l[0]})`);T.ev('strum(G.P[0])');const okA=a.st===1;
      at(b.t);if(b.l[0]<a.l[0])T.ev(`lift(G.P[0],${a.l[0]})`);else T.ev(`press(G.P[0],${b.l[0]})`);const okB=b.st===1;
      // and a miss before a hammer-on: fretting alone must not play it
      let j=N.findIndex((n,k)=>k>i+2&&n.hp&&N[k-1].l.length===1);const c=N[j-1],d=N[j];p.held=[0,0,0,0,0,0];p.idx=j-1;at(c.t+.5);T.ev('step(window.TT)');at(d.t);T.ev(`press(G.P[0],${d.l[0]})`);const noD=d.st!==1;
      return [okA,okB,noD,a.l,b.l]})()""")
    print('strummed, hammer-on, refused after miss',r);assert r[0] and r[1] and r[2]
    print('errs',errs);assert not errs;await b.close()
asyncio.run(main())
