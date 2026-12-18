# Save to a file and load it back: best scores, career and settings come back; a bad file is refused
import asyncio,os,json
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=await b.new_page(viewport={'width':1200,'height':760},accept_downloads=True);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));E=pg.evaluate
    await pg.goto('file://'+os.path.abspath('test.html'));await E("T.ev('X3&&(X3.lock=true)')")
    await E("T.ev(\"S.best={s1g1:{score:12345,stars:4,fc:false}};S.car={name:'The Loose Cables',part:'g',diff:1,cash:999,fans:42,gigs:3,stars:{},gear:{},sets:{},goals:{}};S.chars=[];rebind();S.set.ui='metal';save();show('setup')\")")
    async with pg.expect_download() as d:await E("document.getElementById('svOut').click()")
    dl=await d.value;path='/tmp/sv.json';await dl.save_as(path);j=json.load(open(path));print('file',dl.suggested_filename,j['game'],j['save']['chars'][0]['cash'])
    assert j['game']=='Strayborn' and j['save']['best']['s1g1']['score']==12345
    await E("T.ev(\"S.best={};S.chars=[];S.car=null;S.set.ui='poster';save();show('setup')\")")
    open('/tmp/bad.json','w').write('{"hello":1}')
    await pg.set_input_files('#svFile','/tmp/bad.json');await pg.wait_for_timeout(300);t=await E("document.body.innerText");assert "isn't a Strayborn save" in t
    await pg.set_input_files('#svFile',path);await pg.wait_for_function("document.getElementById('pBody').innerText.includes('Load this save')")
    print(await E("document.getElementById('pBody').innerText.replace(/\\n+/g,' | ')"))
    await E("document.querySelector('#pBody .go').click()");await pg.wait_for_timeout(500)
    r=await E("T.ev('[S.best.s1g1?.score,S.car?.cash,S.set.ui,JSON.parse(localStorage.getItem(\"backline-v1\")).chars[0].fans]')");print('after load',r);assert r==[12345,999,'metal',42]
    print('errs',errs);assert not errs;await b.close()
asyncio.run(main())
