# Photo mode: opens from the pause menu, hides the HUD and boards, freezes the song, orbits the camera, saves a PNG, and closes back to pause
import asyncio,os,sys
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required'])
    pg=await b.new_page(viewport={'width':1400,'height':800},accept_downloads=True);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));E=pg.evaluate
    await pg.goto('file://'+os.path.abspath('test.html'));await E("T.ev('X3&&(X3.lock=true)')")
    await E("T.ev(\"S.set.n=1;S.set.crew=null;S.set.part='g';S.set.diff=1;crewOf(S.set);start({song:'s2',crew:line(S.set),bot:true,venue:3,quit(){},done(){}})\")")
    await pg.wait_for_function("T.G&&!T.G.loading",timeout=300000);await E("T.G.t0=T.ev('ac.currentTime')-30");await pg.wait_for_timeout(2500)
    await E("T.ev('pause()')");await E("document.getElementById('photoB').click()");await pg.wait_for_timeout(2500)
    r=await E("[!!T.G.photo,!!T.G.photo?.o,getComputedStyle(document.getElementById('paused')).display,document.getElementById('photoUI').hidden]");print('photo on, cam, pause overlay, ui hidden',r);assert r==[True,True,'none',False]
    t0=await E("T.ev('now()')");o0=await E("T.G.photo.o.yaw")
    await pg.mouse.move(700,300);await pg.mouse.down();await pg.mouse.move(820,260,steps=4);await pg.mouse.up();await pg.wait_for_timeout(1500)
    o1=await E("[T.G.photo.o.yaw,T.G.photo.o.pit]");t1=await E("T.ev('now()')");print('yaw before/after',o0,o1,'clock',t0,t1);assert o1[0]!=o0 and abs(t1-t0)<.01
    if len(sys.argv)>1:await pg.screenshot(path=sys.argv[1],timeout=120000)
    async with pg.expect_download(timeout=120000) as d:await E("document.getElementById('phSave').click()")
    dl=await d.value;await dl.save_as('/tmp/photo.png');print('saved',dl.suggested_filename,os.path.getsize('/tmp/photo.png'));assert os.path.getsize('/tmp/photo.png')>50000
    await pg.keyboard.press('Escape');await pg.wait_for_timeout(300)
    r=await E("[!!T.G.photo,document.getElementById('paused').hidden,getComputedStyle(document.getElementById('paused')).display]");print('after done',r);assert r[0]==False and r[1]==False and r[2]!='none'
    print('errs',errs);assert not errs;await b.close()
asyncio.run(main())
