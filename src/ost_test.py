# The menu tracks are playable songs: listed, load the real recording, and chart every part at every difficulty
import asyncio,os,json
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required'])
    pg=await b.new_page(viewport={'width':1200,'height':760});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));E=pg.evaluate
    await pg.goto('file://'+os.path.abspath('test.html'));await E("T.ev('X3&&(X3.lock=true)');T.S.set.gfx='low'")
    ids=await E("T.ev('SONGS.filter(s=>s.ost).map(s=>[s.id,s.t,Math.round(s.dur),s.bpm])')");print('songs',ids);assert len(ids)==2
    for sid,*_ in ids:
      r=await E(f"""(async()=>{{const r=await T.ev('loadSong')('{sid}');const pl=r.plan,out={{dur:Math.round(r.mix.duration)}};
        for(const part of['g','r','b','d'])for(const six of part==='d'?[0]:[0,1])out[part+(six?'6':'')]=[0,1,2,3,4].map(df=>T.ev('chart')(pl,part,df,!!six).length);
        out.vox=pl.ev.v.length;out.secs=T.ev('secsOf')('{sid}').map(s=>s.n).join(',');out.lyr=T.ev('linesFor')('{sid}',pl).length;return out}})()""")
      print(sid,json.dumps(r))
      assert r['vox']==0  # instrumentals: no vocal line, so no mic
      for k,v in r.items():
        if isinstance(v,list):assert all(x>0 for x in v),k;assert v==sorted(v) or k=='v',(k,v)
    # play one: bot drums + guitar on Expert, check notes get hit in time
    await E(f"T.ev(\"S.set.n=1;S.set.crew=null;S.set.part='d';S.set.diff=4;crewOf(S.set);const c=line(S.set);start({{song:'{ids[1][0]}',crew:c,bot:true,nofail:true,venue:2,quit(){{}},done(){{}}}})\")")
    await pg.wait_for_function("T.G&&!T.G.loading",timeout=300000)
    await pg.wait_for_timeout(15000)
    st=await E("T.G.P.map(p=>[p.part,p.notes.length,p.notes.filter(n=>n.st===1).length,p.notes.filter(n=>n.st===2).length])");print('playing [part,notes,hit,missed]',st,await E('T.G.t||0'))
    assert all(x[2]>5 and x[3]==0 for x in st)
    print('errs',errs);assert not errs;await b.close()
asyncio.run(main())
