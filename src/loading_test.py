import asyncio,time
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required'])
    pg=await b.new_page(viewport={'width':1400,'height':800});pg.set_default_timeout(200000);errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)+str(e.stack)[:500]));pg.on('console',lambda m:m.type in('error','warning') and 'ERR_' not in m.text and len(errs)<8 and errs.append(m.text[:500]))
    await pg.goto('file://'+__import__('os').path.abspath('test.html'));E=pg.evaluate
    print(await pg.title(), await E("T.ev(\"indexedDB?1:0\")"))
    await E("T.S.set.n=1;T.ev('crewOf(S.set)');")
    await E("window.ARG=null;T.ev(\"start({song:'s2',crew:line(S.set),bot:true,venue:3,quit(){window.QUIT=1},done(){}})\");0")
    t=time.time();n=0;last=''
    while time.time()-t<260:
      s=await E("[document.getElementById('loadP').textContent,document.getElementById('loadH').textContent.length,!!(T.G&&!T.G.loading),document.getElementById('load').hidden]")
      if s[0]!=last:print(round(time.time()-t,1),s,flush=True);last=s[0]
      if n==0 and time.time()-t>12:n=1;await pg.screenshot(path='ld1.png',timeout=120000)
      if s[2]:break
      await pg.wait_for_timeout(400)
    await E("T.G.t0=T.ev('ac.currentTime')-24");await pg.wait_for_timeout(2500)
    await E('window.requestAnimationFrame=()=>0');await pg.wait_for_timeout(400);await pg.screenshot(path='ld2.png',timeout=120000)
    print('errs',errs);await b.close()
asyncio.run(main())
