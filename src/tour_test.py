# Career flavour: the booking shows tonight's rival (and sometimes a twist); beating the rival adds fans and makes the rematch harder
import asyncio,os
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=await b.new_page(viewport={'width':1200,'height':900});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));E=pg.evaluate
    await pg.goto('file://'+os.path.abspath('test.html'));await E("T.ev('X3&&(X3.lock=true)')")
    await E("T.ev(\"S.chars=[];S.car={name:'The Loose Cables',part:'g',diff:1,cash:50,fans:3,gigs:0,stars:{},gear:{},sets:{},goals:{}};rebind();save();show('career');book(1)\")")
    t=await E("document.getElementById('pBody').innerText");print(t.replace('\n',' | ')[:500]);assert "Tonight's rival: Pinstripe Mutiny" in t and '66%' in t
    nights=await E("T.ev('[0,1,2,3,4,5,6,7,8,9].map(g=>TOUR.night(2,{...S.car,gigs:g}))')");print('nights',nights);assert any(nights) and None in nights
    r=await E("T.ev('(()=>{const c=S.car,a=TOUR.after(1,c,[{acc:.9,stars:4},{acc:.8,stars:4}],\"scout\");return[a.fa,a.fm,c.rivals[1],TOUR.rivalAcc(1,c),a.html]})()')");print(r[:4]);assert r[0]==38 and r[1]==2 and r[2]==1 and abs(r[3]-.69)<1e-9
    r=await E("T.ev('(()=>{const c=S.car,a=TOUR.after(1,c,[{acc:.5,stars:2},{acc:.6,stars:2}],\"critic\");return[a.fa,a.fm,c.rivals[1]]})()')");print(r);assert r==[0,0.9,1]
    print('errs',errs);assert not errs;await b.close()
asyncio.run(main())
