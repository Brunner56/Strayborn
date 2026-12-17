import asyncio,sys,json
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--autoplay-policy=no-user-gesture-required'])
    c=await b.new_context(viewport={'width':1400,'height':800});pg=await c.new_page();pg.set_default_timeout(120000);errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)+str(e.stack)[:400]));pg.on('console',lambda m:m.type in('error','warning') and 'ERR_' not in m.text and len(errs)<8 and errs.append(m.text[:500]))
    await pg.goto('file://'+__import__('os').path.abspath('test.html'));E=pg.evaluate
    print('gl',await E("T.ev('!!X3')"),await E("T.ev('X3&&(X3.lock=true)')"));await pg.wait_for_timeout(2500);await pg.screenshot(path='h.png');print(await E("(()=>{const r=document.getElementById('hGl').getBoundingClientRect(),g=document.getElementById('gl');return[r.width,r.height,g.width,g.height,getComputedStyle(g).height,JSON.stringify(T.ev('X3.info'))]})()"))
    async def play(n,parts,song,at,shot,ven,six=False,volt=False,size=None):
      if size:await pg.set_viewport_size({'width':size[0],'height':size[1]})
      await E("a=>{const S=T.S;S.set.lay=a[2]?'six':'five';S.set.n=a[0];T.ev('crewOf(S.set)');a[1].forEach((x,i)=>{S.set.crew[i]={part:x,diff:2,lay:a[2]?'six':'five'}})}",[n,parts,six])
      await E("a=>{T.ev('Promise').resolve();window.ARG=a;T.ev(\"start({song:ARG[0],crew:line(S.set),bot:true,venue:ARG[1],quit(){},done(){}})\")}",[song,ven])
      print(errs) if errs else 0;await pg.wait_for_function("T.G&&!T.G.loading",timeout=100000);await E(f"T.G.t0=T.ev('ac.currentTime')-{at}");await pg.wait_for_timeout(2500)
      if volt:
        await E("T.G.P[0].volt=1;T.ev('fire(G.P[0])')");await pg.wait_for_timeout(900)
      await E('window._r=window.requestAnimationFrame,window.requestAnimationFrame=()=>0');await pg.wait_for_timeout(400);await pg.screenshot(path=shot,timeout=120000);await E("window.requestAnimationFrame=window._r;T.ev('stopAudio()');T.ev('G=null')")
    for a in json.loads(sys.argv[1]):await play(*a)
    print('errs',errs);await b.close()
asyncio.run(main())
