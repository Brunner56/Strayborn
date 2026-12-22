# An uploaded song: listened to in the browser, gets guitar, bass and drum charts, and a song saved before note-listening existed is listened to again once
import asyncio,os,sys
from playwright.async_api import async_playwright
async def main():
  wav=sys.argv[1] if len(sys.argv)>1 else 'music/Rush_to_Victory.mp3'
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required'])
    pg=await b.new_page(viewport={'width':1200,'height':760});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));E=pg.evaluate
    await pg.goto('file://'+os.path.abspath('test.html'));await E("T.ev('X3&&(X3.lock=true)');T.S.set.gfx='classic';T.ev(\"show('songs')\")")
    await pg.set_input_files('#file',wav);await pg.wait_for_function("T.ev('mine.length')>0",timeout=200000)
    q="T.ev('(()=>{const a=mine[0].an;return[a.tn,a.up,a.bpm,a.ev.g.length,new Set(a.ev.g.map(e=>e.p)).size,new Set(a.ev.b.map(e=>e.p)).size,a.ev.g.filter(e=>e.lead).length]})()')"
    r=await E(q);print('tn, up, bpm, guitar notes, guitar pitches, bass pitches, lead',r);assert r[0]==1 and r[4]>4 and r[5]>2
    c=await E("(async()=>{const id=T.ev('mine[0].id'),pl=(await T.ev('loadSong')(id)).plan;return ['g','r','b','d'].map(x=>[0,1,2,3,4].map(d=>T.ev('chart')(pl,x,d,x!=='d').length))})()");print('charts g r b d',c)
    for v in c:assert all(x>10 for x in v) and v==sorted(v)
    # as saved by an older version: no listening mark, rough pitches
    await E("T.ev('delete mine[0].an.tn;delete mine[0].an.up;for(const e of mine[0].an.ev.b)e.p=30;cache.clear()')")
    await E("T.ev('loadSong(mine[0].id)')");r2=await E(q);print('listened again',r2);assert r2[0]==1 and r2[5]==r[5]
    print('errs',errs);assert not errs;await b.close()
asyncio.run(main())
