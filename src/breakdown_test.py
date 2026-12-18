# After a song: per-section accuracy strip, early/late timing chart, and a practice button for the weakest section
import asyncio,os,sys
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required'])
    pg=await b.new_page(viewport={'width':1200,'height':900},device_scale_factor=2 if len(sys.argv)>1 else 1);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));E=pg.evaluate
    await pg.goto('file://'+os.path.abspath('test.html'));await E("T.ev('X3&&(X3.lock=true)');T.S.set.gfx='low'")
    await E("T.ev(\"S.set.n=1;S.set.crew=null;S.set.part='g';S.set.diff=2;S.set.lay='five';crewOf(S.set);show('quick')\")")
    await E("document.querySelector('#qList [data-play=\"s4\"]').click()")
    await pg.wait_for_function("T.G&&!T.G.loading",timeout=300000)
    # a made-up run: strong verses, a shaky solo, hits a little late
    await E("""T.ev(`{const p=G.P[0],L=secsOf('s4');let k=0;for(const n of p.notes){const s=L.find(s=>n.t>=s.a&&n.t<s.b),solo=s.n==='Solo',miss=solo?(k++%5<2):(k++%13===0);if(!miss){good(p,n,n.l[0],(.018+Math.sin(k*1.7)*.022)*G.rate);for(const l of n.l.slice(1))good(p,n,l,0);}else n.st=2}finish(false)}`)""")
    await pg.wait_for_timeout(400)
    t=await E("document.getElementById('pBody').innerText");print(t.replace('\n',' | ')[:700])
    assert 'Section by section' in t and 'Timing' in t and 'Practice the solo' in t and 'ms late' in t
    n=await E("document.querySelectorAll('.brkS span').length");print('section cells',n);assert n==6
    if len(sys.argv)>1:await pg.screenshot(path=sys.argv[1],full_page=True)
    await E("[...document.querySelectorAll('#pBody button')].find(b=>b.textContent.startsWith('Practice the')).click()")
    v=await E("[document.getElementById('prA').value,document.getElementById('prB').value]");print('practice preselect',v);assert v==['4','4']
    if len(sys.argv)>2:await pg.screenshot(path=sys.argv[2])
    print('errs',errs);assert not errs;await b.close()
asyncio.run(main())
