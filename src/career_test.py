import asyncio,json
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required','--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream']);pg=await b.new_page(viewport={'width':1300,'height':850});errs=[];pg.set_default_timeout(60000)
    pg.on('pageerror',lambda e:errs.append(str(e)+str(e.stack)[:400]));pg.on('console',lambda m:m.type=='error' and 'ERR_' not in m.text and len(errs)<6 and errs.append(m.text[:700]))
    await pg.goto('file://'+__import__('os').path.abspath('test.html'));E=pg.evaluate;await E("T.ev('X3.lock=true');T.S.set.gfx='low'")
    await pg.click('#bCareer');await pg.click('[data-new]');print('locked',await E("[...document.querySelectorAll('.zoo button:disabled b')].map(x=>x.textContent)"))
    await pg.click('[data-a=meerkat]');await pg.click('#lkI [data-o=f5]');await pg.fill('#mWho','Dusty');await pg.fill('#mBand','The Diggers');await pg.select_option('#mCrewp0','b');await pg.click('#mGo');await pg.wait_for_timeout(600)
    print('char',await E("JSON.stringify([T.S.car.who,T.S.car.animal,T.S.car.eq.fur,T.S.car.cash,T.S.car.part,T.S.chars.length])"))
    await pg.click('[data-tab=locker]');await pg.click('[data-s=shirt]');await pg.click('[data-o=c5]');print('poor:',await pg.inner_text('#lkB'))
    await E("T.S.car.cash=5000");await pg.click('[data-s=pants]');await pg.click('[data-s=shirt]');await pg.click('[data-o=c5]');await pg.click('#lkBuy');await pg.click('[data-s=head]');await pg.click('[data-o=h7]');await pg.wait_for_timeout(2500);await pg.screenshot(path='L1.png');await pg.click('#lkBuy');await pg.click('[data-s=b]');await pg.click('[data-o=l3]');await pg.click('#lkBuy');print('bought',await E("JSON.stringify([T.S.car.cash,T.S.car.own,T.S.car.eq.shirt,T.S.car.eq.head,T.S.car.eq.b])"))
    # gig at venue 1
    await E("for(const k of['0-0','0-1'])T.S.car.stars[k]=5;T.ev(\"tab='tour';show('career')\")");await pg.wait_for_timeout(1500);await pg.click('[data-gig="1"]');await pg.click('#bCrew [data-n="2"]');print('book chars',await E("[...document.querySelectorAll('#bCrew select')].map(s=>s.id+':'+s.value)"))
    await pg.locator('#pBody [data-act="0"]').click()
    for i in range(2):
      await pg.wait_for_function("T.G&&!T.G.loading&&(T.G.o.nofail=true)",timeout=90000);await pg.wait_for_timeout(1200)
      if i==0:print('cast',await E("JSON.stringify(Object.entries(T.G.cast||{}).map(([k,c])=>[k,c.who]))"));await E("T.G.t0-=10");await pg.wait_for_timeout(1500);await pg.screenshot(path='L2.png')
      await E("T.G.P.forEach(p=>p.hits=p.tot*.9|0);T.ev('finish(false)')");await pg.wait_for_timeout(300);await pg.locator('#pBody .go').first.click();await pg.wait_for_timeout(300)
    await pg.wait_for_timeout(1500);print('wrap:',(await pg.inner_text('#pBody')).replace('\n',' | ')[:420]);await pg.screenshot(path='L3.png');print('zoo',await E("T.S.zoo"))
    # second character starts clean, raccoon available
    await E("T.ev(\"show('home')\")");await pg.click('#bCareer');await pg.click('#cAll');await pg.wait_for_timeout(800);await pg.screenshot(path='L4.png');await pg.click('[data-new]');await pg.click('[data-a=raccoon]');await pg.fill('#mWho','Bandit');await pg.select_option('#mCrewp0','d');await pg.click('#mGo');print('second',await E("JSON.stringify([T.S.car.who,T.S.car.cash,T.S.car.own,T.S.chars.map(c=>c.who+':'+c.cash)])"))
    # coop in quick play with both characters
    await E("T.ev(\"show('quick')\")");await pg.click('#qCrew [data-n="2"]');await pg.select_option('#qCrewp0','d');await pg.select_option('#qCrewp1','b');await pg.select_option('#qCrewh1',label='Dusty');await pg.check('#qBot');await pg.click('[data-play=s4]');await pg.wait_for_function("T.G&&!T.G.loading&&(T.G.o.nofail=true)",timeout=90000);await E("T.G.t0-=9");await pg.wait_for_timeout(2000);print('coop cast',await E("JSON.stringify(Object.entries(T.G.cast||{}).map(([k,c])=>[k,c.who]))"));await pg.screenshot(path='L5.png');await pg.keyboard.press('Escape');await pg.click('#quit')
    await pg.reload();await pg.wait_for_timeout(800);print('persist',await E("JSON.stringify([T.S.car.who,T.S.chars.length,T.S.zoo])"));
    await pg.set_viewport_size({'width':390,'height':780});await pg.click('#bCareer');await pg.click('[data-tab=locker]');await pg.wait_for_timeout(1500);await pg.screenshot(path='L6.png');print('w',await E("document.documentElement.scrollWidth"));print(errs);await b.close()
asyncio.run(main())
