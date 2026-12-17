import asyncio,sys
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--autoplay-policy=no-user-gesture-required']);pg=await b.new_page(viewport={'width':1400,'height':800});errs=[];pg.set_default_timeout(150000)
    pg.on('pageerror',lambda e:errs.append(str(e)+str(e.stack)[:400]));E=pg.evaluate
    await pg.goto('file://'+__import__('os').path.abspath('test.html'))
    async def play(n,parts,song,at,shot,gfx):
      await E("g=>{T.S.set.gfx='classic'}",0);await E("T.ev('show(\"quick\")')");await E(f"document.querySelector('#qCrew [data-n=\"{n}\"]').click()")
      for i,x in enumerate(parts):await pg.select_option(f'#qCrewp{i}',x)
      await E("document.querySelector('#qBot').checked||document.querySelector('#qBot').click()")
      await E(f"T.S.set.gfx='{gfx}'");await E(f"document.querySelector('[data-play^={song}]').click()");await pg.wait_for_function("T.G&&!T.G.loading");await E(f"T.G.t0=T.ev('ac.currentTime')-{at}");await pg.wait_for_timeout(2500)
      await E('window._r=window.requestAnimationFrame,window.requestAnimationFrame=()=>0');await pg.wait_for_timeout(500);await pg.screenshot(path=shot);print(shot,await E("[T.G.ly&&T.G.ly.length,T.G.P.map(p=>p.part+p.notes.length+':'+Math.round(p.score)).join()]"))
      await E("window.requestAnimationFrame=window._r;T.S.set.gfx='classic';T.ev('stopAudio()');T.ev('G=null')")
    await play(4,'gbdv','s2',24,'p2.png','high');await play(3,'gbd','s5',24,'p4.png','low')
    print(errs);await b.close()
asyncio.run(main())
