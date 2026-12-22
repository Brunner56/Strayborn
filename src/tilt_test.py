# Tilt and whammy on a Guitar Hero Live receiver: set up just those two, then check tilt fires Voltage and whammy bends + charges
import asyncio,json,sys,os
from playwright.async_api import async_playwright
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'coop_test.py')).read().split('async def main')[0].replace("GFX=sys.argv[1] if len(sys.argv)>1 else 'low'","GFX='low'"))
REST=[128,128,128,128,8,0,0]+[0]*57
REST[19]=200 # a noisy sensor byte: changes every report and must be ignored
def rep(**k):
  a=list(REST);a[19]=(200+k.get('n',0))%256
  if k.get('tilt'):a[21]=0x40          # tilt: high byte of an accelerometer axis
  if 'wh' in k:a[3]=128+int(127*k['wh'])  # whammy
  return a
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required'])
    pg=await b.new_page(viewport={'width':1300,'height':800});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.add_init_script(HID+"localStorage.setItem('backline-v1',%s);"%json.dumps(json.dumps(OLD)))
    await pg.goto('file://'+os.path.abspath('test.html'));E=pg.evaluate;await pg.wait_for_timeout(500)
    send=lambda a:E("a=>HD[0].send(a)",a)
    await E("T.ev(\"show('setup')\")");await pg.wait_for_timeout(300)
    print('row',await E("document.querySelector('#gList .row small').textContent"))
    await E("document.querySelector('#gList [data-tilt]').click()")
    for i in range(30):await send(rep(n=i*13));await pg.wait_for_timeout(50)   # rest + noise
    print('ask1',await pg.inner_text('#gMsg'))
    for i in range(20):await send(rep(n=i*7,tilt=1));await pg.wait_for_timeout(50)
    for i in range(6):await send(rep(n=i*5));await pg.wait_for_timeout(50)
    print('ask2',await pg.inner_text('#gMsg'))
    for i in range(20):await send(rep(n=i*3,wh=1));await pg.wait_for_timeout(50)
    for i in range(6):await send(rep(n=i));await pg.wait_for_timeout(50)
    m=await E("JSON.stringify(T.S.set.maps.ghl)");print('map',m)
    M=json.loads(m);assert M['tilt']['b']==21 and M['wham']['b']==3,M
    print('row after',await E("document.querySelector('#gList .row small').textContent"))
    # in a song: tilt fires Voltage
    await E("T.ev(\"S.set.n=1;S.set.crew=null;crewOf(S.set);start({song:'s2',crew:line(S.set),nofail:true,venue:0,quit(){},done(){}})\")")
    await pg.wait_for_function("T.G&&!T.G.loading",timeout=300000)
    await E("T.G.P[0].volt=.6");await send(rep(tilt=1));await pg.wait_for_timeout(100)
    on=await E("T.G.P[0].on");print('tilt fired',on);assert on
    await send(rep());await E("T.G.P[0].on=false;T.G.P[0].volt=0")
    for k in range(6):await send(rep(wh=k%2));await pg.wait_for_timeout(20)
    print('whammy seen',await E("[T.G.P[0].wham,T.G.P[0].whm>0]"),'stem',await E("!!T.G.P[0].stem"))
    print('errs',errs);assert not errs;await b.close()
asyncio.run(main())
