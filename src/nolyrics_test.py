import asyncio,os,sys
from playwright.async_api import async_playwright
SRC=sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.abspath(__file__))
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--autoplay-policy=no-user-gesture-required'])
    pg=await (await b.new_context(viewport={'width':1400,'height':800})).new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.add_init_script("window.__mic=0;const g=navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);navigator.mediaDevices.getUserMedia=c=>{window.__mic++;return g(c)}")
    await pg.goto('file://'+os.path.join(SRC,'test.html'));E=pg.evaluate;await E("T.S.set.gfx='classic'")
    print('hasLy s1:',await E("T.ev('hasLy(\"s1\")')"),' unknown song:',await E("T.ev('hasLy(\"zz\")')"))
    await E("T.ev('mine.push({id:\"m1\",t:\"Mine\",a:\"x\",an:{bpm:120},dur:100}),mine.push({id:\"m2\",t:\"Mine2\",a:\"x\",an:{bpm:120},dur:100,ly:\"[00:01.00]hello\"})')")
    print('own song no lyrics:',await E("T.ev('hasLy(\"m1\")')"),' own song with lyrics:',await E("T.ev('hasLy(\"m2\")')"))
    await E("T.ev('delete VOX.s1')")  # pretend house song s1 has no words
    print('s1 now:',await E("T.ev('hasLy(\"s1\")')"))
    await E("T.ev('show(\"quick\")')");await pg.wait_for_timeout(300)
    print('row tag:',[t for t in (await pg.inner_text('#quick')).split('\n') if 'mic off' in t])
    # solo vocalist
    q=[]
    await E("""T.ev(`start({song:'s1',crew:[{part:'v',diff:1}],quit:()=>window.__q=1,done:()=>0})`)""");await pg.wait_for_timeout(800)
    print('solo singer: G=',await E("!!T.G"),'quit=',await E("window.__q"),'mic opens=',await E("window.__mic"),'toast=',await E("[...document.querySelectorAll('[role=status]')].map(d=>d.textContent).join(' | ')"))
    # band with singer
    await E("""T.ev(`start({song:'s1',crew:[{part:'g',diff:1},{part:'v',diff:1}],bot:false,quit:()=>0,done:()=>0})`)""")
    await pg.wait_for_function("T.G&&!T.G.loading",timeout=120000)
    print('band: players=',await E("T.G.P.map(p=>p.part).join(',')"),'crew=',await E("T.G.o.crew.map(c=>c.part).join(',')"),'mic opens=',await E("window.__mic"),'toast=',await E("[...document.querySelectorAll('[role=status]')].map(d=>d.textContent).join(' | ')"))
    await E("T.ev('stopAudio()')")
    # house song with words still opens mic
    await E("""T.ev(`G=null,start({song:'s2',crew:[{part:'v',diff:1}],quit:()=>0,done:()=>0})`)""")
    await pg.wait_for_function("T.G&&!T.G.loading",timeout=120000)
    print('s2 singer: players=',await E("T.G.P.map(p=>p.part).join(',')"),'mic opens=',await E("window.__mic"))
    print('errors:',errs);await b.close()
asyncio.run(main())
