import asyncio,json,sys
GFX=sys.argv[1] if len(sys.argv)>1 else 'low'  # low or high
from playwright.async_api import async_playwright
HID="""
const mk=n=>{const d={vendorId:0x1430,productId:0x07bb,opened:false,n,open:async()=>{d.opened=true},sendReport:async()=>{},send(a){d.oninputreport?.({data:new DataView(new Uint8Array(a).buffer)})}};return d};
window.HD=[mk(0),mk(1)];Object.defineProperty(navigator,'hid',{value:{getDevices:async()=>HD,addEventListener(){},requestDevice:async()=>[]}});
const PD=[];navigator.getGamepads=()=>PD;window.addPad=(i,id,std)=>{PD[i]={index:i,id,mapping:std?'standard':'',buttons:Array.from({length:17},()=>({pressed:false})),axes:[0,0,0,0]};const e=new Event('gamepadconnected');e.gamepad=PD[i];dispatchEvent(e)};window.PD=PD;
"""
GHL={"f":[{"b":4,"m":32},{"b":4,"m":64},{"b":4,"m":128},{"b":4,"m":16},{"b":5,"m":1},{"b":5,"m":2}],"up":{"b":1,"v":0},"dn":{"b":1,"v":255},"hp":{"b":5,"m":80},"ps":{"b":5,"m":32}}
OLD={"at":5,"set":{"gfx":GFX,"keys":['KeyS','KeyD','KeyF','KeyJ','KeyK','Enter','Space','KeyL'],"lay":"six","mode":"tap","speed":1,"vol":.85,"off":0,"part":"g","diff":2,"nofail":False,"maps":{"ghl":GHL}},"best":{"s2g2x":{"score":777,"stars":3}},"car":{"name":"Old Band","part":"d","diff":1,"cash":50,"fans":3,"gigs":0,"stars":{},"gear":{},"sets":{},"goals":{}}}
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--autoplay-policy=no-user-gesture-required'])
    c=await b.new_context(viewport={'width':1400,'height':800});pg=await c.new_page();errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)+str(e.stack)[:300]))
    await pg.add_init_script(HID+"if(!localStorage.getItem('backline-v1'))localStorage.setItem('backline-v1',%s);"%json.dumps(json.dumps(OLD)))
    await pg.goto('file://'+__import__('os').path.abspath('test.html'));E=pg.evaluate;await pg.wait_for_timeout(300)
    print('two HID',await E("T.ctls.map(c=>[c.key,c.name])"))
    ready=lambda:pg.wait_for_function("T.G&&!T.G.loading",timeout=90000)
    await pg.click('[data-go=quick]');print('old best shown',await pg.inner_text('#qList .row:has([data-play=s2])'),await E("[T.S.set.n,T.ev('crewKey(line(S.set))')]"))
    await pg.click('[data-play=s2]');await ready();print('solo',await E("T.G.P.map(p=>[p.part,p.dev,p.six,p.strum,!!T.G.all])"))
    # solo: hid frets+strum
    seek="i=>{const G=T.G,n=G.P[0].notes[i];G.t0+=0;G.t0=T.ev('ac.currentTime')-n.t/G.rate-.0}"
    await pg.keyboard.press('Escape');await pg.click('#quit')
    # 4 players: lead hid1 six, bass hid2 six, drums keyboard, vocals
    await pg.click('#qCrew [data-n="4"]');print('assign4',await E("T.ev('assign(line(S.set)).map(devName)')"))
    await pg.click('[data-play=s2]');await ready()
    res=await E("""async()=>{const G=T.G,P=G.P,out={};const ev=T.ev;ev('listen=()=>window.SING?(G.vx.cur?G.vx.cur.p-12+.3:60):null');window.SING=1;
      // drive everyone perfectly from the outside through their own device
      const rp=(six)=>{const a=[128,128,128,128,8,0,0];for(const l of six){const m=[[4,32],[4,64],[4,128],[4,16],[5,1],[5,2]][l];a[m[0]]|=m[1]}return a};
      ev('S.set.off=0');const K=T.S.set.keys;const t0=performance.now();let done=[0,0,0];G.t0-=12; // skip ahead, then take stock
      await new Promise(r=>setTimeout(r,200));const base=P.map(p=>({h:p.hits,i:p.idx}));P.forEach(p=>{p.crowd=1});
      while(performance.now()-t0<14000){await new Promise(r=>requestAnimationFrame(r));if(!T.G)break;const t=ev('now()');
        [0,1].forEach(k=>{const p=P[k],n=p.notes[p.idx];if(n&&!n.st&&t>=n.t-.01&&done[k]!==n){done[k]=n;const a=rp(n.l);HD[k].send(a);const b=[...a];b[1]=255;HD[k].send(b);HD[k].send(a)}});
        {const p=P[2],n=p.notes[p.idx];if(n&&!n.st&&t>=n.t-.01&&done[2]!==n){done[2]=n;for(const l of n.l){dispatchEvent(new KeyboardEvent('keydown',{code:K[l]}));dispatchEvent(new KeyboardEvent('keyup',{code:K[l]}))}}}}
      return P.map((p,k)=>[p.part,p.dev,'hit',p.hits-base[k].h,'of',p.notes.slice(base[k].i,p.idx).reduce((a,n)=>a+n.l.length,0),'streak',p.streak])}""")
    print('independent play',res)
    await pg.screenshot(path='c4.png')
    # knock-out and rescue
    print('ko',await E("""async()=>{const P=T.G.P,w=m=>new Promise(r=>setTimeout(r,m));P[1].crowd=.001;P[1].crowd=-1;await w(120);const a=P[1].out;await w(300);window.SHOT=1;const c0=P[0].crowd;await w(1000);const dr=P[0].crowd;P[2].volt=.6;dispatchEvent(new KeyboardEvent('keydown',{code:'Space'}));await w(60);return{out:a,c0,dr,back:!P[1].out,on:P[2].on,fires:P[2].fires}}"""))
    await E("T.ev('finish(false)')");await pg.wait_for_timeout(200);await pg.screenshot(path='res.png');print('best keys',await E("Object.keys(T.S.best)"))
    print('silence',await E("window.SING=0"))
    await pg.get_by_text('Pick another song').click();
    # setlist with 3 players
    await pg.locator('#quick [data-go=home]').click();await pg.click('[data-go=setlist]');await pg.click('#lCrew [data-n="3"]');await pg.select_option('#lFrom','house');await pg.click('[data-rand="3"]');await pg.click('#lGo')
    for i in range(3):
      await ready();print('set song',i+1,await E("[T.G.o.title,T.G.P.length]"));await E("T.ev('finish(false)')");await pg.wait_for_timeout(300)
    print('set end',(await pg.inner_text('#pBody'))[:120].replace('\n',' | '))
    await pg.get_by_text('Back to setlist').click();await pg.locator('#setlist [data-go=home]').click()
    # career migrated
    await pg.click('[data-go=career]');await pg.click('[data-gig="0"]');print('career crew',await E("T.ev('crewTxt(line(S.car))')"));
    await pg.click('#bCrew [data-n="2"]');await pg.select_option('#bCrewp1','v');await pg.screenshot(path='book.png',full_page=True);await pg.locator('#pBody [data-act="0"]').click()
    for i in range(2):
      await ready();print('gig',await E("[T.G.o.title,T.G.P.map(p=>p.part+':'+p.dev).join()]"))
      if i==0:
        await pg.keyboard.press('Escape');await pg.click('#restart');await pg.wait_for_timeout(200);await ready()
      await E("T.ev('finish(false)')");await pg.wait_for_timeout(200);await pg.locator('#pBody .go').first.click()
    print('wrap',(await pg.inner_text('#pBody'))[:100].replace('\n',' | '),await E("[T.S.car.gigs,T.S.car.n]"))
    # solo singer + band fail by silence
    await E("T.ev('show(\"quick\")')");await pg.click('#qCrew [data-n="1"]');await pg.select_option('#qCrewp0','v');await pg.click('[data-play=s7]');await ready();await E("window.SING=1;T.G.o.nofail=true;T.G.t0-=14");await pg.wait_for_timeout(2500);await pg.screenshot(path='sv.png')
    print('solo vox',await E("T.G.P.map(p=>[p.hits,p.idx,p.streak])"));await E("window.SING=0;T.G.o.nofail=false;T.G.P[0].crowd=.02");
    await pg.wait_for_function("!T.G",timeout=20000);print('failed screen:',(await pg.inner_text('#pBody'))[:60])
    # phone
    await pg.set_viewport_size({'width':390,'height':780});await E("T.ev('show(\"quick\")')");await pg.click('#qCrew [data-n="4"]');await pg.screenshot(path='ph0.png');print('overflow',await E("document.documentElement.scrollWidth"));await pg.check('#qBot');await pg.click('[data-play=s2]');await ready();await E("T.G.t0-=14");await pg.wait_for_timeout(1500);await pg.screenshot(path='ph.png')
    print('errs',errs);await b.close()
asyncio.run(main())
