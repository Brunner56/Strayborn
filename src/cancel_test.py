import asyncio
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required'])
    pg=await b.new_page(viewport={'width':1400,'height':800});pg.set_default_timeout(200000);errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)+str(e.stack)[:500]))
    await pg.goto('file://'+__import__('os').path.abspath('test.html'));E=pg.evaluate;await pg.wait_for_timeout(9000);await pg.screenshot(path='hm.png',timeout=120000)
    go="T.S.set.n=1;T.ev('crewOf(S.set)');T.ev(\"start({song:'s2',crew:line(S.set),bot:true,venue:1,quit(){window.QUIT=1;show('home')},done(){}})\");0"
    await E(go);await pg.wait_for_timeout(5000);await pg.click('#loadNo');print('cancel',await E("[window.QUIT,T.G,document.getElementById('play').hidden]"));await pg.wait_for_timeout(6000);print('still off',await E("[T.G,document.getElementById('play').hidden]"))
    await E(go);await pg.wait_for_function("!document.getElementById('loadGo').hidden");await pg.screenshot(path='ld1.png',timeout=120000);await pg.click('#loadGo');await pg.wait_for_function("T.G&&!T.G.loading");print('skipped ok');print('errs',errs);await b.close()
asyncio.run(main())
