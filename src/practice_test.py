# Practice: only the chosen stretch is charted, the song plays from just before it, a pass loops and speeds up after a clean run
import asyncio,os
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required'])
    pg=await b.new_page(viewport={'width':1200,'height':760});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));E=pg.evaluate
    await pg.goto('file://'+os.path.abspath('test.html'));await E("T.ev('X3&&(X3.lock=true)');T.S.set.gfx='low'")
    await E("T.ev(\"S.set.n=1;S.set.crew=null;S.set.part='g';S.set.diff=1;S.set.lay='five';crewOf(S.set);show('quick')\")")
    n=await E("document.querySelectorAll('#qList [data-prac]').length");print('practice buttons',n);assert n>=8
    await E("document.querySelector('#qList [data-prac=\"s4\"]').click()")
    secs=await E("T.ev('secsOf(\"s4\")')");print('sections',[(s['n'],round(s['a'],1),round(s['b'],1)) for s in secs])
    await E("$=id=>document.getElementById(id);$('prA').value='2';$('prB').value='2';$('prR').value='0.8';$('prL').checked=true;$('prU').checked=true;document.querySelector('#pBody .go').click()")
    await pg.wait_for_function("T.G&&!T.G.loading",timeout=300000)
    r=await E("(()=>{const G=T.G,N=G.P[0].notes,pr=G.pr;return [N.length,N[0].t,N.at(-1).t,pr.a,pr.b,G.rate,T.ev('now()')]})()");print('notes, first, last, a, b, rate, now',r)
    assert r[0]>0 and r[1]>=r[3]-.02 and r[2]<r[4] and r[5]==0.8 and r[6]<r[3]
    # bot a clean pass by hand, then jump past the end: it should loop at 85%
    await E("T.ev('G.o.bot=true')");await E(f"T.ev('step({r[4]-.05})')");await E("T.ev('G.o.bot=false')")
    hits=await E("[T.G.P[0].hits,T.G.P[0].tot]");print('hits',hits);assert hits[0]==hits[1]
    await E(f"T.ev('step({r[4]+1})')")
    s=await E("(()=>{const G=T.G;return [G.pr.pass,G.rate,G.P[0].idx,G.P[0].hits,G.P[0].notes.every(n=>!n.st),G.src.length,T.ev('now()')<G.pr.a]})()");print('after loop: pass, rate, idx, hits, reset, sources, before stretch',s)
    assert s[0]==1 and abs(s[1]-.85)<1e-9 and s[2]==0 and s[3]==0 and s[4] and s[5]>0 and s[6]
    # without loop the stretch ends with a result
    await E("T.ev('G.pr.loop=false')");await E(f"T.ev('step({r[4]+1})')");g=await E("T.G");print('ended',g is None);assert g is None
    t=await E("document.getElementById('pBody').innerText");assert "Practice scores aren't saved" in t
    print('errs',errs);assert not errs;await b.close()
asyncio.run(main())
